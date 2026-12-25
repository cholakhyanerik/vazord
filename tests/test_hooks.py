"""Проверки хуков Claude Code: защита, правка файлов, правила."""

import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".claude" / "hooks"
sys.path.insert(0, str(HOOKS))
common, guard, post_edit = (importlib.import_module(name) for name in ("_common", "guard", "post_edit"))


@pytest.fixture(autouse=True)
def no_private_details(monkeypatch, tmp_path):
    """Личные данные владельца в тестах не читаем."""
    monkeypatch.setenv("VAZORD_PRIVATE_PATTERNS", str(tmp_path / "none.txt"))
    common.private_details.cache_clear()
    yield
    common.private_details.cache_clear()


@pytest.mark.parametrize(
    "command",
    [
        "git push --force",
        "git push -f origin main",
        "git push origin main -f",
        "git push origin +main",
        "git push --mirror",
        "cd /c/dev/Vazord && git push --force",
        "git status\ngit push --force",
        'git -C "/c/dev/My Project" push --force',
        "git commit --no-verify -m x",
        "git push --no-verify",
    ],
)
def test_dangerous_git_is_denied(command):
    assert guard.judge(command)[0] == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "git push",
        "git push origin main",
        "git push --follow-tags",
        "git push --force-with-lease",
        "git push -u origin main",
        "git log --oneline -5",
        "rm -f notes.txt && git push",
        "uv run pytest",
    ],
)
def test_ordinary_commands_pass(command):
    assert guard.judge(command) is None


def test_visibility_change_asks_first():
    assert guard.judge("gh repo edit --visibility public")[0] == "ask"


def test_commit_with_a_secret_is_denied(monkeypatch):
    monkeypatch.setattr(guard, "pending_problems", lambda: ["notes.md:1: GitHub token"])
    verdict = guard.judge("git add -A && git commit -m x")
    assert verdict[0] == "deny"
    assert "notes.md:1" in verdict[1]


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("token: ghp_" + "a1B2" * 10, "GitHub token"),
        ("-----BEGIN OPENSSH PRIVATE KEY-----", "private key"),
        ('api_key = "' + "q7W8" * 6 + '"', "hard-coded credential"),
        ("CLOUDFLARE_API_TOKEN=" + "z9Y8" * 8, "secret in an env file"),
    ],
)
def test_secrets_are_found(line, kind):
    assert common.findings(f"first line\n{line}") == [(2, kind)]


@pytest.mark.parametrize(
    "line", ["const SECRET_LEVEL = 3", "password = input()", "API_TOKEN=your-token-goes-here-now", "tokenize(text)"]
)
def test_ordinary_code_is_not_a_secret(line):
    assert common.findings(line) == []


def test_private_details_are_found_in_any_form(monkeypatch, tmp_path):
    patterns = tmp_path / "patterns.txt"
    patterns.write_text("# телефон\n+000 (11) 22-33-44\n", encoding="utf-8")
    monkeypatch.setenv("VAZORD_PRIVATE_PATTERNS", str(patterns))
    common.private_details.cache_clear()
    assert common.findings("call 000 11 223344") == [(1, "private detail of the owner")]
    assert common.findings("call 000 11 223345") == []


@pytest.mark.parametrize(
    ("name", "forbidden"),
    [
        (".env", True),
        (".env.local", True),
        (".env.example", False),
        ("deploy/.dev.vars", True),
        ("store/sign.pfx", True),
        (".claude/settings.local.json", True),
        (".claude/settings.json", False),
        ("src/vazord/garage.py", False),
    ],
)
def test_forbidden_files(name, forbidden):
    assert common.forbidden_name(name) is forbidden


def test_nothing_in_the_repo_looks_like_a_secret():
    names = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    found = []
    for name in filter(None, names.split("\0")):
        path = ROOT / name
        assert not common.forbidden_name(name), name
        if name in guard.SKIP or not path.is_file() or path.stat().st_size > guard.BIGGEST:
            continue
        raw = path.read_bytes()
        if b"\0" not in raw[:8192]:
            found += [f"{name}:{line}: {kind}" for line, kind in common.findings(raw.decode("utf-8", "ignore"))]
    assert not found


def test_post_edit_reports_rules_without_paths(monkeypatch, tmp_path):
    monkeypatch.setattr(post_edit, "ROOT", tmp_path)
    rule = tmp_path / ".claude" / "rules" / "x.md"
    rule.parent.mkdir(parents=True)
    rule.write_text("---\ndescription: x\n---\ntext\n", encoding="utf-8")
    assert "paths:" in post_edit.problem(rule)
    rule.write_text('---\npaths:\n  - "src/**"\n---\ntext\n', encoding="utf-8")
    assert post_edit.problem(rule) == ""


def test_post_edit_reports_a_long_claude_md(monkeypatch, tmp_path):
    monkeypatch.setattr(post_edit, "ROOT", tmp_path)
    page = tmp_path / "CLAUDE.md"
    page.write_text("line\n" * common.CLAUDE_MD_MAX, encoding="utf-8")
    assert post_edit.problem(page) == ""
    page.write_text("line\n" * (common.CLAUDE_MD_MAX + 1), encoding="utf-8")
    assert "401 lines" in post_edit.problem(page)


def ask_guard(event: object) -> str:
    text = event if isinstance(event, str) else json.dumps(event)
    done = subprocess.run(
        [sys.executable, "-I", HOOKS / "guard.py"], input=text.encode(), capture_output=True, check=True
    )
    return done.stdout.decode()


def test_guard_answers_as_a_program():
    answer = json.loads(ask_guard({"tool_name": "Bash", "tool_input": {"command": "git push --force"}}))
    assert answer["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert ask_guard({"tool_name": "Bash", "tool_input": {"command": "ls"}}) == ""
    assert ask_guard("not json") == ""  # сломанный ввод работу не останавливает

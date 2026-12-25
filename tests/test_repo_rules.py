"""Правила проекта из CLAUDE.md: размер, номера, доска задач, версии, настройки Claude Code."""

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLAUDE = ROOT / ".claude"
sys.path.insert(0, str(CLAUDE / "hooks"))

from _common import CLAUDE_MD_MAX, frontmatter, has_paths  # noqa: E402

RULES = 19
CARD = re.compile(r"^### VZ-(\d+) · (.+)$", re.M)


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def owner_rules() -> dict[int, str]:
    section = read("CLAUDE.md").split("\n## The owner's rules", 1)[1].split("\n## ", 1)[0]
    parts = re.split(r"^(\d+)\. ", section, flags=re.M)
    return {int(number): text for number, text in zip(parts[1::2], parts[2::2], strict=True)}


def cards() -> dict[int, str]:
    text = read("TASKS.md")
    starts = [(int(m.group(1)), m.start()) for m in CARD.finditer(text)]
    assert len({number for number, _ in starts}) == len(starts), "номера задач повторяются"
    ends = [start for _, start in starts[1:]] + [len(text)]
    return {number: text[start:end] for (number, start), end in zip(starts, ends, strict=True)}


def test_claude_md_is_short():
    lines = len(read("CLAUDE.md").splitlines())
    assert lines <= CLAUDE_MD_MAX, f"в CLAUDE.md {lines} строк, перенеси подробности в .claude/rules/"


def test_claude_md_has_every_rule_and_its_reason():
    rules = owner_rules()
    assert list(rules) == list(range(1, RULES + 1))
    assert [number for number, text in rules.items() if "*Why:*" not in text] == []


def test_claude_md_imports_nothing():
    assert not re.search(r"^\s*@\S+", read("CLAUDE.md"), re.M)


def test_claude_md_names_all_tooling():
    text = read("CLAUDE.md")
    names = [path.name for path in (CLAUDE / "rules").glob("*.md")]
    names += [path.stem for path in (CLAUDE / "agents").glob("*.md")]
    names += [path.parent.name for path in (CLAUDE / "skills").glob("*/SKILL.md")]
    names += [path.name for path in (CLAUDE / "hooks").glob("[!_]*.py")]
    assert [name for name in names if f"`{name}`" not in text] == []


@pytest.mark.parametrize("path", sorted((CLAUDE / "rules").glob("*.md")), ids=lambda p: p.name)
def test_rules_load_only_with_their_files(path):
    text = path.read_text(encoding="utf-8")
    assert has_paths(text)
    patterns = re.findall(r'^\s+- "([^"]+)"', frontmatter(text), re.M)
    assert patterns
    assert any(next(ROOT.glob(pattern), None) for pattern in patterns), f"{path.name}: ни один путь не существует"


@pytest.mark.parametrize("path", sorted((CLAUDE / "agents").glob("*.md")), ids=lambda p: p.name)
def test_agents_use_the_model_of_the_session(path):
    head = frontmatter(path.read_text(encoding="utf-8"))
    assert re.search(r"^model: inherit$", head, re.M)
    assert not re.search(r"^effort", head, re.M)
    assert re.search(rf"^name: {path.stem}$", head, re.M)
    assert re.search(r"^description: \S", head, re.M)


@pytest.mark.parametrize("path", sorted((CLAUDE / "skills").glob("*/SKILL.md")), ids=lambda p: p.parent.name)
def test_skills_have_a_name_and_a_description(path):
    head = frontmatter(path.read_text(encoding="utf-8"))
    assert re.search(rf"^name: {path.parent.name}$", head, re.M)
    assert re.search(r"^description: \S", head, re.M)


def test_hooks_in_settings_exist():
    settings = json.loads(read(".claude/settings.json"))
    commands = [hook["command"] for groups in settings["hooks"].values() for group in groups for hook in group["hooks"]]
    used = {name for command in commands for name in re.findall(r"hooks/(\w+\.py)", command)}
    assert used == {path.name for path in (CLAUDE / "hooks").glob("[!_]*.py")}


def test_board_is_in_order():
    board = cards()
    assert board
    free = int(re.search(r"\*\*Next free ID:\*\* VZ-(\d+)", read("TASKS.md")).group(1))
    used = {int(number) for number in re.findall(r"VZ-(\d+)", read("CHANGELOG.md"))} | set(board)
    assert free > max(used)
    for number, text in board.items():
        assert "- [ ]" in text, f"VZ-{number}: не сказано, когда задача готова"
        assert re.search(r"`P[123]` · `(?:XS|S)`", text), f"VZ-{number}: нет приоритета или задача крупнее S"
        needed = re.search(r"depends on: (.+)", text).group(1)
        missing = {int(other) for other in re.findall(r"VZ-(\d+)", needed)} - set(board)
        assert not missing, f"VZ-{number} ждёт задачи, которых уже нет: {missing}"


def test_version_is_the_same_everywhere():
    version = tomllib.loads(read("pyproject.toml"))["project"]["version"]
    assert re.search(r"^## \[(.+?)\]", read("CHANGELOG.md"), re.M).group(1) == version
    assert f"Status: **{version}**" in read("README.md")


@pytest.mark.parametrize("name", ["README.md", "studio/README.md"])
def test_readme_is_short_lists(name):
    paragraphs = re.split(r"\n\s*\n", read(name))
    long = [text[:60] for text in paragraphs if len(text) > 400 and not text.startswith(("|", "-", "```"))]
    assert not long


def test_python_version_is_the_same_everywhere():
    pinned = read(".python-version").strip()
    assert tomllib.loads(read("pyproject.toml"))["project"]["requires-python"] == f">={pinned}"


def test_cleanup_stays_inside_the_repo(tmp_path):
    """Однажды корень был на уровень выше, и уборка зашла в соседние проекты."""
    spec = importlib.util.spec_from_file_location("cleanup", CLAUDE / "skills" / "cleanup" / "cleanup.py")
    cleanup = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cleanup)
    assert cleanup.ROOT == ROOT
    for name in ("src/__pycache__/a.pyc", "note.tmp", ".venv/__pycache__/b.pyc", "dist/x.log", "data/y.log", "keep.py"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    found = {path.relative_to(tmp_path).as_posix() for path in cleanup.junk(tmp_path)}
    assert found == {"src/__pycache__", "note.tmp"}

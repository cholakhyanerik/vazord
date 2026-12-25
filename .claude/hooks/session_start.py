"""SessionStart hook: a short report that Claude reads before the work (CLAUDE.md rules 1, 2, 5, 8, 9, 17).

Everything runs in parallel and gives up quickly, so a session without internet starts just as well.
"""

import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import CLAUDE_MD_MAX, CLAUDE_MD_TARGET, ROOT, run

VERSION = re.compile(r"\d+(?:\.\d+)+")
THREE = ROOT / "src/vazord/static/vendor/three.min.js"


def latest(url: str, *keys: str) -> str:
    """A version from a package index. Only something shaped like a version gets into the report."""
    try:
        with urllib.request.urlopen(url, timeout=5) as answer:
            value = json.load(answer)
        for key in keys:
            value = value[key]
        return value if VERSION.fullmatch(value) else ""
    except Exception:
        return ""


def python() -> list[str]:
    pinned = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    _, exe = run("uv", "python", "find", "--system", "--no-project")
    _, output = run(exe, "--version") if exe else (-1, "")
    system = match.group() if (match := VERSION.search(output)) else ""
    if not system:
        return []
    if system != pinned and not system.startswith(f"{pinned}."):
        return [f"Rule 1: system Python is {system}, the project pins {pinned}. Run update-deps."]
    config = ROOT / ".venv/pyvenv.cfg"
    venv = (
        re.search(r"^version(?:_info)?\s*=\s*(\S+)", config.read_text(encoding="utf-8"), re.M)
        if config.is_file()
        else None
    )
    if venv and venv.group(1) != system:
        return [f"Rule 1: .venv has Python {venv.group(1)}, the system {system}. Run `uv sync`."]
    return []


def packages() -> list[str]:
    _, tree = run("uv", "tree", "--outdated", "--depth", "1", "--frozen", "--all-groups", timeout=30)
    old = [line.strip("├└─│ ") for line in tree.splitlines() if "(latest:" in line]
    return ["Rule 2: outdated packages, run update-deps: " + "; ".join(old)] if old else []


def uv() -> list[str]:
    _, output = run("uv", "--version")
    mine, newest = VERSION.search(output), latest("https://pypi.org/pypi/uv/json", "info", "version")
    if mine and newest and mine.group() != newest:
        return [f"Rule 2: uv {mine.group()}, {newest} is out. Run update-deps."]
    return []


def three() -> list[str]:
    with THREE.open(encoding="utf-8") as file:
        mine = re.search(r'"(1\d\d|2\d\d)"', file.read(600))
    newest = latest("https://registry.npmjs.org/three/latest", "version")
    if mine and newest and newest.split(".")[1] != mine.group(1):
        return [f"Rule 2: three.js r{mine.group(1)}, r{newest.split('.')[1]} is out. Run update-deps."]
    return []


def audit() -> list[str]:
    code, output = run("uv", "audit", "--frozen", "--preview-features", "audit-command", timeout=30)
    if code > 0 and "vulnerabilit" in output and "no known vulnerabilities" not in output:
        return ["Rule 9: `uv audit` found a vulnerable package. Run update-deps first."]
    return []


def ci() -> list[str]:
    _, result = run("gh", "run", "list", "--workflow", "ci.yml", "--limit", "1", "--json", "conclusion", timeout=10)
    if '"failure"' in result:
        return ["The last CI run failed: `gh run view --log-failed`. Fix it first (rule 4)."]
    return []


def tree() -> list[str]:
    _, status = run("git", "status", "--porcelain")
    code, ahead = run("git", "rev-list", "--count", "@{u}..HEAD")
    notes = []
    if status:
        notes.append(f"Uncommitted files left from before: {len(status.splitlines())}.")
    if code == 0 and ahead not in ("", "0"):
        notes.append(f"Commits not pushed: {ahead} (rule 8).")
    return notes


def documents() -> list[str]:
    notes = []
    lines = len((ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines())
    if lines > CLAUDE_MD_TARGET:
        notes.append(f"Rule 17: CLAUDE.md has {lines} lines (target {CLAUDE_MD_TARGET}, limit {CLAUDE_MD_MAX}).")
    board = ROOT / "TASKS.md"
    if not board.is_file():
        return [*notes, "Rule 5: TASKS.md is missing. Create it."]
    text = board.read_text(encoding="utf-8")
    for column, limit in (("In Progress", 3), ("To Do", 3)):
        section = re.search(rf"^## {column}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if cards := re.findall(r"^### (VZ-\d+ · .+)", section.group(1) if section else "", re.M)[:limit]:
            notes.append(f"{column}: " + " | ".join(cards))
    return notes


def main() -> None:
    checks = (python, uv, packages, three, audit, ci, tree, documents)
    with ThreadPoolExecutor(len(checks)) as pool:
        jobs = [pool.submit(check) for check in checks]
    notes = []
    for check, job in zip(checks, jobs, strict=True):
        try:
            notes += job.result()
        except Exception as error:
            notes.append(f"The {check.__name__} check failed: {type(error).__name__}.")
    current = not any(note.startswith(("Rule 1", "Rule 2")) for note in notes)
    print("\n".join(["[vazord] " + ("Python and dependencies are current." if current else "Update first:"), *notes]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except Exception as error:  # a broken hook must not stop the work
        print(f"[vazord] session check failed (ignored): {type(error).__name__}")

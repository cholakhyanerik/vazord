"""PreToolUse hook for Bash and PowerShell: the security guard (CLAUDE.md rules 8 and 9).

Denies force pushes, `--no-verify`, and a commit while pending changes hold a secret, a key file or a private
detail of the owner. Asks before the repository's visibility changes. Its own failure never blocks work.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import ROOT, findings, forbidden_name, run

# `git` at the start of a command, its global options, then the subcommand.
_GIT = r"(?:^|[;&|(])\s*git(?:\.exe)?(?:\s+(?:-[Cc]\s+(?:\"[^\"]*\"|'[^']*'|\S+)|--\S+))*\s+"
_REST = r"[^;&|\n]*?\s"
FORCE_PUSH = re.compile(_GIT + r"push\b" + _REST + r"(?:--force(?![-\w])|--mirror\b|-[a-zA-Z]*f\b|\+\S)", re.MULTILINE)
NO_VERIFY = re.compile(_GIT + r"(?:commit|push|merge)\b" + _REST + r"--no-verify\b", re.MULTILINE)
COMMIT = re.compile(_GIT + r"commit\b", re.MULTILINE)
VISIBILITY = re.compile(r"\bgh\s+repo\s+edit\b[^;&|\n]*--visibility\b")
BIGGEST = 1_000_000
# These files describe what a secret looks like.
SKIP = frozenset({".claude/hooks/_common.py", "tests/test_hooks.py"})


def listed(*args: str) -> set[str]:
    _, output = run("git", "-c", "core.quotePath=false", *args, "-z")
    return {name for name in output.split("\0") if name}


def pending_problems() -> list[str]:
    """What a commit could record: the index, changed files and new files."""
    staged = listed("diff", "--cached", "--name-only", "--diff-filter=d")
    working = listed("ls-files", "--modified", "--others", "--exclude-standard")
    problems = []
    for name in sorted(staged | working):
        path = ROOT / name
        if forbidden_name(name):
            problems.append(f"{name}: this kind of file must not be committed")
        if name in SKIP or forbidden_name(name):
            continue
        texts = []
        if path.is_file() and path.stat().st_size <= BIGGEST and b"\0" not in (raw := path.read_bytes())[:8192]:
            texts.append(raw.decode("utf-8", "ignore"))
        if name in staged and name in working:  # the index differs from the disk
            texts.append(run("git", "show", f":{name}")[1])
        problems += [f"{name}:{line}: {kind}" for text in texts for line, kind in findings(text)]
    return list(dict.fromkeys(problems))


def judge(command: str) -> tuple[str, str] | None:
    """("deny" or "ask", why), or None when the command is fine."""
    if NO_VERIFY.search(command):
        return "deny", "--no-verify skips the safety checks (CLAUDE.md rule 9)."
    if FORCE_PUSH.search(command):
        return "deny", "A force push rewrites published history (CLAUDE.md rule 8). Push normally."
    if VISIBILITY.search(command):
        return "ask", "This changes who can see the repository; its plans and history would be published (rule 9)."
    if COMMIT.search(command) and (problems := pending_problems()):
        return "deny", "Pending changes hold something that must not be committed (rule 9):\n  " + "\n  ".join(problems)
    return None


def main() -> None:
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    command = (event.get("tool_input") or {}).get("command") or ""
    if "git" not in command and "gh" not in command:
        return
    if verdict := judge(command):
        decision, reason = verdict
        answer = {"hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}
        print(json.dumps({"hookSpecificOutput": answer}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken hook must not stop the work
        print(f"guard hook failed (ignored): {type(error).__name__}", file=sys.stderr)

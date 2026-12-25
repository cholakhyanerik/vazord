"""Stop hook: a turn does not end with broken code or forgotten work (CLAUDE.md rules 4, 7, 8).

Runs only when the working tree has changed since its last run, so plain questions cost nothing.
`stop_hook_active` is honoured: Claude is sent back at most once per turn.
"""

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import ROOT, run

SEEN = ROOT / ".git" / "vazord-stop-check"
CHECKS = (
    ("Tests fail", ("uv", "run", "--frozen", "--quiet", "pytest", "-q", "-x", "-p", "no:cacheprovider")),
    ("ruff finds problems", ("uv", "run", "--frozen", "--quiet", "ruff", "check", "--output-format", "concise")),
    ("ruff would reformat files", ("uv", "run", "--frozen", "--quiet", "ruff", "format", "--check")),
)


def state() -> tuple[str, int, int]:
    """Fingerprint of the unshipped work, how many files changed, how many commits wait for a push."""
    _, status = run("git", "-c", "core.quotePath=false", "status", "--porcelain", "--untracked-files=all")
    names = [line[3:].split(" -> ")[-1].strip('"') for line in status.splitlines()]
    code, ahead = run("git", "rev-list", "--count", "@{u}..HEAD")
    digest = hashlib.sha256(f"{status}\n{ahead}".encode())
    for name in names:
        if (path := ROOT / name).is_file():
            digest.update(path.read_bytes())
    return digest.hexdigest(), len(names), int(ahead) if code == 0 and ahead.isdigit() else 0


def main() -> str:
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    if event.get("stop_hook_active"):
        return ""
    fingerprint, files, commits = state()
    if not files and not commits:
        return ""
    if SEEN.is_file() and SEEN.read_text(encoding="utf-8") == fingerprint:
        return ""
    with ThreadPoolExecutor(len(CHECKS)) as pool:
        results = list(pool.map(lambda check: run(*check[1], timeout=120), CHECKS))
    failed = [
        f"{title}:\n" + "\n".join(output.splitlines()[-30:])
        for (title, _), (code, output) in zip(CHECKS, results, strict=True)
        if code > 0
    ]
    if failed:
        return "New code must not break old code (rule 4). Fix this first.\n\n" + "\n\n".join(failed)
    SEEN.write_text(fingerprint, encoding="utf-8")
    return (
        f"Checks pass, but work is not shipped: {files} uncommitted file(s), {commits} unpushed commit(s). "
        "If the task is done, run the finish-task skill now. If you stop in the middle on purpose, say why."
    )


if __name__ == "__main__":
    try:
        if reason := main():
            print(json.dumps({"decision": "block", "reason": reason}))
    except Exception as error:  # a broken hook must not stop the work
        print(f"stop hook failed (ignored): {type(error).__name__}", file=sys.stderr)

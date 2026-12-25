"""PostToolUse hook for Edit and Write: checks the file that has just changed.

Python: ruff formats and fixes it. JavaScript: syntax check. CLAUDE.md: at most 400 lines.
`.claude/rules/*.md`: `paths:` is required (rule 17). What is left goes back to Claude.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import CLAUDE_MD_MAX, CLAUDE_MD_TARGET, ROOT, has_paths, run


def problem(path: Path) -> str:
    name = path.relative_to(ROOT).as_posix()
    if path.suffix == ".py":
        # --force-exclude keeps ruff away from studio/, which has its own Python
        run("uv", "run", "--frozen", "--quiet", "ruff", "format", "--force-exclude", str(path), timeout=40)
        code, output = run(
            "uv", "run", "--frozen", "--quiet", "ruff", "check", "--fix", "--force-exclude", str(path), timeout=40
        )
        return f"ruff, {name}:\n{output}" if code > 0 else ""
    if path.suffix == ".js" and "vendor" not in path.parts:
        code, output = run("node", "--check", str(path))
        return f"JavaScript syntax, {name}:\n{output}" if code > 0 else ""
    if name == "CLAUDE.md":
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > CLAUDE_MD_MAX:
            return (
                f"CLAUDE.md has {lines} lines: {CLAUDE_MD_MAX} is the limit, about {CLAUDE_MD_TARGET} the target. "
                "Move details to .claude/rules/*.md with `paths:` (rule 17)."
            )
    if name.startswith(".claude/rules/") and path.suffix == ".md" and not has_paths(path.read_text(encoding="utf-8")):
        return f"{name} has no `paths:` in its frontmatter, so it would load in every session (rule 17)."
    return ""


def main() -> None:
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    name = (event.get("tool_input") or {}).get("file_path")
    if not name:
        return
    path = (Path(event.get("cwd") or ROOT) / name).resolve()
    if not path.is_file() or not path.is_relative_to(ROOT) or ".venv" in path.parts:
        return
    if reason := problem(path):
        print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken hook must not stop the work
        print(f"post_edit hook failed (ignored): {type(error).__name__}", file=sys.stderr)

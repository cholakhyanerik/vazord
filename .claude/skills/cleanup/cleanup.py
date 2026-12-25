"""Removes caches and temporary files after a task (CLAUDE.md rule 10). `--dry-run` only shows them."""

import os
import shutil
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FOLDERS = {"__pycache__", ".pytest_cache", ".ruff_cache"}
FILES = ("*.pyc", "*.tmp", "*.log", ".DS_Store", "Thumbs.db")
KEEP = {".git", ".venv", "node_modules", "data", "dist"}  # dist holds the archive for Yandex Games


def junk(root: Path) -> list[Path]:
    found = []
    for here, folders, files in os.walk(root):
        found += [Path(here, name) for name in folders if name in FOLDERS]
        found += [Path(here, name) for name in files if any(fnmatch(name, pattern) for pattern in FILES)]
        folders[:] = [name for name in folders if name not in FOLDERS | KEEP]
    return found


def main() -> None:
    if not (ROOT / "src" / "vazord").is_dir():  # a wrong root would clean someone else's folder
        sys.exit(f"{ROOT} is not the Vazord repository, nothing was removed")
    dry = "--dry-run" in sys.argv[1:]
    items = junk(ROOT)
    for path in items:
        print("would remove" if dry else "removed", path.relative_to(ROOT).as_posix())
        if dry:
            continue
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)
    print(f"{len(items)} item(s)")


if __name__ == "__main__":
    main()

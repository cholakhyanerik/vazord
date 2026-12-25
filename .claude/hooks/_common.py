"""Shared by the hooks and their tests. Standard library only, fast to import."""

import os
import re
import subprocess
from functools import cache
from pathlib import Path

# Windows looks for a bare program name in the current folder before PATH: a planted git.exe in the repo would run.
# The name of this Windows switch ignores case.
os.environ["NODEFAULTCURRENTDIRECTORYINEXEPATH"] = "1"

ROOT = Path(__file__).resolve().parents[2]
CLAUDE_MD_TARGET, CLAUDE_MD_MAX = 200, 400

# (kind, pattern): a report names the kind, never the value.
SECRETS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    (
        "hard-coded credential",
        re.compile(
            r"(?i)\b\w*(?:secret|password|passwd|api[_-]?key|api[_-]?token|access[_-]?token)\w*[\"']?\s*[:=]\s*"
            r"[\"'][A-Za-z0-9_\-/+=]{16,}[\"']"
        ),
    ),
    (
        "secret in an env file",
        re.compile(
            r"^\s*(?:export\s+)?[A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE_KEY)[A-Z0-9_]*"
            r"\s*=\s*(?!change-?me|your|example|placeholder)[A-Za-z0-9_\-/+=.]{16,}\s*$"
        ),
    ),
)

_FORBIDDEN = re.compile(
    r"(?:\.env(?!\.example$)(?:\..+)?|\.dev\.vars|.+\.(?:pem|key|p12|pfx)|id_(?:rsa|ed25519).*"
    r"|settings\.local\.json|(?:credentials|service-account).*\.json|private-patterns\.txt)",
    re.IGNORECASE,
)
_FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
_PATHS = re.compile(r"^paths[ \t]*:[ \t]*(?:\S.*|\r?\n[ \t]+-[ \t]+\S.*)", re.MULTILINE)


def run(*command: str, timeout: float = 20) -> tuple[int, str]:
    """Exit code and output; -1 when the program is missing or too slow."""
    try:
        done = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except OSError, subprocess.TimeoutExpired:
        return -1, ""
    return done.returncode, (done.stdout + done.stderr).strip()


def forbidden_name(path: str) -> bool:
    """Files that must never be committed: keys, env files, local settings."""
    return _FORBIDDEN.fullmatch(Path(path).name) is not None


@cache
def private_details() -> tuple[str, ...]:
    """The owner's private details, one per line, kept outside the repo and never printed."""
    source = Path(os.environ.get("VAZORD_PRIVATE_PATTERNS") or Path.home() / ".claude" / "private-patterns.txt")
    try:
        lines = source.read_text(encoding="utf-8").splitlines()
    except OSError, UnicodeDecodeError:
        return ()
    return tuple(line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#"))


def squash(text: str) -> str:
    """Without case, spaces and punctuation: a phone number is found however it is written."""
    return re.sub(r"[\W_]+", "", text.casefold())


def holds_private_detail(line: str) -> bool:
    folded, squashed = line.casefold(), squash(line)
    return any(
        detail.casefold() in folded or (len(short := squash(detail)) >= 6 and short in squashed)
        for detail in private_details()
    )


def findings(text: str) -> list[tuple[int, str]]:
    """(line, kind) for every line that looks like a secret or holds a private detail."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        kind = next((kind for kind, pattern in SECRETS if pattern.search(line)), None)
        if kind is None and holds_private_detail(line):
            kind = "private detail of the owner"
        if kind:
            found.append((number, kind))
    return found


def frontmatter(text: str) -> str:
    match = _FRONTMATTER.match(text)
    return match.group(1) if match else ""


def has_paths(text: str) -> bool:
    """A rules file without `paths:` loads in every session (rule 17)."""
    return _PATHS.search(frontmatter(text)) is not None

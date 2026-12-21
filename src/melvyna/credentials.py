"""Local credentials stay at the HTTP boundary."""

import os
import re
import subprocess
from pathlib import Path
from typing import Literal

Provider = Literal["openmathos", "openai", "platform"]
PATTERNS = {
    "openmathos": ("---", "nuc_ak_"),
    "openai": ("...", "sk-"),
    "platform": (None, "nuc_oc_"),
}


def env_name(provider):
    return "OPENMATHOS_PLATFORM_KEY" if provider == "platform" else provider.upper() + "_API_KEY"


SENSITIVE = re.compile(r"(?i)(?:nuc_(?:ak|oc)_|sk-|Bearer\s+)[\w.+/=-]{8,}")


class ProblemError(Exception):
    """A safe, actionable message suitable for CLI output."""


def redact(value: str) -> str:
    return SENSITIVE.sub("[redacted]", value)


def parse_key(provider: Provider, data: str) -> str:
    delimiter, prefix = PATTERNS[provider]
    lines = [s.strip() for s in data.lstrip("\ufeff").splitlines() if s.strip()]
    if provider == "platform" and len(lines) == 2:
        header, key = lines
        if re.search(r"nuc_|sk-|bearer\b", header, re.IGNORECASE) or header in ("---", "..."):
            raise ProblemError("Ambiguous platform credential file")
        lines = [key]
    marks = [i for i, s in enumerate(lines) if s in ("---", "...")]
    if marks:
        if (
            len(marks) != 1
            or lines[marks[0]] != delimiter
            or marks[0] != len(lines) - 2
            or any(SENSITIVE.search(s) for s in lines[: marks[0]])
        ):
            raise ProblemError(f"Ambiguous {provider} credential file")
        lines = lines[-1:]
    if len(lines) != 1 or not re.fullmatch(re.escape(prefix) + r"[\w.=-]{12,}", lines[0], re.ASCII):
        raise ProblemError(f"Missing or invalid {provider} key type")
    return lines[0]


def location(provider: Provider, root: Path) -> str:
    if os.environ.get(env_name(provider)):
        return "environment"
    rel = f".secrets/{provider}.txt"
    path = root / rel
    if not path.is_file():
        return "absent"
    if path.resolve() != root.resolve() / rel or path.stat().st_size > 4096:
        return "unsafe"
    git_env = {
        k: v
        for k, v in os.environ.items()
        if k.upper().startswith("GIT_CONFIG_")
        or k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "WINDIR",
            "HOME",
            "USERPROFILE",
            "LOCALAPPDATA",
            "APPDATA",
            "TEMP",
            "TMP",
        }
    }
    try:

        def git(*args):
            return subprocess.run(
                ["git", *args, "--", rel],
                cwd=root,
                env=git_env,
                capture_output=True,
                timeout=5,
                check=False,
            ).returncode

        if git("ls-files", "--error-unmatch") == 1 and git("check-ignore", "-q") == 0:
            return "ignored-file"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "unsafe"


def load_key(provider: Provider, root: Path = Path(".")) -> str:
    source = location(provider, root)
    if source == "environment":
        return parse_key(provider, os.environ[env_name(provider)])
    if source == "ignored-file":
        try:
            return parse_key(
                provider, (root / ".secrets" / (provider + ".txt")).read_text("utf-8-sig")
            )
        except (OSError, UnicodeError):
            pass
    raise ProblemError(f"Set {env_name(provider)} or use a private, ignored credential file")

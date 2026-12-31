"""Project settings and API key loading.

The key is read from the GEMINI_API_KEY environment variable first, then from
.streamlit/secrets.toml. It is never hardcoded, printed or logged.
"""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"

#: Models to be compared before the final choice. The first is the default.
CANDIDATE_MODELS: tuple[str, ...] = ("gemini-3.5-flash-lite", "gemini-helium")

_PLACEHOLDER_KEY = "your-api-key-here"


class ConfigError(Exception):
    """A setup problem the user can fix."""


@dataclass(frozen=True)
class Settings:
    """Runtime settings. ``api_key`` is left out of ``repr`` on purpose."""

    api_key: str = field(repr=False)
    model: str = CANDIDATE_MODELS[0]
    timeout_seconds: int = 60
    max_attempts: int = 3
    max_input_chars: int = 8000


def _read_secrets(path: Path) -> dict[str, object]:
    """Return the secrets file as a dict, or an empty dict if it is absent."""
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError):
        # "from None" keeps file contents out of the traceback.
        raise ConfigError(
            f"Could not read {path.name}. Check that it is valid TOML, "
            'for example: GEMINI_API_KEY = "..."'
        ) from None


def load_settings(
    environ: Mapping[str, str] | None = None,
    secrets_path: Path = SECRETS_PATH,
) -> Settings:
    """Build settings from the environment and the optional secrets file.

    Raises:
        ConfigError: if no usable API key is found.
    """
    env = os.environ if environ is None else environ
    secrets = _read_secrets(secrets_path)

    def lookup(name: str) -> str:
        return str(env.get(name) or secrets.get(name) or "").strip()

    api_key = lookup("GEMINI_API_KEY")
    if not api_key or api_key == _PLACEHOLDER_KEY:
        raise ConfigError(
            "GEMINI_API_KEY is not set. Set it as an environment variable or "
            "add it to .streamlit/secrets.toml (see secrets.toml.example)."
        )
    return Settings(api_key=api_key, model=lookup("GEMINI_MODEL") or CANDIDATE_MODELS[0])

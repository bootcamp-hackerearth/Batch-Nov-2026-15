"""Settings (S1-T09). Defaults come from TDD section 19; override via environment or .env.

Precedence: process environment > .env file > defaults. No third-party dependency.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional

DEFAULT_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    database_url: str = "postgresql://localhost/traceability"
    serial_prefix_length: int = 4
    recall_max_depth: int = 20
    trace_timeout_seconds: int = 300


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        values[key.strip()] = val
    return values


def _positive_int(name: str, raw: str) -> int:
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ConfigError(f"{name} must be an integer, got {raw!r}") from None
    if value <= 0:
        raise ConfigError(f"{name} must be greater than zero, got {value}")
    return value


def load_settings(env_file: Optional[Path] = None,
                  environ: Optional[Mapping[str, str]] = None) -> Settings:
    file_values = read_env_file(DEFAULT_ENV_FILE if env_file is None else Path(env_file))
    env = os.environ if environ is None else environ
    merged = dict(file_values)
    merged.update({k: env[k] for k in _KEYS if k in env})
    d = Settings()
    return Settings(
        database_url=merged.get("DATABASE_URL", d.database_url),
        serial_prefix_length=_positive_int("SERIAL_PREFIX_LENGTH", merged["SERIAL_PREFIX_LENGTH"])
        if "SERIAL_PREFIX_LENGTH" in merged else d.serial_prefix_length,
        recall_max_depth=_positive_int("RECALL_MAX_DEPTH", merged["RECALL_MAX_DEPTH"])
        if "RECALL_MAX_DEPTH" in merged else d.recall_max_depth,
        trace_timeout_seconds=_positive_int("TRACE_TIMEOUT_SECONDS", merged["TRACE_TIMEOUT_SECONDS"])
        if "TRACE_TIMEOUT_SECONDS" in merged else d.trace_timeout_seconds,
    )


_KEYS = {"DATABASE_URL", "SERIAL_PREFIX_LENGTH", "RECALL_MAX_DEPTH", "TRACE_TIMEOUT_SECONDS"}

settings: Settings = load_settings()

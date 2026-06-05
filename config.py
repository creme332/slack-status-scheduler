"""Shared config loader.

Reads schedule.toml for the timezone, the list of (time, text) messages, and
optional time jitter, so the schedule can be changed without editing any code.
"""
from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.10 and earlier
    import tomli as tomllib

CONFIG_PATH = Path(__file__).with_name("schedule.toml")


@dataclass(frozen=True)
class Config:
    timezone: str
    messages: list[tuple[str, str]]
    jitter_minutes: int = 0


def load_config(path: Path = CONFIG_PATH) -> Config:
    """Load and validate schedule.toml.

    Exits with a clear error if the file is missing or malformed.
    """
    if not path.exists():
        raise SystemExit(f"[ERROR] Config file not found: {path}")

    try:
        with path.open("rb") as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise SystemExit(f"[ERROR] Could not parse {path}: {e}")

    timezone = data.get("timezone")
    if not timezone:
        raise SystemExit(f"[ERROR] 'timezone' is missing in {path}")

    raw_messages = data.get("messages", [])
    if not raw_messages:
        raise SystemExit(f"[ERROR] No [[messages]] defined in {path}")

    messages: list[tuple[str, str]] = []
    for i, m in enumerate(raw_messages):
        try:
            messages.append((m["time"], m["text"]))
        except (KeyError, TypeError):
            raise SystemExit(
                f"[ERROR] messages[{i}] must have 'time' and 'text' keys in {path}"
            )

    jitter_minutes = data.get("jitter_minutes", 0)
    # bool is a subclass of int, so reject it explicitly.
    if isinstance(jitter_minutes, bool) or not isinstance(jitter_minutes, int) \
            or jitter_minutes < 0:
        raise SystemExit(
            f"[ERROR] 'jitter_minutes' must be a non-negative integer in {path}"
        )

    return Config(timezone=timezone, messages=messages, jitter_minutes=jitter_minutes)

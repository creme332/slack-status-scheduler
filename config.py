"""Shared config loader.

Reads schedule.toml for the timezone and the list of (time, text) messages,
so the schedule can be changed without editing any code.
"""
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.10 and earlier
    import tomli as tomllib

CONFIG_PATH = Path(__file__).with_name("schedule.toml")


def load_config(path: Path = CONFIG_PATH) -> tuple[str, list[tuple[str, str]]]:
    """Return (timezone, messages) where messages is a list of (time, text).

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

    return timezone, messages

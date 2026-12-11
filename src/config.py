"""Roll's settings, read once from config/roll.json."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "roll.json")


class ConfigError(Exception):
    """config/roll.json is missing or isn't valid JSON."""


_settings = None


def get():
    """The settings, as a dict.  Read from the file on first use."""
    global _settings
    if _settings is None:
        try:
            with open(PATH, encoding="utf-8") as f:
                _settings = json.load(f)
        except OSError as e:
            raise ConfigError(f"Config error: cannot open {PATH}: {e.strerror}") from None
        except json.JSONDecodeError as e:
            raise ConfigError(f"Config error in roll.json at line {e.lineno}, col {e.colno}: {e.msg}") from None
    return _settings
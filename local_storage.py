import json
import os

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_STORAGE_FILE = os.path.join(_BASE_DIR, "app_settings.json")


def _load():
    if os.path.exists(_STORAGE_FILE):
        try:
            with open(_STORAGE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def _save(data):
    with open(_STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get(key, default=None):
    return _load().get(key, default)


def set(key, value):
    data = _load()
    data[key] = value
    _save(data)


def remove(key):
    data = _load()
    data.pop(key, None)
    _save(data)

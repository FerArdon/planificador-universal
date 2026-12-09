"""
LocalStorage — reemplaza page.client_storage de Flet (removido en 0.80+).
Persiste datos en un archivo JSON en el directorio del usuario.
"""
import json
import os

_STORAGE_FILE = os.path.join(os.path.expanduser("~"), ".planificador_settings.json")


def _load() -> dict:
    try:
        with open(_STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _unhide():
    """Windows no permite abrir en modo escritura un archivo oculto."""
    try:
        import ctypes
        attrs = ctypes.windll.kernel32.GetFileAttributesW(_STORAGE_FILE)
        if attrs != -1 and attrs & 0x2:
            ctypes.windll.kernel32.SetFileAttributesW(_STORAGE_FILE, attrs & ~0x2)
    except Exception:
        pass


def _save(data: dict):
    _unhide()
    with open(_STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get(key: str, default=None):
    return _load().get(key, default)


def set(key: str, value):
    data = _load()
    data[key] = value
    _save(data)


def remove(key: str):
    data = _load()
    data.pop(key, None)
    _save(data)

"""
LocalStorage — reemplaza page.client_storage de Flet (removido en 0.80+).
Persiste datos en un archivo JSON en el directorio del usuario.

Módulo único de almacenamiento local de la app (reemplaza al antiguo
local_storage.py de la raíz, que guardaba app_settings.json junto al
script/.exe — eso fallaba por permisos en instalaciones tipo Program Files).
"""
import json
import os
import sys

_STORAGE_FILE = os.path.join(os.path.expanduser("~"), ".planificador_settings.json")

# Ruta del antiguo app_settings.json (junto al script en dev, junto al .exe empaquetado)
_LEGACY_FILE = os.path.join(
    os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "app_settings.json",
)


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


def _migrate_legacy():
    """Copia al storage nuevo las claves del app_settings.json viejo que falten aquí.
    No sobreescribe claves que el storage nuevo ya tenga (p.ej. license_key)."""
    if not os.path.exists(_LEGACY_FILE):
        return
    try:
        with open(_LEGACY_FILE, "r", encoding="utf-8") as f:
            legacy_data = json.load(f)
    except (IOError, json.JSONDecodeError):
        return
    if not legacy_data:
        return
    data = _load()
    faltantes = {k: v for k, v in legacy_data.items() if k not in data}
    if faltantes:
        data.update(faltantes)
        _save(data)


_migrate_legacy()

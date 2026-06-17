"""
Sistema de licencias offline para Planificador Universal.
Validación mediante HMAC-SHA256 sin necesidad de servidor.
"""
import hmac
import hashlib
import os
from utils import local_storage as storage

# Clave secreta embebida (ofuscada en bytes para dificultar extracción trivial)
_S = bytes([
    80, 108, 97, 110, 105, 102, 105, 99, 97, 100, 111, 114,
    95, 85, 110, 105, 118, 101, 114, 115, 97, 108, 95, 50, 48, 50, 54,
    95, 83, 101, 99, 114, 101, 116, 95, 75, 101, 121
])

_STORAGE_KEY = "license_key"


def generate_license() -> str:
    """
    Genera una nueva clave de licencia válida.
    USO EXCLUSIVO DEL DESARROLLADOR — no llamar desde la app.
    """
    token = os.urandom(8)
    mac = hmac.new(_S, token, hashlib.sha256).digest()[:4]
    raw = (token + mac).hex().upper()
    parts = [raw[i:i+6] for i in range(0, 24, 6)]
    return "PLANI-" + "-".join(parts)


def validate_license(key: str) -> bool:
    """Valida si una clave de licencia es auténtica."""
    try:
        clean = key.strip().upper().replace("PLANI-", "").replace("-", "")
        if len(clean) != 24:
            return False
        raw = bytes.fromhex(clean)
        token = raw[:8]
        claimed_mac = raw[8:12]
        expected_mac = hmac.new(_S, token, hashlib.sha256).digest()[:4]
        return hmac.compare_digest(claimed_mac, expected_mac)
    except Exception:
        return False


def is_activated() -> bool:
    """Retorna True si la app tiene una licencia válida guardada."""
    key = storage.get(_STORAGE_KEY)
    if not key:
        return False
    return validate_license(str(key))


def activate(key: str) -> bool:
    """Activa la app con la clave dada. Retorna True si fue exitosa."""
    if validate_license(key):
        storage.set(_STORAGE_KEY, key.strip().upper())
        return True
    return False


def deactivate():
    """Elimina la licencia guardada (para testing o soporte)."""
    storage.remove(_STORAGE_KEY)

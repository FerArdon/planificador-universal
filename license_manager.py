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
_STORAGE_MACHINE_KEY = "license_machine_id"


def _get_machine_id() -> str:
    """Identificador único y estable de este equipo Windows (MachineGuid del registro).
    No requiere permisos de administrador para leerse. Si no está disponible
    (entorno no-Windows, error de registro), recurre a la MAC de red como respaldo."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as k:
            guid, _ = winreg.QueryValueEx(k, "MachineGuid")
            return str(guid)
    except Exception:
        import uuid
        return str(uuid.getnode())


def _machine_fingerprint() -> str:
    return hashlib.sha256(_get_machine_id().encode("utf-8")).hexdigest()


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
    """Retorna True si la app tiene una licencia válida guardada Y amarrada a este equipo.

    El amarre es local: si el archivo de activación se copia a otra PC, la huella
    de esa PC no coincidirá con la guardada y se pedirá reactivar ahí. No impide
    que la misma clave se escriba manualmente en la pantalla de activación de
    otro equipo (eso requeriría un servidor central de validación, que este
    sistema offline no tiene)."""
    key = storage.get(_STORAGE_KEY)
    if not key or not validate_license(str(key)):
        return False

    current_fp = _machine_fingerprint()
    stored_fp = storage.get(_STORAGE_MACHINE_KEY)

    if stored_fp is None:
        # Activación hecha antes de existir el amarre: se vincula a este equipo
        # automáticamente la primera vez, sin pedirle nada de nuevo al usuario actual.
        storage.set(_STORAGE_MACHINE_KEY, current_fp)
        return True

    return stored_fp == current_fp


def activate(key: str) -> tuple[bool, str]:
    """Activa la app con la clave dada y la amarra a este equipo.

    Requiere internet SOLO en este momento (para registrar el equipo en el
    servidor de licencias y aplicar el límite de equipos por clave). Una vez
    activada, is_activated() vuelve a ser 100% offline para el uso diario.

    Retorna (True, "activated"/"already_active_here") si fue exitosa, o
    (False, motivo) en caso contrario. Motivos posibles:
      - "invalid_key": la clave no es auténtica.
      - "no_internet": no se pudo contactar al servidor de licencias.
      - "not_found": la clave es válida criptográficamente pero no está
        registrada en el servidor (ej. clave emitida antes de migrar a
        este sistema -- hay que darla de alta ahí).
      - "device_limit_reached": ya se alcanzó el máximo de equipos
        permitidos para esta clave.
    """
    if not validate_license(key):
        return False, "invalid_key"

    key = key.strip().upper()
    fp = _machine_fingerprint()

    from license_server import activate_on_server, LicenseServerError, is_server_configured
    if not is_server_configured():
        # El servidor de licencias aún no está configurado (placeholders sin
        # reemplazar): se preserva el comportamiento anterior (solo offline)
        # en vez de rechazar toda activación nueva hasta que se configure.
        storage.set(_STORAGE_KEY, key)
        storage.set(_STORAGE_MACHINE_KEY, fp)
        return True, "activated_offline_fallback"

    try:
        result = activate_on_server(key, fp)
    except LicenseServerError:
        return False, "no_internet"

    if not result.get("ok"):
        return False, result.get("reason", "rejected")

    storage.set(_STORAGE_KEY, key)
    storage.set(_STORAGE_MACHINE_KEY, fp)
    return True, result.get("reason", "activated")


def deactivate():
    """Elimina la licencia guardada (para testing o soporte)."""
    storage.remove(_STORAGE_KEY)
    storage.remove(_STORAGE_MACHINE_KEY)

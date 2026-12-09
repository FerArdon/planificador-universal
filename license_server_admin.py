"""
Administración del servidor de licencias (Supabase) -- USO EXCLUSIVO DEL
DESARROLLADOR. NO incluir en el paquete de distribución: usa la clave
"service_role" de Supabase, que ignora Row Level Security por completo.

Se usa desde key_generator.py / key_generator_gui.py para dar de alta en el
servidor las claves que se generan localmente (sin esto, una clave generada
es criptográficamente válida pero el servidor la rechazará con "not_found"
al intentar activarla, porque no existe en la tabla public.licenses).

La clave secreta NUNCA va escrita en este archivo (que sí se versiona en
git): se lee de license_server_secret.json, un archivo local que está en
.gitignore. Crea ese archivo junto a este script con:
    { "service_role_key": "tu-clave-service-role-aqui" }
"""
import json
import os
import requests

from license_server import SUPABASE_URL

_SECRET_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "license_server_secret.json")
_TIMEOUT = 8


def _load_service_key() -> str:
    try:
        with open(_SECRET_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("service_role_key", "")
    except (FileNotFoundError, json.JSONDecodeError):
        return ""


def is_configured() -> bool:
    return "TU-PROYECTO" not in SUPABASE_URL and bool(_load_service_key())


def register_license(key: str, max_devices: int = 1, note: str = None) -> bool:
    """Da de alta una clave en el servidor para que pueda activarse.
    Retorna True si quedó registrada (o ya existía)."""
    service_key = _load_service_key()
    if not is_configured():
        raise RuntimeError("license_server_admin no está configurado (faltan credenciales de Supabase).")

    url = f"{SUPABASE_URL}/rest/v1/licenses"
    headers = {
        "apikey": service_key,
        "Authorization": f"Bearer {service_key}",
        "Content-Type": "application/json",
        "Prefer": "resolution=ignore-duplicates,return=minimal",
    }
    payload = {"key": key, "max_devices": max_devices}
    if note:
        payload["note"] = note

    resp = requests.post(url, json=payload, headers=headers, timeout=_TIMEOUT)
    return resp.status_code in (200, 201, 409)

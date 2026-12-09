"""
Cliente del servidor de licencias (Supabase). Solo se usa en el momento de
ACTIVAR o REACTIVAR una clave en un equipo nuevo -- el uso diario de la app
sigue siendo 100% offline (ver license_manager.is_activated()).

La clave "anon" de abajo es pública por diseño de Supabase: solo puede
ejecutar la función activate_license(...), que es la única puerta de
entrada (ver supabase_licencias_setup.sql) -- no puede leer ni escribir
las tablas directamente gracias a Row Level Security.
"""
import requests

# TODO: reemplazar con los valores reales del proyecto Supabase
# (Project Settings → API → Project URL / anon public key).
SUPABASE_URL = "https://TU-PROYECTO.supabase.co"
SUPABASE_ANON_KEY = "TU-ANON-KEY-AQUI"

_TIMEOUT = 8  # segundos


class LicenseServerError(Exception):
    """Fallo de red / servidor al intentar activar (sin internet, timeout, etc.)."""


def is_server_configured() -> bool:
    return "TU-PROYECTO" not in SUPABASE_URL and "TU-ANON-KEY" not in SUPABASE_ANON_KEY


def activate_on_server(key: str, fingerprint: str) -> dict:
    """Llama a la función Postgres activate_license vía RPC de Supabase.

    Retorna un dict como {'ok': True, 'reason': 'activated'} o
    {'ok': False, 'reason': 'device_limit_reached', 'max_devices': 1, 'activados': 1}.
    Lanza LicenseServerError si no hay internet, timeout, o el proyecto
    Supabase aún no está configurado (placeholders sin reemplazar).
    """
    if not is_server_configured():
        raise LicenseServerError("El servidor de licencias no está configurado todavía.")

    url = f"{SUPABASE_URL}/rest/v1/rpc/activate_license"
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"p_key": key, "p_fingerprint": fingerprint}

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as ex:
        raise LicenseServerError(f"No se pudo contactar al servidor de licencias: {ex}") from ex

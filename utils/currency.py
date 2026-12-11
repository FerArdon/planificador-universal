"""
Moneda de la app: símbolo y formato de montos.

La moneda se guarda por usuario en User.preferences (JSON) con la clave
"currency". Por defecto Lempiras (HNL). No hay conversión de tipo de cambio: solo se
cambia el símbolo. Formato: símbolo + coma de miles + punto decimal,
siempre 2 decimales (L 1,250.50 / $1,250.50 / €1,250.50 / -L 1,250.50).
"""
import json

DEFAULT_CURRENCY = "HNL"

# código -> (símbolo como prefijo, nombre para el selector)
CURRENCIES = {
    "HNL": ("L ", "Lempiras (HNL, L)"),
    "USD": ("$", "Dólares (USD, $)"),
    "EUR": ("€", "Euros (EUR, €)"),
}


def _load_prefs(user) -> dict:
    raw = getattr(user, "preferences", None)
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except (TypeError, ValueError):
        return {}


def get_currency(user=None) -> str:
    """Código de moneda del usuario (HNL si no tiene o es inválido)."""
    code = _load_prefs(user).get("currency") if user is not None else None
    return code if code in CURRENCIES else DEFAULT_CURRENCY


def set_currency(db, user, code: str) -> None:
    """Guarda la moneda en User.preferences, respetando las demás claves."""
    if code not in CURRENCIES:
        raise ValueError(f"Moneda no soportada: {code}")
    from database import User
    user_in_db = db.query(User).filter(User.id == user.id).first()
    target = user_in_db or user
    prefs = _load_prefs(target)
    prefs["currency"] = code
    target.preferences = json.dumps(prefs, ensure_ascii=False)
    db.commit()
    if target is not user:
        user.preferences = target.preferences


def currency_symbol(user_or_code=None) -> str:
    code = user_or_code if isinstance(user_or_code, str) else get_currency(user_or_code)
    return CURRENCIES.get(code, CURRENCIES[DEFAULT_CURRENCY])[0]


def format_money(amount, user_or_code=None) -> str:
    """format_money(1250.5, user) -> '$1,250.50'; negativos: '-$1,250.50'."""
    try:
        value = float(amount or 0)
    except (TypeError, ValueError):
        value = 0.0
    symbol = currency_symbol(user_or_code)
    sign = "-" if value < 0 else ""
    return f"{sign}{symbol}{abs(value):,.2f}"

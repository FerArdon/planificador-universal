"""
Validación centralizada de formularios para Planificador Universal.

Uso básico:
    from utils.validators import ValidationResult, validate_task, validate_transaction

    result = validate_task(titulo="", etiqueta="trabajo")
    if not result.ok:
        print(result.errors)  # {"titulo": "El título es obligatorio"}
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ValidationResult:
    errors: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0

    def first_error(self) -> str:
        """Retorna el primer mensaje de error para mostrarlo en un SnackBar."""
        return next(iter(self.errors.values()), "")


# ---------------------------------------------------------------------------
# Helpers internos
# ---------------------------------------------------------------------------

def _required(value: Any, field_name: str, errors: dict, label: str) -> bool:
    """Valida que el campo no esté vacío. Retorna True si es válido."""
    if not value or (isinstance(value, str) and not value.strip()):
        errors[field_name] = f"{label} es obligatorio."
        return False
    return True


def _max_length(value: str, field_name: str, errors: dict, label: str, max_len: int) -> bool:
    if value and len(value.strip()) > max_len:
        errors[field_name] = f"{label} no puede superar {max_len} caracteres."
        return False
    return True


def _positive_number(value: Any, field_name: str, errors: dict, label: str) -> bool:
    """Valida que el valor sea un número positivo."""
    try:
        num = float(value)
        if num <= 0:
            errors[field_name] = f"{label} debe ser mayor a 0."
            return False
    except (TypeError, ValueError):
        errors[field_name] = f"{label} debe ser un número válido."
        return False
    return True


# ---------------------------------------------------------------------------
# Validadores por dominio
# ---------------------------------------------------------------------------

def validate_task(titulo: str, etiqueta: str = "") -> ValidationResult:
    """Valida los campos del formulario de tareas."""
    errors = {}
    _required(titulo, "titulo", errors, "El título")
    _max_length(titulo, "titulo", errors, "El título", max_len=200)
    if etiqueta:
        _max_length(etiqueta, "etiqueta", errors, "La etiqueta", max_len=50)
    return ValidationResult(errors=errors)


def validate_transaction(descripcion: str, monto: Any, tipo: str) -> ValidationResult:
    """Valida los campos del formulario de transacciones financieras."""
    errors = {}
    _required(descripcion, "descripcion", errors, "La descripción")
    _max_length(descripcion, "descripcion", errors, "La descripción", max_len=150)
    if "monto" not in errors:
        _positive_number(monto, "monto", errors, "El monto")
    if not tipo:
        errors["tipo"] = "Selecciona un tipo (Ingreso / Egreso)."
    return ValidationResult(errors=errors)


def validate_journal_entry(contenido: str) -> ValidationResult:
    """Valida el contenido de una entrada de diario."""
    errors = {}
    _required(contenido, "contenido", errors, "El contenido")
    _max_length(contenido, "contenido", errors, "El contenido", max_len=5000)
    return ValidationResult(errors=errors)


def validate_habit(nombre: str, meta_diaria: Any = 1) -> ValidationResult:
    """Valida los campos de un hábito."""
    errors = {}
    _required(nombre, "nombre", errors, "El nombre")
    _max_length(nombre, "nombre", errors, "El nombre", max_len=100)
    try:
        meta = int(meta_diaria)
        if meta < 1:
            errors["meta_diaria"] = "La meta diaria debe ser al menos 1."
    except (TypeError, ValueError):
        errors["meta_diaria"] = "La meta diaria debe ser un número entero."
    return ValidationResult(errors=errors)


def validate_register(username: str, password: str, full_name: str = "") -> ValidationResult:
    """Valida los campos de registro de usuario."""
    errors = {}
    _required(username, "username", errors, "El nombre de usuario")
    _max_length(username, "username", errors, "El nombre de usuario", max_len=50)
    if username and not username.strip().replace("_", "").replace("-", "").isalnum():
        errors["username"] = "El nombre de usuario solo puede contener letras, números, _ y -."

    _required(password, "password", errors, "La contraseña")
    if password and len(password) < 6:
        errors["password"] = "La contraseña debe tener al menos 6 caracteres."

    if full_name:
        _max_length(full_name, "full_name", errors, "El nombre completo", max_len=100)

    return ValidationResult(errors=errors)


def validate_event(titulo: str, fecha_inicio: Any) -> ValidationResult:
    """Valida los campos de un evento de calendario."""
    errors = {}
    _required(titulo, "titulo", errors, "El título")
    _max_length(titulo, "titulo", errors, "El título", max_len=150)
    if not fecha_inicio:
        errors["fecha_inicio"] = "La fecha de inicio es obligatoria."
    return ValidationResult(errors=errors)

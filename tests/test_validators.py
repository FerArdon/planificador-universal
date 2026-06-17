"""
Tests para utils/validators.py
Valida todos los validadores de formularios del sistema.
"""
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validators import (
    validate_task,
    validate_transaction,
    validate_journal_entry,
    validate_habit,
    validate_register,
    validate_event,
    ValidationResult,
)


class TestValidationResult:
    def test_ok_sin_errores(self):
        r = ValidationResult()
        assert r.ok is True

    def test_no_ok_con_errores(self):
        r = ValidationResult(errors={"campo": "Error"})
        assert r.ok is False

    def test_first_error(self):
        r = ValidationResult(errors={"a": "Error A", "b": "Error B"})
        assert r.first_error() == "Error A"

    def test_first_error_vacio(self):
        r = ValidationResult()
        assert r.first_error() == ""


class TestValidateTask:
    def test_titulo_valido(self):
        assert validate_task("Comprar pan").ok is True

    def test_titulo_vacio(self):
        r = validate_task("")
        assert r.ok is False
        assert "titulo" in r.errors

    def test_titulo_solo_espacios(self):
        r = validate_task("   ")
        assert r.ok is False

    def test_titulo_muy_largo(self):
        r = validate_task("A" * 201)
        assert r.ok is False
        assert "titulo" in r.errors

    def test_titulo_limite_exacto(self):
        assert validate_task("A" * 200).ok is True

    def test_etiqueta_opcional_valida(self):
        assert validate_task("Tarea", etiqueta="trabajo").ok is True

    def test_etiqueta_muy_larga(self):
        r = validate_task("Tarea", etiqueta="x" * 51)
        assert r.ok is False
        assert "etiqueta" in r.errors


class TestValidateTransaction:
    def test_transaccion_valida(self):
        assert validate_transaction("Salario", "1500.50", "Ingreso").ok is True

    def test_descripcion_vacia(self):
        r = validate_transaction("", "100", "Ingreso")
        assert r.ok is False
        assert "descripcion" in r.errors

    def test_monto_invalido_texto(self):
        r = validate_transaction("Comida", "abc", "Egreso")
        assert r.ok is False
        assert "monto" in r.errors

    def test_monto_cero(self):
        r = validate_transaction("Comida", "0", "Egreso")
        assert r.ok is False
        assert "monto" in r.errors

    def test_monto_negativo(self):
        r = validate_transaction("Comida", "-50", "Egreso")
        assert r.ok is False

    def test_tipo_faltante(self):
        r = validate_transaction("Comida", "100", None)
        assert r.ok is False
        assert "tipo" in r.errors

    def test_multiples_errores(self):
        r = validate_transaction("", "abc", None)
        assert len(r.errors) >= 2


class TestValidateJournalEntry:
    def test_entrada_valida(self):
        assert validate_journal_entry("Hoy fue un buen día.").ok is True

    def test_entrada_vacia(self):
        r = validate_journal_entry("")
        assert r.ok is False
        assert "contenido" in r.errors

    def test_entrada_muy_larga(self):
        r = validate_journal_entry("A" * 5001)
        assert r.ok is False

    def test_entrada_limite_exacto(self):
        assert validate_journal_entry("A" * 5000).ok is True


class TestValidateHabit:
    def test_habito_valido(self):
        assert validate_habit("Ejercicio", meta_diaria=1).ok is True

    def test_nombre_vacio(self):
        r = validate_habit("")
        assert r.ok is False

    def test_meta_cero(self):
        r = validate_habit("Leer", meta_diaria=0)
        assert r.ok is False
        assert "meta_diaria" in r.errors

    def test_meta_negativa(self):
        r = validate_habit("Leer", meta_diaria=-1)
        assert r.ok is False

    def test_meta_texto(self):
        r = validate_habit("Leer", meta_diaria="abc")
        assert r.ok is False


class TestValidateRegister:
    def test_registro_valido(self):
        assert validate_register("fernando", "segura123").ok is True

    def test_username_vacio(self):
        r = validate_register("", "password")
        assert r.ok is False
        assert "username" in r.errors

    def test_password_muy_corta(self):
        r = validate_register("user", "123")
        assert r.ok is False
        assert "password" in r.errors

    def test_password_limite(self):
        assert validate_register("user", "123456").ok is True

    def test_username_caracteres_invalidos(self):
        r = validate_register("user name!", "password123")
        assert r.ok is False
        assert "username" in r.errors

    def test_nombre_completo_opcional(self):
        assert validate_register("user", "password", full_name="Fernando Rdz").ok is True


class TestValidateEvent:
    def test_evento_valido(self):
        from datetime import datetime
        assert validate_event("Reunión", datetime.now()).ok is True

    def test_titulo_vacio(self):
        r = validate_event("", "2026-04-01")
        assert r.ok is False

    def test_fecha_faltante(self):
        r = validate_event("Reunión", None)
        assert r.ok is False
        assert "fecha_inicio" in r.errors

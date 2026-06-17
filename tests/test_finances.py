"""
Tests para el modelo Finanza y lógica de balance.
Valida CRUD de transacciones y cálculo de balance.
"""
import pytest
from datetime import datetime
from database import Finanza


class TestTransacciones:
    def test_crear_ingreso(self, db, usuario):
        t = Finanza(
            descripcion="Salario",
            monto=1500.0,
            tipo="Ingreso",
            user_id=usuario.id,
        )
        db.add(t)
        db.commit()

        resultado = db.query(Finanza).filter_by(user_id=usuario.id).first()
        assert resultado is not None
        assert resultado.monto == 1500.0
        assert resultado.tipo == "Ingreso"

    def test_crear_egreso(self, db, usuario):
        t = Finanza(
            descripcion="Renta",
            monto=800.0,
            tipo="Egreso",
            user_id=usuario.id,
        )
        db.add(t)
        db.commit()

        resultado = db.query(Finanza).filter_by(user_id=usuario.id).first()
        assert resultado.tipo == "Egreso"

    def test_balance_positivo(self, db, usuario):
        db.add(Finanza(descripcion="Sueldo", monto=2000.0, tipo="Ingreso", user_id=usuario.id))
        db.add(Finanza(descripcion="Comida", monto=300.0, tipo="Egreso", user_id=usuario.id))
        db.commit()

        balance = _calcular_balance(db, usuario.id)
        assert balance == pytest.approx(1700.0)

    def test_balance_negativo(self, db, usuario):
        db.add(Finanza(descripcion="Sueldo", monto=500.0, tipo="Ingreso", user_id=usuario.id))
        db.add(Finanza(descripcion="Deuda", monto=1000.0, tipo="Egreso", user_id=usuario.id))
        db.commit()

        balance = _calcular_balance(db, usuario.id)
        assert balance == pytest.approx(-500.0)

    def test_balance_cero_sin_transacciones(self, db, usuario):
        balance = _calcular_balance(db, usuario.id)
        assert balance == 0.0

    def test_eliminar_transaccion(self, db, usuario):
        t = Finanza(descripcion="Ingreso temporal", monto=100.0, tipo="Ingreso", user_id=usuario.id)
        db.add(t)
        db.commit()

        db.delete(t)
        db.commit()

        count = db.query(Finanza).filter_by(user_id=usuario.id).count()
        assert count == 0

    def test_multiples_usuarios_no_mezclan_finanzas(self, db):
        from database import User
        u1 = User(username="user1", password_hash="pw1", xp=0, level=1, puntos=0)
        u2 = User(username="user2", password_hash="pw2", xp=0, level=1, puntos=0)
        db.add_all([u1, u2])
        db.commit()

        db.add(Finanza(descripcion="Ingreso u1", monto=1000.0, tipo="Ingreso", user_id=u1.id))
        db.add(Finanza(descripcion="Ingreso u2", monto=500.0, tipo="Ingreso", user_id=u2.id))
        db.commit()

        balance_u1 = _calcular_balance(db, u1.id)
        balance_u2 = _calcular_balance(db, u2.id)

        assert balance_u1 == pytest.approx(1000.0)
        assert balance_u2 == pytest.approx(500.0)

    def test_paginacion_transacciones(self, db, usuario):
        """Verifica que LIMIT/OFFSET retorna los registros correctos."""
        for i in range(25):
            db.add(Finanza(descripcion=f"Trans {i}", monto=10.0, tipo="Ingreso", user_id=usuario.id))
        db.commit()

        pagina1 = db.query(Finanza).filter_by(user_id=usuario.id).order_by(Finanza.fecha.desc()).limit(10).offset(0).all()
        pagina2 = db.query(Finanza).filter_by(user_id=usuario.id).order_by(Finanza.fecha.desc()).limit(10).offset(10).all()
        pagina3 = db.query(Finanza).filter_by(user_id=usuario.id).order_by(Finanza.fecha.desc()).limit(10).offset(20).all()

        assert len(pagina1) == 10
        assert len(pagina2) == 10
        assert len(pagina3) == 5

        # Verificar que no se repiten registros entre páginas
        ids_p1 = {t.id for t in pagina1}
        ids_p2 = {t.id for t in pagina2}
        assert ids_p1.isdisjoint(ids_p2)


def _calcular_balance(db, user_id: int) -> float:
    """Helper: replica la lógica de FinancesView.calcular_balance()."""
    transacciones = db.query(Finanza).filter(Finanza.user_id == user_id).all()
    ingresos = sum(t.monto for t in transacciones if t.tipo == "Ingreso")
    egresos = sum(t.monto for t in transacciones if t.tipo == "Egreso")
    return ingresos - egresos

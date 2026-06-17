"""
Tests para el sistema de notificaciones.
Valida creación, estados y lógica de programación.
"""
import pytest
from datetime import datetime, timedelta
from database import Notificacion, Tarea


class TestNotificaciones:
    def test_crear_notificacion(self, db, usuario):
        n = Notificacion(
            titulo="Test",
            mensaje="Mensaje de prueba",
            tipo="test",
            user_id=usuario.id,
            fecha_programada=datetime.now(),
        )
        db.add(n)
        db.commit()

        resultado = db.query(Notificacion).filter_by(user_id=usuario.id).first()
        assert resultado is not None
        assert resultado.leida is False
        assert resultado.notificada is False

    def test_marcar_como_leida(self, db, usuario):
        n = Notificacion(
            titulo="Test",
            mensaje="Mensaje",
            tipo="info",
            user_id=usuario.id,
            fecha_programada=datetime.now(),
        )
        db.add(n)
        db.commit()

        n.leida = True
        db.commit()
        db.refresh(n)

        assert n.leida is True

    def test_notificaciones_pendientes_query(self, db, usuario):
        """Solo deben aparecer las notificaciones no enviadas y ya vencidas."""
        ahora = datetime.now()
        pasada = ahora - timedelta(minutes=5)
        futura = ahora + timedelta(hours=1)

        db.add(Notificacion(titulo="Pasada", mensaje="", tipo="x", user_id=usuario.id,
                            fecha_programada=pasada, notificada=False))
        db.add(Notificacion(titulo="Futura", mensaje="", tipo="x", user_id=usuario.id,
                            fecha_programada=futura, notificada=False))
        db.add(Notificacion(titulo="Ya enviada", mensaje="", tipo="x", user_id=usuario.id,
                            fecha_programada=pasada, notificada=True))
        db.commit()

        pendientes = db.query(Notificacion).filter(
            Notificacion.user_id == usuario.id,
            Notificacion.notificada == False,
            Notificacion.fecha_programada <= ahora,
        ).all()

        assert len(pendientes) == 1
        assert pendientes[0].titulo == "Pasada"

    def test_tareas_proximas_a_vencer(self, db, usuario):
        """Query de tareas que vencen en los próximos 30 minutos."""
        ahora = datetime.now()
        en_15_min = ahora + timedelta(minutes=15)
        en_2_horas = ahora + timedelta(hours=2)

        tarea_proxima = Tarea(titulo="Urgente", completada=False,
                              fecha_entrega=en_15_min, user_id=usuario.id)
        tarea_lejana = Tarea(titulo="Lejana", completada=False,
                             fecha_entrega=en_2_horas, user_id=usuario.id)
        tarea_completada = Tarea(titulo="Hecha", completada=True,
                                 fecha_entrega=en_15_min, user_id=usuario.id)
        db.add_all([tarea_proxima, tarea_lejana, tarea_completada])
        db.commit()

        proximas = db.query(Tarea).filter(
            Tarea.user_id == usuario.id,
            Tarea.completada == False,
            Tarea.fecha_entrega <= ahora + timedelta(minutes=30),
            Tarea.fecha_entrega >= ahora,
        ).all()

        assert len(proximas) == 1
        assert proximas[0].titulo == "Urgente"

    def test_alerta_financiera_threshold(self, db, usuario):
        """La alerta de gastos se dispara al superar $1000 en el mes."""
        from database import Finanza
        ahora = datetime.now()

        for monto in [300.0, 400.0, 400.0]:  # total = 1100
            db.add(Finanza(descripcion="Gasto", monto=monto, tipo="Egreso",
                           user_id=usuario.id, fecha=ahora))
        db.commit()

        primer_dia_mes = datetime(ahora.year, ahora.month, 1)
        gastos = db.query(Finanza).filter(
            Finanza.user_id == usuario.id,
            Finanza.tipo == "Egreso",
            Finanza.fecha >= primer_dia_mes,
        ).all()
        total = sum(f.monto for f in gastos)

        assert total > 1000  # debe dispararse la alerta

    def test_notificaciones_solo_del_usuario_actual(self, db):
        """Notificaciones de otro usuario no aparecen en la query."""
        from database import User
        u1 = User(username="u1", password_hash="pw", xp=0, level=1, puntos=0)
        u2 = User(username="u2", password_hash="pw", xp=0, level=1, puntos=0)
        db.add_all([u1, u2])
        db.commit()

        db.add(Notificacion(titulo="De u1", mensaje="", tipo="x",
                            user_id=u1.id, fecha_programada=datetime.now()))
        db.add(Notificacion(titulo="De u2", mensaje="", tipo="x",
                            user_id=u2.id, fecha_programada=datetime.now()))
        db.commit()

        notifs_u1 = db.query(Notificacion).filter_by(user_id=u1.id).all()
        assert len(notifs_u1) == 1
        assert notifs_u1[0].titulo == "De u1"

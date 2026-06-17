"""
Tests de integridad de modelos y relaciones en la base de datos.
Valida constraints, defaults y relaciones entre tablas.
"""
import pytest
from datetime import datetime
from database import User, Tarea, Diario, Habito, HabitoLog
import sqlalchemy.exc


class TestUserModel:
    def test_crear_usuario_minimo(self, db):
        u = User(username="nuevo", password_hash="hash_seguro", xp=0, level=1, puntos=0)
        db.add(u)
        db.commit()
        db.refresh(u)
        assert u.id is not None

    def test_username_unico(self, db):
        db.add(User(username="duplicado", password_hash="pw1", xp=0, level=1, puntos=0))
        db.commit()
        db.add(User(username="duplicado", password_hash="pw2", xp=0, level=1, puntos=0))
        with pytest.raises(Exception):  # IntegrityError
            db.commit()

    def test_xp_default_cero(self, db):
        u = User(username="newuser", password_hash="pw", xp=0, level=1, puntos=0)
        db.add(u)
        db.commit()
        assert u.xp == 0
        assert u.level == 1


class TestTareaModel:
    def test_tarea_completada_default_false(self, db, usuario):
        t = Tarea(titulo="Mi tarea", user_id=usuario.id)
        db.add(t)
        db.commit()
        db.refresh(t)
        assert t.completada is False

    def test_completar_tarea(self, db, usuario):
        t = Tarea(titulo="Tarea pendiente", user_id=usuario.id)
        db.add(t)
        db.commit()

        t.completada = True
        db.commit()
        db.refresh(t)
        assert t.completada is True

    def test_paginacion_tareas(self, db, usuario):
        for i in range(30):
            db.add(Tarea(titulo=f"Tarea {i}", user_id=usuario.id))
        db.commit()

        pagina = db.query(Tarea).filter_by(user_id=usuario.id).limit(10).offset(0).all()
        assert len(pagina) == 10

        total = db.query(Tarea).filter_by(user_id=usuario.id).count()
        assert total == 30

    def test_eliminar_tarea(self, db, usuario):
        t = Tarea(titulo="Borrar esto", user_id=usuario.id)
        db.add(t)
        db.commit()

        db.delete(t)
        db.commit()

        assert db.query(Tarea).filter_by(user_id=usuario.id).count() == 0


class TestDiarioModel:
    def test_guardar_entrada(self, db, usuario):
        entrada = Diario(contenido="Hoy fue un buen día.", user_id=usuario.id)
        db.add(entrada)
        db.commit()
        db.refresh(entrada)
        assert entrada.id is not None
        assert entrada.sentimiento is None  # Sin análisis IA aún

    def test_paginacion_diario(self, db, usuario):
        for i in range(15):
            db.add(Diario(contenido=f"Entrada {i}", user_id=usuario.id))
        db.commit()

        pagina1 = db.query(Diario).filter_by(user_id=usuario.id).order_by(Diario.fecha.desc()).limit(10).offset(0).all()
        pagina2 = db.query(Diario).filter_by(user_id=usuario.id).order_by(Diario.fecha.desc()).limit(10).offset(10).all()

        assert len(pagina1) == 10
        assert len(pagina2) == 5


class TestHabitos:
    def test_crear_habito(self, db, usuario):
        h = Habito(nombre="Ejercicio", categoria="salud", user_id=usuario.id)
        db.add(h)
        db.commit()
        db.refresh(h)
        assert h.meta_diaria == 1  # default

    def test_registrar_log_habito(self, db, usuario):
        h = Habito(nombre="Leer", user_id=usuario.id)
        db.add(h)
        db.commit()

        log = HabitoLog(habito_id=h.id, completado=True)
        db.add(log)
        db.commit()

        resultado = db.query(HabitoLog).filter_by(habito_id=h.id).first()
        assert resultado.completado is True

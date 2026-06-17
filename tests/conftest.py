"""
Fixtures compartidos para todos los tests.
Usa SQLite en memoria para aislamiento completo — cada test parte de cero.
"""
import pytest
import sys
import os

# Asegurar que el directorio raíz esté en el path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, User, Tarea, Finanza, Diario, Notificacion, Logro, LogroUsuario


@pytest.fixture(scope="function")
def db():
    """Sesión de base de datos en memoria. Se destruye tras cada test."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def usuario(db):
    """Usuario de prueba ya guardado en la DB."""
    u = User(
        username="testuser",
        password_hash="hashed_pw",
        full_name="Usuario Test",
        xp=0,
        level=1,
        puntos=0,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@pytest.fixture
def logro_basico(db):
    """Logro de prueba disponible en la DB."""
    logro = Logro(
        codigo="test_logro",
        nombre="Logro de Prueba",
        descripcion="Para testing",
        icono="star",
        xp_recompensa=100,
    )
    db.add(logro)
    db.commit()
    db.refresh(logro)
    return logro

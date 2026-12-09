from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Date, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import datetime
import os
import shutil

Base = declarative_base()

# ── Ruta absoluta de la base de datos ────────────────────────────────────────
# Funciona tanto en desarrollo (script Python) como en producción (PyInstaller)
import sys as _sys

def _get_db_dir() -> str:
    if getattr(_sys, "frozen", False):
        # Empaquetado con PyInstaller / flet pack → directorio del .exe
        return os.path.dirname(_sys.executable)
    # Desarrollo → directorio de este mismo archivo
    return os.path.dirname(os.path.abspath(__file__))

_DB_DIR  = _get_db_dir()
_DB_PATH = os.path.join(_DB_DIR, "planificador_universal.db")
# ─────────────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    security_question = Column(String, nullable=True)
    security_answer_hash = Column(String, nullable=True)
    full_name = Column(String)
    profile_pic = Column(String)
    preferences = Column(String)
    xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    puntos = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Tarea(Base):
    __tablename__ = 'tareas'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    etiqueta = Column(String)
    completada = Column(Boolean, default=False)
    fecha_entrega = Column(DateTime)
    prioridad = Column(Integer, default=2)
    user_id = Column(Integer, ForeignKey('users.id'))
    # Asignación ligera entre cuentas que comparten esta misma base de datos local
    # (p.ej. varias personas usando la app en la misma computadora). No implica
    # ningún tipo de equipo/proyecto compartido entre instalaciones distintas.
    asignado_a_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    user = relationship("User", foreign_keys=[user_id])
    asignado_a = relationship("User", foreign_keys=[asignado_a_id])

# [Resto de tablas: Finanza, Diario, Bienestar, RuedaVida, Evento, etc. se mantienen igual]
class Finanza(Base):
    __tablename__ = 'finanzas'
    id = Column(Integer, primary_key=True)
    descripcion = Column(String, nullable=False)
    monto = Column(Float, nullable=False)
    tipo = Column(String) 
    categoria = Column(String)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

class Diario(Base):
    __tablename__ = 'diario'
    id = Column(Integer, primary_key=True)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    contenido = Column(String, nullable=False)
    sentimiento = Column(String)
    user_id = Column(Integer, ForeignKey('users.id'))

class Bienestar(Base):
    __tablename__ = 'bienestar'
    id = Column(Integer, primary_key=True)
    fecha = Column(Date, default=datetime.date.today)
    vasos_agua = Column(Integer, default=0)
    horas_sueno = Column(Float, default=0.0)
    mood = Column(String)
    user_id = Column(Integer, ForeignKey('users.id'))

class RuedaVida(Base):
    __tablename__ = 'rueda_vida'
    id = Column(Integer, primary_key=True)
    fecha = Column(Date, default=datetime.date.today)
    salud = Column(Integer, default=5)
    dinero = Column(Integer, default=5)
    amor = Column(Integer, default=5)
    trabajo = Column(Integer, default=5)
    ocio = Column(Integer, default=5)
    crecimiento = Column(Integer, default=5)
    familia = Column(Integer, default=5)
    entorno = Column(Integer, default=5)
    user_id = Column(Integer, ForeignKey('users.id'))

class Notificacion(Base):
    __tablename__ = 'notificaciones'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    mensaje = Column(String, nullable=False)
    tipo = Column(String) 
    leida = Column(Boolean, default=False)
    notificada = Column(Boolean, default=False)
    fecha_programada = Column(DateTime, default=datetime.datetime.utcnow)
    fecha_creacion = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

class Evento(Base):
    __tablename__ = 'eventos'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    descripcion = Column(String)
    fecha_inicio = Column(DateTime, nullable=False)
    fecha_fin = Column(DateTime)
    tipo = Column(String) 
    color = Column(String)
    user_id = Column(Integer, ForeignKey('users.id'))

class PreferenciaAudio(Base):
    __tablename__ = 'preferencias_audio'
    id = Column(Integer, primary_key=True)
    volumen = Column(Float, default=0.5)
    sonido_id = Column(String, default="lluvia")
    sonido_activo = Column(Boolean, default=False)

class UsoSonido(Base):
    __tablename__ = 'uso_sonido'
    id = Column(Integer, primary_key=True)
    nombre_sonido = Column(String, unique=True)
    minutos_totales = Column(Float, default=0.0)

class MoodLog(Base):
    __tablename__ = 'mood_logs'
    id = Column(Integer, primary_key=True)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    mood = Column(String)
    valor_emocional = Column(Integer)
    user_id = Column(Integer, ForeignKey('users.id'))

class Nota(Base):
    __tablename__ = 'notas'
    id = Column(Integer, primary_key=True)
    contenido = Column(String, nullable=False)
    fecha_creacion = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

class Habito(Base):
    __tablename__ = 'habitos'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    categoria = Column(String)
    meta_diaria = Column(Integer, default=1)
    icono = Column(String, default="star")
    fecha_creacion = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

class HabitoLog(Base):
    __tablename__ = 'habitos_logs'
    id = Column(Integer, primary_key=True)
    habito_id = Column(Integer, ForeignKey('habitos.id'))
    fecha = Column(Date, default=datetime.datetime.utcnow().date)
    completado = Column(Boolean, default=True)

class Logro(Base):
    __tablename__ = 'logros'
    id = Column(Integer, primary_key=True)
    codigo = Column(String, unique=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(String)
    icono = Column(String)
    xp_recompensa = Column(Integer, default=100)

class LogroUsuario(Base):
    __tablename__ = 'logros_usuarios'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    logro_id = Column(Integer, ForeignKey('logros.id'))
    fecha_obtenido = Column(DateTime, default=datetime.datetime.utcnow)

class PomodoroSession(Base):
    __tablename__ = 'pomodoro_sessions'
    id = Column(Integer, primary_key=True)
    duracion = Column(Integer)
    tarea_id = Column(Integer, ForeignKey('tareas.id'), nullable=True)
    descripcion_tarea = Column(String, nullable=True)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

class VisionItem(Base):
    __tablename__ = 'vision_items'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    descripcion = Column(String, default="")
    categoria = Column(String, default="General")
    color = Column(String, default="blue")
    fecha_creacion = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey('users.id'))

# CONFIGURACION
engine = None
Session = sessionmaker()

def _auto_migrate(engine):
    """Agrega columnas nuevas del modelo a tablas que ya existían con un
    esquema más viejo (ej. una instalación previa del .exe). create_all()
    solo crea tablas nuevas, nunca agrega columnas a una tabla existente."""
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    with engine.connect() as conn:
        for table in Base.metadata.tables.values():
            if table.name not in existing_tables:
                continue
            existing_cols = {c["name"] for c in inspector.get_columns(table.name)}
            for column in table.columns:
                if column.name in existing_cols:
                    continue
                col_type = column.type.compile(engine.dialect)
                conn.execute(text(f'ALTER TABLE {table.name} ADD COLUMN "{column.name}" {col_type}'))
        conn.commit()


def init_db(timeout=5.0):
    global engine
    engine = create_engine(
        f"sqlite:///{_DB_PATH}",
        connect_args={"timeout": timeout}
    )
    Base.metadata.create_all(engine)
    _auto_migrate(engine)
    Session.configure(bind=engine)

def get_session():
    return Session()

# MOTOR DE BACKUP
def create_backup():
    db_name = _DB_PATH
    backup_folder = os.path.join(_DB_DIR, "backups")
    if not os.path.exists(backup_folder):
        os.makedirs(backup_folder)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_folder, f"backup_{timestamp}.db")
    
    try:
        shutil.copy2(db_name, backup_path)
        print(f"✅ Backup creado en: {backup_path}")
        return True
    except Exception as e:
        print(f"❌ Error en backup: {e}")
        return False

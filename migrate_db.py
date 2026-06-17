import sqlite3
import os

def migrate():
    db_path = 'planificador_universal.db'
    if not os.path.exists(db_path):
        print("Base de datos no encontrada, se creará automáticamente al iniciar la app.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Nuevas columnas en tablas existentes
    migration_steps = [
        ("tareas", "asignado_a_id", "INTEGER"),
        ("proyectos", "equipo_id", "INTEGER"),
        ("pomodoro_sessions", "descripcion_tarea", "TEXT"),
        ("notificaciones", "notificada", "BOOLEAN"),
        ("notificaciones", "fecha_programada", "DATETIME"),
    ]

    for table, column, col_type in migration_steps:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
            print(f"✅ Columna '{column}' añadida a '{table}'.")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                pass # Ya existe
            else:
                print(f"⚠️ Error en {table}.{column}: {e}")

    # 2. Las tablas nuevas se crean automáticamente con Base.metadata.create_all(engine) 
    # en init_db() del archivo database.py, así que no es necesario crearlas aquí manualmente
    # si usamos SQLAlchemy. Solo las columnas nuevas en tablas viejas necesitan ALTER TABLE.
    
    conn.commit()
    conn.close()
    print("🚀 Migración de base de datos completada.")

if __name__ == "__main__":
    migrate()

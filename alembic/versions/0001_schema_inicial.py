"""Schema inicial - todas las tablas existentes

Revision ID: 0001
Revises:
Create Date: 2026-03-30

Esta migración representa el estado inicial del schema. Si la DB ya existe
con tablas creadas por create_all(), esta migración no hace nada (stamp).
Para marcar la DB existente como al día, ejecuta:
    alembic stamp 0001
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Crear tablas solo si no existen (idempotente para DBs ya inicializadas)
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = inspector.get_table_names()

    if 'users' not in existing:
        op.create_table('users',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('username', sa.String(), nullable=False),
            sa.Column('password_hash', sa.String(), nullable=False),
            sa.Column('full_name', sa.String(), nullable=True),
            sa.Column('profile_pic', sa.String(), nullable=True),
            sa.Column('preferences', sa.String(), nullable=True),
            sa.Column('xp', sa.Integer(), nullable=True),
            sa.Column('level', sa.Integer(), nullable=True),
            sa.Column('puntos', sa.Integer(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('username'),
        )

    if 'equipos' not in existing:
        op.create_table('equipos',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('nombre', sa.String(), nullable=False),
            sa.Column('descripcion', sa.String(), nullable=True),
            sa.Column('admin_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'proyectos' not in existing:
        op.create_table('proyectos',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('nombre', sa.String(), nullable=False),
            sa.Column('descripcion', sa.String(), nullable=True),
            sa.Column('equipo_id', sa.Integer(), sa.ForeignKey('equipos.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'tareas' not in existing:
        op.create_table('tareas',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('titulo', sa.String(), nullable=False),
            sa.Column('etiqueta', sa.String(), nullable=True),
            sa.Column('completada', sa.Boolean(), nullable=True),
            sa.Column('fecha_entrega', sa.DateTime(), nullable=True),
            sa.Column('prioridad', sa.Integer(), nullable=True),
            sa.Column('proyecto_id', sa.Integer(), sa.ForeignKey('proyectos.id'), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('asignado_a_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'finanzas' not in existing:
        op.create_table('finanzas',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('descripcion', sa.String(), nullable=False),
            sa.Column('monto', sa.Float(), nullable=False),
            sa.Column('tipo', sa.String(), nullable=True),
            sa.Column('categoria', sa.String(), nullable=True),
            sa.Column('fecha', sa.DateTime(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'diario' not in existing:
        op.create_table('diario',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('fecha', sa.DateTime(), nullable=True),
            sa.Column('contenido', sa.String(), nullable=False),
            sa.Column('sentimiento', sa.String(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'bienestar' not in existing:
        op.create_table('bienestar',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('fecha', sa.Date(), nullable=True),
            sa.Column('vasos_agua', sa.Integer(), nullable=True),
            sa.Column('horas_sueno', sa.Float(), nullable=True),
            sa.Column('mood', sa.String(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'rueda_vida' not in existing:
        op.create_table('rueda_vida',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('fecha', sa.Date(), nullable=True),
            sa.Column('salud', sa.Integer(), nullable=True),
            sa.Column('dinero', sa.Integer(), nullable=True),
            sa.Column('amor', sa.Integer(), nullable=True),
            sa.Column('trabajo', sa.Integer(), nullable=True),
            sa.Column('ocio', sa.Integer(), nullable=True),
            sa.Column('crecimiento', sa.Integer(), nullable=True),
            sa.Column('familia', sa.Integer(), nullable=True),
            sa.Column('entorno', sa.Integer(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'notificaciones' not in existing:
        op.create_table('notificaciones',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('titulo', sa.String(), nullable=False),
            sa.Column('mensaje', sa.String(), nullable=False),
            sa.Column('tipo', sa.String(), nullable=True),
            sa.Column('leida', sa.Boolean(), nullable=True),
            sa.Column('notificada', sa.Boolean(), nullable=True),
            sa.Column('fecha_programada', sa.DateTime(), nullable=True),
            sa.Column('fecha_creacion', sa.DateTime(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'eventos' not in existing:
        op.create_table('eventos',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('titulo', sa.String(), nullable=False),
            sa.Column('descripcion', sa.String(), nullable=True),
            sa.Column('fecha_inicio', sa.DateTime(), nullable=False),
            sa.Column('fecha_fin', sa.DateTime(), nullable=True),
            sa.Column('tipo', sa.String(), nullable=True),
            sa.Column('color', sa.String(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'notas' not in existing:
        op.create_table('notas',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('contenido', sa.String(), nullable=False),
            sa.Column('fecha_creacion', sa.DateTime(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'habitos' not in existing:
        op.create_table('habitos',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('nombre', sa.String(), nullable=False),
            sa.Column('categoria', sa.String(), nullable=True),
            sa.Column('meta_diaria', sa.Integer(), nullable=True),
            sa.Column('icono', sa.String(), nullable=True),
            sa.Column('fecha_creacion', sa.DateTime(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'habitos_logs' not in existing:
        op.create_table('habitos_logs',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('habito_id', sa.Integer(), sa.ForeignKey('habitos.id'), nullable=True),
            sa.Column('fecha', sa.Date(), nullable=True),
            sa.Column('completado', sa.Boolean(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'logros' not in existing:
        op.create_table('logros',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('codigo', sa.String(), nullable=True),
            sa.Column('nombre', sa.String(), nullable=False),
            sa.Column('descripcion', sa.String(), nullable=True),
            sa.Column('icono', sa.String(), nullable=True),
            sa.Column('xp_recompensa', sa.Integer(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('codigo'),
        )

    if 'logros_usuarios' not in existing:
        op.create_table('logros_usuarios',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('logro_id', sa.Integer(), sa.ForeignKey('logros.id'), nullable=True),
            sa.Column('fecha_obtenido', sa.DateTime(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'mood_logs' not in existing:
        op.create_table('mood_logs',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('fecha', sa.DateTime(), nullable=True),
            sa.Column('mood', sa.String(), nullable=True),
            sa.Column('valor_emocional', sa.Integer(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'pomodoro_sessions' not in existing:
        op.create_table('pomodoro_sessions',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('duracion', sa.Integer(), nullable=True),
            sa.Column('tarea_id', sa.Integer(), sa.ForeignKey('tareas.id'), nullable=True),
            sa.Column('descripcion_tarea', sa.String(), nullable=True),
            sa.Column('fecha', sa.DateTime(), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'miembros_equipo' not in existing:
        op.create_table('miembros_equipo',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('equipo_id', sa.Integer(), sa.ForeignKey('equipos.id'), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('rol', sa.String(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'comentarios' not in existing:
        op.create_table('comentarios',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('contenido', sa.String(), nullable=False),
            sa.Column('fecha', sa.DateTime(), nullable=True),
            sa.Column('tarea_id', sa.Integer(), sa.ForeignKey('tareas.id'), nullable=True),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'preferencias_audio' not in existing:
        op.create_table('preferencias_audio',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('volumen', sa.Float(), nullable=True),
            sa.Column('sonido_id', sa.String(), nullable=True),
            sa.Column('sonido_activo', sa.Boolean(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )

    if 'uso_sonido' not in existing:
        op.create_table('uso_sonido',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('nombre_sonido', sa.String(), nullable=True),
            sa.Column('minutos_totales', sa.Float(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('nombre_sonido'),
        )


def downgrade() -> None:
    # Eliminar tablas en orden inverso (respetando foreign keys)
    op.drop_table('uso_sonido')
    op.drop_table('preferencias_audio')
    op.drop_table('comentarios')
    op.drop_table('miembros_equipo')
    op.drop_table('pomodoro_sessions')
    op.drop_table('mood_logs')
    op.drop_table('logros_usuarios')
    op.drop_table('logros')
    op.drop_table('habitos_logs')
    op.drop_table('habitos')
    op.drop_table('notas')
    op.drop_table('eventos')
    op.drop_table('notificaciones')
    op.drop_table('rueda_vida')
    op.drop_table('bienestar')
    op.drop_table('diario')
    op.drop_table('finanzas')
    op.drop_table('tareas')
    op.drop_table('proyectos')
    op.drop_table('equipos')
    op.drop_table('users')

# Migraciones de Base de Datos — Alembic

## Comandos esenciales

### Primera vez (DB ya existe con create_all)
Si ya tienes una DB creada con `create_all()`, márcala como al día:
```bash
alembic stamp 0001
```

### Primera vez (DB nueva)
```bash
alembic upgrade head
```

### Crear nueva migración después de cambiar database.py
```bash
alembic revision --autogenerate -m "descripcion_del_cambio"
alembic upgrade head
```

### Ver estado actual
```bash
alembic current
alembic history
```

### Revertir última migración
```bash
alembic downgrade -1
```

### Revertir todo
```bash
alembic downgrade base
```

## Flujo de trabajo al cambiar el schema

1. Editar modelos en `database.py`
2. `alembic revision --autogenerate -m "nombre_cambio"`
3. Revisar el archivo generado en `alembic/versions/`
4. `alembic upgrade head`

## Nota importante sobre SQLite
SQLite no soporta `ALTER TABLE` nativo. Alembic usa `render_as_batch=True`
que recrea las tablas internamente. Esto es transparente para el usuario.

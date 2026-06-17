# 🚀 Planificador Universal v2.0 - VERSIÓN CORREGIDA

Una aplicación de escritorio completa para gestión personal creada con Python y Flet.

## 🎯 ¿Qué se corrigió?

### Problemas Identificados:
1. ❌ **Archivos faltantes**: No existían `theme.py` ni las carpetas `components/` y `views/`
2. ❌ **Pantalla en blanco**: La app no podía renderizar por falta de componentes
3. ❌ **Flashes de colores**: Causados por errores no controlados durante la carga

### Soluciones Implementadas:
1. ✅ **Estructura completa**: Creados todos los archivos necesarios
2. ✅ **Manejo robusto de errores**: Sistema de diagnóstico visual en caso de fallos
3. ✅ **Validaciones**: Verificación de tipos y controles antes de renderizar
4. ✅ **Navegación mejorada**: Sistema de navegación más estable

## 📁 Estructura del Proyecto

```
planificador_universal/
├── main.py                 # Punto de entrada (CORREGIDO)
├── theme.py                # Definición de temas (NUEVO)
├── database.py             # Modelos de base de datos
├── ai_core.py              # Integración con Gemini AI
├── requirements.txt        # Dependencias
├── install.sh              # Script de instalación (NUEVO)
├── components/
│   └── sidebar.py          # Componente de navegación (NUEVO)
└── views/
    ├── dashboard.py        # Vista principal (NUEVO)
    ├── tasks_view.py       # Gestión de tareas (NUEVO)
    ├── journal_view.py     # Diario personal (NUEVO)
    ├── finances_view.py    # Control financiero (NUEVO)
    └── notebook_view.py    # Notas rápidas (NUEVO)
```

## 🔧 Instalación

### Opción 1: Script Automático (Recomendado)

```bash
chmod +x install.sh
./install.sh
```

### Opción 2: Manual

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Inicializar base de datos
python -c "from database import init_db; init_db()"

# 3. Ejecutar aplicación
python main.py
```

## 🚀 Ejecución

```bash
# Método 1: Python directo
python main.py

# Método 2: Flet CLI
flet run main.py
```

## ✨ Características

### Dashboard Principal
- 📊 Resumen de tareas pendientes
- 💧 Seguimiento de hidratación
- 😴 Control de horas de sueño
- 🎯 Enfoque del día

### Gestión de Tareas
- ✅ Crear, completar y eliminar tareas
- 🏷️ Etiquetas y categorías
- 📅 Fechas de entrega
- 🎨 Interfaz intuitiva

### Diario Personal
- 📝 Entradas de diario con fecha
- 💭 Análisis de sentimientos (Gemini AI)
- 📚 Historial de entradas

### Control Financiero
- 💰 Registro de ingresos y egresos
- 📊 Balance en tiempo real
- 📈 Historial de transacciones

### Notas Rápidas
- 📌 Captura rápida de ideas
- 💡 Recordatorios instantáneos

## 🎨 Personalización

La aplicación usa un tema dorado/crema elegante. Para cambiar colores, edita `theme.py`:

```python
"primary": "#D4AF37",    # Color principal
"secondary": "#F5E6D3",  # Color secundario
"accent": "#C9A961",     # Color de acento
```

## 🔍 Solución de Problemas

### Pantalla en blanco
- ✓ Verifica que todos los archivos en `views/` existan
- ✓ Revisa la consola para mensajes de error
- ✓ Asegúrate de que la base de datos esté inicializada

### Error de base de datos
```bash
rm planificador_universal.db
python -c "from database import init_db; init_db()"
```

### Dependencias faltantes
```bash
pip install --upgrade -r requirements.txt
```

## 🤖 Configuración de Gemini AI (Opcional)

Para habilitar las funciones de IA:

1. Obtén una API key de [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Configura la variable de entorno:

```bash
export GEMINI_API_KEY="tu-api-key-aqui"
```

O edita `ai_core.py` directamente.

## 📝 Notas de Desarrollo

- **Python**: 3.8+
- **Flet**: 0.21.2+
- **SQLAlchemy**: 2.0.0+
- **Base de datos**: SQLite (local)

## 🐛 Reportar Problemas

Si encuentras algún error:
1. Revisa la consola para el stack trace completo
2. Verifica que todos los archivos estén presentes
3. Asegúrate de tener las versiones correctas de las dependencias

## 👨‍💻 Autor

**Fernando** - Planificador Universal v2.0

---

**¡Disfruta tu planificador personal! 🎉**

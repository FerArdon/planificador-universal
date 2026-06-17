# 🚀 GUÍA RÁPIDA DE INICIO

## Fernando, aquí está tu aplicación corregida y lista para usar! 

## ¿Qué Recibiste?

📦 **planificador_universal_corregido.zip** - Contiene todo lo necesario

## 🎯 Instalación en 3 Pasos

### Paso 1: Descomprimir
```bash
unzip planificador_universal_corregido.zip -d planificador_universal
cd planificador_universal
```

### Paso 2: Instalar (Automático)
```bash
chmod +x install.sh
./install.sh
```

O manual si prefieres:
```bash
pip install -r requirements.txt
python -c "from database import init_db; init_db()"
```

### Paso 3: ¡Ejecutar!
```bash
python main.py
```

## ✅ Verificar Instalación

Si quieres asegurarte de que todo está bien:
```bash
python verificar.py
```

## 🐛 Si Algo Falla

### Problema: "ModuleNotFoundError: No module named 'flet'"
**Solución:**
```bash
pip install flet
```

### Problema: Pantalla en blanco
**Solución:**
1. Verifica que existan las carpetas `components/` y `views/`
2. Ejecuta: `python verificar.py`
3. Revisa los mensajes en la consola

### Problema: Error de base de datos
**Solución:**
```bash
rm planificador_universal.db
python -c "from database import init_db; init_db()"
```

## 📂 Estructura de Archivos

```
planificador_universal/
├── 📄 main.py              ← Ejecuta este archivo
├── 📄 theme.py             ← Colores y estilos
├── 📄 database.py          ← Base de datos
├── 📄 ai_core.py           ← IA (Gemini)
├── 📄 requirements.txt     ← Dependencias
├── 🔧 install.sh           ← Instalador automático
├── 🔍 verificar.py         ← Verificador
├── 📁 components/
│   └── sidebar.py          ← Menú lateral
└── 📁 views/
    ├── dashboard.py        ← Vista principal
    ├── tasks_view.py       ← Tareas
    ├── journal_view.py     ← Diario
    ├── finances_view.py    ← Finanzas
    └── notebook_view.py    ← Notas
```

## 🎨 Características Incluidas

✅ Dashboard con estadísticas
✅ Gestión de tareas (crear, completar, eliminar)
✅ Diario personal con historial
✅ Control financiero con balance
✅ Notas rápidas
✅ Tema dorado elegante
✅ Navegación fluida
✅ Manejo robusto de errores

## 🔑 Configuración Opcional: Gemini AI

Para habilitar las funciones de IA:

1. Ve a: https://makersuite.google.com/app/apikey
2. Genera una API key
3. Configura:

```bash
export GEMINI_API_KEY="tu-clave-aqui"
```

O edita `ai_core.py` línea 4.

## 📖 Documentación Completa

- **README.md** - Documentación completa
- **CORRECCIONES.md** - Detalles técnicos de las correcciones

## 🎉 ¡Listo!

Tu aplicación ahora debería funcionar perfectamente. No más pantallas en blanco! 

Si tienes dudas, revisa los archivos de documentación o el código tiene comentarios explicativos.

---

**Creado para Fernando - Febrero 2026**

#!/usr/bin/env python3
"""
Script de verificación para Planificador Universal
Verifica que todos los componentes estén correctamente instalados
"""

import sys
import os

def check_file(filepath, description):
    """Verifica si un archivo existe"""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "✗"
    color = "\033[0;32m" if exists else "\033[0;31m"
    reset = "\033[0m"
    print(f"{color}{status}{reset} {description}: {filepath}")
    return exists

def check_import(module_name, description):
    """Verifica si un módulo puede ser importado"""
    try:
        __import__(module_name)
        print(f"\033[0;32m✓\033[0m {description}: {module_name}")
        return True
    except ImportError as e:
        print(f"\033[0;31m✗\033[0m {description}: {module_name} ({e})")
        return False

def main():
    print("=" * 60)
    print("  VERIFICACIÓN DE INSTALACIÓN - PLANIFICADOR UNIVERSAL")
    print("=" * 60)
    print()
    
    all_ok = True
    
    # 1. Verificar archivos principales
    print("📁 Archivos Principales:")
    files = {
        "main.py": "Script principal",
        "theme.py": "Definición de temas",
        "database.py": "Modelos de base de datos",
        "ai_core.py": "Integración con IA",
        "requirements.txt": "Dependencias",
    }
    
    for filepath, desc in files.items():
        if not check_file(filepath, desc):
            all_ok = False
    
    print()
    
    # 2. Verificar componentes
    print("🧩 Componentes:")
    components = {
        "components/sidebar.py": "Barra lateral de navegación",
    }
    
    for filepath, desc in components.items():
        if not check_file(filepath, desc):
            all_ok = False
    
    print()
    
    # 3. Verificar vistas
    print("👁️  Vistas:")
    views = {
        "views/dashboard.py": "Dashboard principal",
        "views/tasks_view.py": "Gestión de tareas",
        "views/journal_view.py": "Diario personal",
        "views/finances_view.py": "Control financiero",
        "views/notebook_view.py": "Notas rápidas",
    }
    
    for filepath, desc in views.items():
        if not check_file(filepath, desc):
            all_ok = False
    
    print()
    
    # 4. Verificar dependencias
    print("📦 Dependencias de Python:")
    dependencies = {
        "flet": "Framework UI",
        "sqlalchemy": "ORM para base de datos",
    }
    
    for module, desc in dependencies.items():
        if not check_import(module, desc):
            all_ok = False
    
    print()
    
    # 5. Verificar base de datos
    print("💾 Base de Datos:")
    try:
        from database import init_db, get_session
        init_db()
        db = get_session()
        print("\033[0;32m✓\033[0m Base de datos inicializada correctamente")
        db.close()
    except Exception as e:
        print(f"\033[0;31m✗\033[0m Error al inicializar base de datos: {e}")
        all_ok = False
    
    print()
    print("=" * 60)
    
    if all_ok:
        print("\033[0;32m✓ TODAS LAS VERIFICACIONES PASARON\033[0m")
        print()
        print("La aplicación está lista para ejecutarse.")
        print("Ejecuta: python3 main.py")
    else:
        print("\033[0;31m✗ ALGUNAS VERIFICACIONES FALLARON\033[0m")
        print()
        print("Por favor, ejecuta el script de instalación:")
        print("  ./install.sh")
        print()
        print("O instala las dependencias manualmente:")
        print("  pip install -r requirements.txt")
    
    print("=" * 60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())

"""
Script de build para Planificador Universal.
Uso: python build.py
"""
import subprocess
import sys
import os
import shutil

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print()
print("=" * 40)
print(" Planificador Universal - Build .exe")
print("=" * 40)
print()

# Limpiar builds anteriores (usando PowerShell para manejar rutas largas en Windows)
for d in ["dist/PlanificadorUniversal", "build"]:
    if os.path.exists(d):
        subprocess.run(
            ["powershell", "-Command",
             f"Remove-Item -Recurse -Force '{os.path.abspath(d)}' -ErrorAction SilentlyContinue"],
        )
        print(f"[limpio] {d}")

print()
print("[1/2] Empaquetando con flet pack...")
print()

BUILD_DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")
BUILD_WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")

cmd = [
    "flet", "pack", "main.py",
    "--name", "PlanificadorUniversal",
    "--icon", "assets/icon.ico",
    "--add-data", "assets:assets",
    "--hidden-import", "sqlalchemy.dialects.sqlite",
    "--hidden-import", "openpyxl",
    "--hidden-import", "xlsxwriter",
    "--hidden-import", "matplotlib",
    "--hidden-import", "numpy",
    "--hidden-import", "google.genai",           # paquete google-genai (nuevo)
    "--hidden-import", "bcrypt",
    "--hidden-import", "icalendar",
    "--hidden-import", "plyer",
    "--hidden-import", "plyer.platforms.win.notification",
    "--hidden-import", "reportlab",
    "--hidden-import", "reportlab.graphics.barcode.code128",
    "--hidden-import", "reportlab.graphics.barcode.code39",
    "--hidden-import", "reportlab.graphics.barcode.eanbc",
    "--hidden-import", "reportlab.graphics.barcode.qr",
    "--hidden-import", "reportlab.graphics.barcode.usps",
    "--pyinstaller-build-args=--exclude-module=PyQt5",
    "--pyinstaller-build-args=--exclude-module=PyQt6",
    "--product-name", "Planificador Universal",
    "--company-name", "Desarrollo Software 2026",
    "--product-version", "1.1.0",
    "--file-version", "1.1.0.0",
    "--distpath", BUILD_DIST,
    "-D",
    "-y",
]

result = subprocess.run(cmd)

if result.returncode != 0:
    print()
    print("[ERROR] flet pack fallo.")
    sys.exit(1)

print()
print("[2/3] Limpiando archivos de dev del dist...")
import glob

INTERNAL = os.path.join(BUILD_DIST, "PlanificadorUniversal", "_internal")

# Carpetas dev que no necesita la app en produccion y pueden disparar el antivirus
DEV_DIRS = ["IPython", "jedi", "parso", "pytest", "_pytest", "py", "numba", "llvmlite"]
for d in DEV_DIRS:
    p = os.path.join(INTERNAL, d)
    if os.path.exists(p):
        subprocess.run(["powershell", "-Command",
            f"Remove-Item -Recurse -Force '{p}' -ErrorAction SilentlyContinue"])
        print(f"     [eliminado] _internal/{d}")

# Archivos de datos del dev
for pattern in [
    os.path.join(BUILD_DIST, "PlanificadorUniversal", "backups"),
    os.path.join(BUILD_DIST, "PlanificadorUniversal", "*.db"),
]:
    for p in glob.glob(pattern):
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
        print(f"     [eliminado] {p}")

print()
print("[3/3] Copiando resultado a dist/ local...")
import glob
for pattern in ["dist/PlanificadorUniversal/backups",
                "dist/PlanificadorUniversal/*.db",
                "dist/PlanificadorUniversal/planificador_fer.db"]:
    for p in glob.glob(pattern):
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
        print(f"     [eliminado] {p}")

exe = os.path.join(BUILD_DIST, "PlanificadorUniversal", "PlanificadorUniversal.exe")
if os.path.exists(exe):
    size_mb = os.path.getsize(exe) / (1024 * 1024)
    print()
    print("[OK] Build exitoso!")
    print(f"     Archivo: {exe}")
    print(f"     Tamano:  {size_mb:.1f} MB")
    print(f"     Carpeta: {os.path.dirname(exe)}")
else:
    print("[ERROR] No se encontro el .exe")
    sys.exit(1)

print()

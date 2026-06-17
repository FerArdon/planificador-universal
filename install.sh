#!/bin/bash

echo "=================================================="
echo "   INSTALADOR - PLANIFICADOR UNIVERSAL v2.0"
echo "   Por Fernando - Versión Corregida"
echo "=================================================="
echo ""

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar Python
echo -e "${YELLOW}[1/4] Verificando instalación de Python...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python encontrado: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}✗ Python 3 no está instalado. Por favor instálalo primero.${NC}"
    exit 1
fi

# Instalar dependencias
echo ""
echo -e "${YELLOW}[2/4] Instalando dependencias...${NC}"
pip3 install -q -r requirements.txt
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencias instaladas correctamente${NC}"
else
    echo -e "${RED}✗ Error al instalar dependencias${NC}"
    exit 1
fi

# Verificar estructura de archivos
echo ""
echo -e "${YELLOW}[3/4] Verificando estructura de archivos...${NC}"
REQUIRED_FILES=("main.py" "theme.py" "database.py" "ai_core.py" "components/sidebar.py" "views/dashboard.py")
MISSING_FILES=0

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $file"
    else
        echo -e "${RED}✗${NC} $file ${RED}(FALTANTE)${NC}"
        MISSING_FILES=$((MISSING_FILES + 1))
    fi
done

if [ $MISSING_FILES -gt 0 ]; then
    echo -e "${RED}✗ Faltan $MISSING_FILES archivos necesarios${NC}"
    exit 1
fi

# Inicializar base de datos
echo ""
echo -e "${YELLOW}[4/4] Inicializando base de datos...${NC}"
python3 -c "from database import init_db; init_db(); print('Base de datos creada')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Base de datos inicializada${NC}"
else
    echo -e "${YELLOW}⚠ Base de datos ya existe o hubo un problema menor${NC}"
fi

echo ""
echo -e "${GREEN}=================================================="
echo "   ✓ INSTALACIÓN COMPLETADA"
echo "==================================================${NC}"
echo ""
echo -e "${YELLOW}Para ejecutar la aplicación, usa:${NC}"
echo -e "  ${GREEN}python3 main.py${NC}"
echo -e "  o"
echo -e "  ${GREEN}flet run main.py${NC}"
echo ""
echo -e "${YELLOW}Nota: Si ves una pantalla en blanco:${NC}"
echo "  1. Verifica que todas las vistas estén en /views/"
echo "  2. Revisa la consola para mensajes de error"
echo "  3. Asegúrate de que la base de datos esté creada"
echo ""

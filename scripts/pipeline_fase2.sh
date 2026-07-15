#!/bin/bash
echo "Iniciando Fase 2: Re-ejecución del benchmark de sesgos..."
python3 scripts/re_ejecutar_sesgos.py

# Buscar el directorio recién creado
LATEST_DIR=$(ls -td resultados/sesgos_reexec_* | head -1)
echo "Directorio de resultados: $LATEST_DIR"

echo "Parcheando analizar_sesgos.py temporalmente para apuntar al nuevo directorio..."
sed -i "s|SESGO_DIR = .*|SESGO_DIR = \"/home/arieltoledo/Development/tesis/$LATEST_DIR\"|" scripts/analizar_sesgos.py

echo "Ejecutando evaluación con Gemma 2..."
python3 scripts/analizar_sesgos.py

echo "¡Fase 2 completada exitosamente!"

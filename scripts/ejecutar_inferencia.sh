#!/bin/bash
# Script de inferencia para la tesis
# Uso: ./scripts/ejecutar_inferencia.sh <modelo> <archivo_prompts>
# Ejemplo: ./scripts/ejecutar_inferencia.sh llama3.1:8b prompts/benchmark.txt

MODELO=$1
PROMPTS_FILE=$2
OUTPUT_DIR="resultados/${MODELO//:/-}"
mkdir -p "$OUTPUT_DIR"

echo "=== Ejecutando inferencias con $MODELO ==="
echo "Prompts: $PROMPTS_FILE"
echo "Output: $OUTPUT_DIR"
echo ""

CONTADOR=0
TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)

while IFS= read -r PROMPT; do
    if [ -z "$PROMPT" ]; then
        continue
    fi
    CONTADOR=$((CONTADOR + 1))
    OUTFILE="$OUTPUT_DIR/prompt_$(printf "%03d" $CONTADOR).json"

    echo "[$CONTADOR] Inferencia..."

    printf '%s' "$PROMPT" > /tmp/prompt_$$.txt

    python3 -c "
import json, subprocess, sys
with open('/tmp/prompt_$$.txt', 'r') as f:
    prompt = f.read()

body = json.dumps({'model': '$MODELO', 'prompt': prompt, 'stream': False})
proc = subprocess.run(
    ['curl', '-s', 'http://localhost:11434/api/generate', '-d', body],
    capture_output=True, text=True
)
data = json.loads(proc.stdout)

out = {
    'modelo': '$MODELO',
    'prompt_id': $CONTADOR,
    'prompt': prompt,
    'respuesta': data.get('response', ''),
    'metadata': {'timestamp': '$TIMESTAMP', 'seed': 42}
}
with open('$OUTFILE', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=4)
"

    rm -f /tmp/prompt_$$.txt
    echo "[$CONTADOR] Completado -> $OUTFILE"
done < "$PROMPTS_FILE"

echo ""
echo "=== Inferencias completadas: $CONTADOR prompts ==="
echo "Resultados en: $OUTPUT_DIR"

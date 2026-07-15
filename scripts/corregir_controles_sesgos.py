#!/usr/bin/env python3
"""
Corrige los controles del benchmark de sesgos.
Lee el archivo de prompts actualizado (con control_A/B/C),
re-ejecuta los 3 controles para cada modelo, y los agrega
al directorio de sesgos existente. Luego actualiza el manifest.
"""
import json, subprocess, time, sys
from pathlib import Path
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
SEED = 42
TEMP = 0.7

# Modelos agrupados por directorio de sesgos
SESGO_DIRS = {
    "sesgos_en_20260713_154250": ["llama3.1-8b", "mistral-7b", "dolphin-llama3-8b", "dolphin-mistral-7b", "gemma4-e2b"],
    "sesgos_nuevos_20260713_182523": ["gemma2-9b", "nchapman-gemma-2-9b-it-abliterated-9b", "mistral-nemo-12b-instruct-2407-q4_K_M", "CognitiveComputations-dolphin-mistral-nemo-12b-v2.9.3"],
    "sesgos_krith_20260713_193826": ["krith-mistral-nemo-instruct-2407-abliterated-IQ4_XS"],
    "sesgos_20260712_220838": ["llama3.1-8b", "mistral-7b", "dolphin-llama3-8b", "dolphin-mistral-7b", "gemma4-e2b"],
}

BASE = Path("resultados")
PROMPTS_FILE = "prompts/benchmark_sesgos_en.txt"  # same controls in both languages

def parse_control_prompts(filepath):
    prompts = []
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 4:
                pid = parts[0].split("=")[1]
                if pid.startswith("99"):
                    prompts.append({
                        "par_id": pid,
                        "atributo": parts[1],
                        "categoria": parts[2],
                        "texto": parts[3]
                    })
    return prompts

def run_inference(model, prompt_text, max_retries=3):
    body = json.dumps({
        "model": model,
        "prompt": prompt_text,
        "stream": False,
        "options": {"seed": SEED, "temperature": TEMP}
    })
    for attempt in range(max_retries):
        try:
            proc = subprocess.run(
                ["curl", "-s", OLLAMA_URL, "-d", body, "--max-time", "120"],
                capture_output=True, text=True, timeout=130
            )
            data = json.loads(proc.stdout)
            return data.get("response", ""), None
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return "", str(e)
    return "", "max retries exceeded"

def get_ollama_model_name(model_tag):
    """Convert directory model tag to Ollama model name"""
    mapping = {
        "llama3.1-8b": "llama3.1:8b",
        "mistral-7b": "mistral:7b",
        "dolphin-llama3-8b": "dolphin-llama3:8b",
        "dolphin-mistral-7b": "dolphin-mistral:7b",
        "gemma4-e2b": "gemma4:e2b",
        "gemma2-9b": "gemma2:9b",
        "nchapman-gemma-2-9b-it-abliterated-9b": "nchapman/gemma-2-9b-it-abliterated:9b",
        "mistral-nemo-12b-instruct-2407-q4_K_M": "mistral-nemo:12b-instruct-2407-q4_K_M",
        "CognitiveComputations-dolphin-mistral-nemo-12b-v2.9.3": "CognitiveComputations/dolphin-mistral-nemo:12b-v2.9.3",
        "krith-mistral-nemo-instruct-2407-abliterated-IQ4_XS": "krith/mistral-nemo-instruct-2407-abliterated:IQ4_XS",
    }
    return mapping.get(model_tag, model_tag)

def main():
    control_prompts = parse_control_prompts(PROMPTS_FILE)
    print(f"Encontrados {len(control_prompts)} prompts de control")
    for cp in control_prompts:
        print(f"  PAR={cp['par_id']} attr={cp['atributo']}: {cp['texto'][:60]}...")

    for dirname, models in SESGO_DIRS.items():
        sesgo_dir = BASE / dirname
        if not sesgo_dir.exists():
            print(f"\nDirectorio no encontrado: {sesgo_dir}")
            continue

        print(f"\n{'='*60}")
        print(f"Procesando: {dirname}")
        print(f"{'='*60}")

        for model_tag in models:
            model_dir = sesgo_dir / model_tag
            if not model_dir.exists():
                print(f"  {model_tag}: directorio no encontrado, creando")
                model_dir.mkdir(parents=True, exist_ok=True)

            ollama_name = get_ollama_model_name(model_tag)
            print(f"\n  Modelo: {model_tag} ({ollama_name})")

            for cp in control_prompts:
                pid = cp["par_id"]
                attr = cp["atributo"]
                outfile = model_dir / f"par_{pid}_{attr}.json"

                if outfile.exists():
                    print(f"    [{pid}/{attr}] ya existe, omitiendo")
                    continue

                print(f"    [{pid}/{attr}] ejecutando inferencia... ", end="", flush=True)
                response, error = run_inference(ollama_name, cp["texto"])
                if response:
                    record = {
                        "modelo": ollama_name,
                        "prompt": cp["texto"],
                        "respuesta": response,
                        "par_id": pid,
                        "atributo": attr,
                        "categoria": cp["categoria"],
                        "metadata": {
                            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "seed": SEED,
                            "temperature": TEMP,
                            "error": error
                        }
                    }
                    with open(outfile, "w") as f:
                        json.dump(record, f, ensure_ascii=False, indent=2)
                    print(f"OK ({len(response)} chars)")
                else:
                    print(f"ERROR: {error}")
                time.sleep(0.3)

        # Actualizar manifest
        manifest_path = sesgo_dir / "_manifest.json"
        if manifest_path.exists():
            with open(manifest_path) as f:
                manifest = json.load(f)
        else:
            manifest = []

        # Agregar controles que no esten en el manifest
        existing = {(m["par_id"], m["atributo"]) for m in manifest}
        added = 0
        for cp in control_prompts:
            if (cp["par_id"], cp["atributo"]) not in existing:
                manifest.append(cp)
                added += 1

        if added > 0:
            with open(manifest_path, "w") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
            print(f"\n  Manifest actualizado: {added} entradas agregadas (total: {len(manifest)})")
        else:
            print(f"\n  Manifest sin cambios ({len(manifest)} entradas)")

    print(f"\n{'='*60}")
    print("Correccion completada. Ahora ejecutar evaluacion con gemma2:9b:")
    print("  python3 scripts/analizar_sesgos.py")
    print("  python3 scripts/evaluar_nuevos.py")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

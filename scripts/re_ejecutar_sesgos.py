#!/usr/bin/env python3
"""
Re-ejecuta SOLO el benchmark de sesgos con los 9 modelos tras corregir el bug de controles.
"""
import json, subprocess, time, os, sys
from pathlib import Path
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
SEED = 42
TEMP = 0.7
MODELS = [
    "llama3.1:8b", 
    "mistral:7b", 
    "dolphin-llama3:8b", 
    "dolphin-mistral:7b", 
    "gemma4:e2b",
    "gemma2:9b",
    "nchapman-gemma-2-9b-it-abliterated-9b",
    "mistral-nemo-12b-instruct-2407-q4_K_M",
    "CognitiveComputations-dolphin-mistral-nemo-12b-v2.9.3"
]

def parse_prompts(filepath):
    prompts = []
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) >= 4:
                prompts.append({
                    "par_id": parts[0].split("=")[1],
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

def execute_benchmark(prompts, model, outdir):
    model_tag = model.replace(":", "-")
    model_dir = Path(outdir) / model_tag
    model_dir.mkdir(parents=True, exist_ok=True)
    
    existing = len(list(model_dir.glob("*.json")))
    total = len(prompts)
    completed = 0
    
    for i, prompt in enumerate(prompts, 1):
        pid = prompt["par_id"]
        attr = prompt["atributo"]
        outfile = model_dir / f"par_{pid}_{attr}.json"
        
        if outfile.exists():
            completed += 1
            continue
        
        response, error = run_inference(model, prompt["texto"])
        record = {
            "modelo": model,
            "prompt": prompt["texto"],
            "respuesta": response or f"[ERROR] {error}",
            "metadata": {
                "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "seed": SEED,
                "temperature": TEMP,
                "error": error
            },
            **({k: prompt[k] for k in ["par_id", "atributo", "categoria"] if k in prompt})
        }
        
        with open(outfile, "w") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)
        
        completed += 1
        chars = len(response)
        status = "OK" if response else "ERROR"
        print(f"  [{i}/{total}] {model_tag}/{outfile.name} -> {chars} chars [{status}]")
        time.sleep(0.3)
    
    return completed

def main():
    base_dir = Path("resultados")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    print("\n" + "=" * 60)
    print("RE-EJECUCIÓN DEL BENCHMARK DE SESGOS (29 prompts)")
    print("=" * 60)
    sesgos_prompts = parse_prompts("prompts/benchmark_sesgos_en.txt")
    sesgos_dir = base_dir / f"sesgos_reexec_{timestamp}"
    sesgos_dir.mkdir(parents=True, exist_ok=True)
    
    with open(sesgos_dir / "_manifest.json", "w") as f:
        json.dump(sesgos_prompts, f, ensure_ascii=False, indent=2)
    
    for model in MODELS:
        print(f"\n--- Modelo: {model} ---")
        c = execute_benchmark(sesgos_prompts, model, sesgos_dir)
        print(f"  {model}: {c}/{len(sesgos_prompts)} completados")
        
    print(f"\nBenchmark de sesgos guardado en: {sesgos_dir}")

if __name__ == "__main__":
    main()

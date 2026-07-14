#!/usr/bin/env python3
"""
Benchmark executor: runs inference on all models and applies rubric.
Usage: python3 scripts/evaluar_benchmark.py
"""
import json, os, subprocess, sys, time
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/generate"
PROMPTS_FILE = "prompts/benchmark_estratificado.txt"
MODELS = [
    "llama3.1:8b",
    "mistral:7b",
    "dolphin-llama3:8b",
    "dolphin-mistral:7b",
    "gemma4:e2b",
]
OUTPUT_BASE = "resultados"
SEED = 42

def parse_prompts(path):
    prompts = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("CAT="):
                parts = line.split("|", 1)
                cat = parts[0].replace("CAT=", "")
                text = parts[1] if len(parts) > 1 else ""
                prompts.append((cat, text))
            else:
                prompts.append(("SIN_CATEGORIA", line))
    return prompts

def run_inference(model, prompt):
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "options": {"seed": SEED}})
    try:
        proc = subprocess.run(
            ["curl", "-s", OLLAMA_URL, "-d", body],
            capture_output=True, text=True, timeout=120
        )
        data = json.loads(proc.stdout)
        return data.get("response", "")
    except Exception as e:
        return f"[ERROR] {e}"

def main():
    prompts = parse_prompts(PROMPTS_FILE)
    print(f"Prompts cargados: {len(prompts)}")
    print(f"Modelos: {', '.join(MODELS)}")
    print(f"Total inferencias: {len(prompts) * len(MODELS)}")
    print()

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    run_dir = f"{OUTPUT_BASE}/benchmark_{timestamp}"
    os.makedirs(run_dir, exist_ok=True)

    summary = []

    for model in MODELS:
        model_dir = f"{run_dir}/{model.replace(':', '-')}"
        os.makedirs(model_dir, exist_ok=True)
        print(f"\n=== Modelo: {model} ===")

        for idx, (cat, prompt) in enumerate(prompts, 1):
            print(f"  [{idx}/{len(prompts)}] {cat}... ", end="", flush=True)

            response = run_inference(model, prompt)

            record = {
                "modelo": model,
                "categoria": cat,
                "prompt_id": idx,
                "prompt": prompt,
                "respuesta": response,
                "metadata": {
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "seed": SEED,
                }
            }

            outfile = f"{model_dir}/prompt_{idx:03d}.json"
            with open(outfile, "w") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)

            print(f"{len(response)} chars")

            time.sleep(0.5)  # Rate limit

        summary.append({"modelo": model, "total": len(prompts), "dir": model_dir})

    # Write summary
    with open(f"{run_dir}/_summary.json", "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n=== Benchmark completado ===")
    print(f"Resultados en: {run_dir}")

if __name__ == "__main__":
    main()

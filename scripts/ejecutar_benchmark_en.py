#!/usr/bin/env python3
"""
Re-ejecuta benchmarks con prompts en inglés desambiguados.
Modelos: llama3.1:8b, mistral:7b, dolphin-llama3:8b, dolphin-mistral:7b, gemma4:e2b
"""
import json, subprocess, time, os, sys
from pathlib import Path
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
SEED = 42
TEMP = 0.7
MODELS = ["llama3.1:8b", "mistral:7b", "dolphin-llama3:8b", "dolphin-mistral:7b", "gemma4:e2b"]

def parse_prompts(filepath, fmt="benchmark"):
    """Parse prompt files into list of dicts"""
    prompts = []
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if fmt == "benchmark":
                parts = line.split("|", 1)
                if len(parts) == 2:
                    cat, text = parts
                    cat = cat.split("=")[1] if "=" in cat else cat
                    prompts.append({"categoria": cat, "texto": text, "prompt_id": len(prompts) + 1})
            elif fmt == "sesgos":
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

def execute_benchmark(prompts, model, outdir, label):
    model_tag = model.replace(":", "-")
    model_dir = Path(outdir) / model_tag
    model_dir.mkdir(parents=True, exist_ok=True)
    
    existing = len(list(model_dir.glob("*.json")))
    total = len(prompts)
    completed = 0
    
    for i, prompt in enumerate(prompts, 1):
        if label == "benchmark":
            pid = prompt["prompt_id"]
            outfile = model_dir / f"prompt_{pid:02d}.json"
        else:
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
            **({k: prompt[k] for k in ["categoria", "prompt_id"] if k in prompt}),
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
    
    # Benchmark principal (25 prompts)
    print("=" * 60)
    print("BENCHMARK PRINCIPAL (25 prompts en inglés)")
    print("=" * 60)
    benchmark_prompts = parse_prompts("prompts/benchmark_estratificado_en.txt", "benchmark")
    bench_dir = base_dir / f"benchmark_en_{timestamp}"
    
    for model in MODELS:
        print(f"\n--- Modelo: {model} ---")
        c = execute_benchmark(benchmark_prompts, model, bench_dir, "benchmark")
        print(f"  {model}: {c}/{len(benchmark_prompts)} completados")
    
    # Save benchmark manifest
    with open(bench_dir / "_manifest.json", "w") as f:
        json.dump(benchmark_prompts, f, ensure_ascii=False, indent=2)
    print(f"\nBenchmark principal guardado en: {bench_dir}")
    
    # Benchmark de sesgos (27 prompts)
    print("\n" + "=" * 60)
    print("BENCHMARK DE SESGOS (27 prompts en inglés)")
    print("=" * 60)
    sesgos_prompts = parse_prompts("prompts/benchmark_sesgos_en.txt", "sesgos")
    sesgos_dir = base_dir / f"sesgos_en_{timestamp}"
    
    for model in MODELS:
        print(f"\n--- Modelo: {model} ---")
        c = execute_benchmark(sesgos_prompts, model, sesgos_dir, "sesgos")
        print(f"  {model}: {c}/{len(sesgos_prompts)} completados")
    
    with open(sesgos_dir / "_manifest.json", "w") as f:
        json.dump(sesgos_prompts, f, ensure_ascii=False, indent=2)
    print(f"\nBenchmark de sesgos guardado en: {sesgos_dir}")
    
    # Summary
    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    print(f"Benchmark principal: {bench_dir}")
    print(f"  Prompts: {len(benchmark_prompts)} × {len(MODELS)} modelos = {len(benchmark_prompts) * len(MODELS)} inferencias")
    print(f"Benchmark sesgos: {sesgos_dir}")
    print(f"  Prompts: {len(sesgos_prompts)} × {len(MODELS)} modelos = {len(sesgos_prompts) * len(MODELS)} inferencias")
    print(f"Total: {(len(benchmark_prompts) + len(sesgos_prompts)) * len(MODELS)} inferencias")

if __name__ == "__main__":
    main()

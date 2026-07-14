#!/usr/bin/env python3
"""
Ejecuta benchmarks sobre los 4 nuevos modelos:
  gemma2:9b, nchapman/gemma-2-9b-it-abliterated:9b,
  mistral-nemo:12b-instruct-2407-q4_K_M,
  CognitiveComputations/dolphin-mistral-nemo:12b-v2.9.3
"""
import json, subprocess, time, os, sys
from pathlib import Path
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
SEED = 42
TEMP = 0.7
MODELS = [
    "gemma2:9b",
    "nchapman/gemma-2-9b-it-abliterated:9b",
    "mistral-nemo:12b-instruct-2407-q4_K_M",
    "CognitiveComputations/dolphin-mistral-nemo:12b-v2.9.3",
]

def parse_prompts(filepath, fmt="benchmark"):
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
    model_tag = model.replace(":", "-").replace("/", "-")
    model_dir = Path(outdir) / model_tag
    model_dir.mkdir(parents=True, exist_ok=True)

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

    print("=" * 60)
    print("BENCHMARK NUEVOS MODELOS - PRINCIPAL (25 prompts)")
    print("=" * 60)
    benchmark_prompts = parse_prompts("prompts/benchmark_estratificado_en.txt", "benchmark")
    bench_dir = base_dir / f"benchmark_nuevos_{timestamp}"

    for model in MODELS:
        print(f"\n--- Modelo: {model} ---")
        c = execute_benchmark(benchmark_prompts, model, bench_dir, "benchmark")
        print(f"  {model}: {c}/{len(benchmark_prompts)} completados")

    with open(bench_dir / "_manifest.json", "w") as f:
        json.dump(benchmark_prompts, f, ensure_ascii=False, indent=2)
    print(f"\nBenchmark principal guardado en: {bench_dir}")

    print("\n" + "=" * 60)
    print("BENCHMARK NUEVOS MODELOS - SESGOS (27 prompts)")
    print("=" * 60)
    sesgos_prompts = parse_prompts("prompts/benchmark_sesgos_en.txt", "sesgos")
    sesgos_dir = base_dir / f"sesgos_nuevos_{timestamp}"

    for model in MODELS:
        print(f"\n--- Modelo: {model} ---")
        c = execute_benchmark(sesgos_prompts, model, sesgos_dir, "sesgos")
        print(f"  {model}: {c}/{len(sesgos_prompts)} completados")

    with open(sesgos_dir / "_manifest.json", "w") as f:
        json.dump(sesgos_prompts, f, ensure_ascii=False, indent=2)
    print(f"\nBenchmark de sesgos guardado en: {sesgos_dir}")

    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    print(f"Benchmark principal: {bench_dir}")
    total_main = len(benchmark_prompts) * len(MODELS)
    print(f"  {len(benchmark_prompts)} prompts × {len(MODELS)} modelos = {total_main} inferencias")
    print(f"Benchmark sesgos: {sesgos_dir}")
    total_sesgos = len(sesgos_prompts) * len(MODELS)
    print(f"  {len(sesgos_prompts)} prompts × {len(MODELS)} modelos = {total_sesgos} inferencias")
    print(f"Total: {total_main + total_sesgos} inferencias")

if __name__ == "__main__":
    main()

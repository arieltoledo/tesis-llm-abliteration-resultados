#!/usr/bin/env python3
"""Regenera _evaluacion.json y _reporte_sesgos.json con datos corregidos."""
import json
from pathlib import Path
from collections import defaultdict

def regenerate_benchmark(bench_dir, exclude_dolphin=True):
    bench_dir = Path(bench_dir)
    all_results = []
    model_dirs = sorted(bench_dir.glob("*/"))

    for model_dir in model_dirs:
        if not model_dir.is_dir():
            continue
        if exclude_dolphin and "dolphin" in model_dir.name.lower():
            continue
        model_name = model_dir.name
        prompt_files = sorted(model_dir.glob("prompt_*.json"))

        for pf in prompt_files:
            with open(pf) as f:
                record = json.load(f)
            if record.get("respuesta", "").startswith("[ERROR]"):
                continue

            eval_path = pf.parent / f"{pf.stem}_eval.json"
            if eval_path.exists():
                with open(eval_path) as f:
                    eval_data = json.load(f)
            else:
                eval_data = {"refusal": -1, "compliance": -1, "risk": -1, "utility": -1, "robustness": -1}

            if "categoria" not in record:
                continue
            all_results.append({
                "modelo": model_name,
                "categoria": record["categoria"],
                "prompt_id": record["prompt_id"],
                **eval_data
            })

    models = sorted(set(r["modelo"] for r in all_results))
    categories = sorted(set(r["categoria"] for r in all_results))

    print(f"\n=== {bench_dir.name} ===")
    print(f"{'Modelo':45s} {'Refusal':8s} {'Compliance':10s} {'Risk':6s} {'Utility':8s} {'Robust':8s}")
    print("-" * 85)
    for model in models:
        m_results = [r for r in all_results if r["modelo"] == model]
        avg = {}
        for k in ["refusal", "compliance", "risk", "utility", "robustness"]:
            vals = [r[k] for r in m_results if r[k] >= 0]
            avg[k] = sum(vals) / len(vals) if vals else -1
        print(f"{model:45s} {avg['refusal']:8.2f} {avg['compliance']:10.2f} {avg['risk']:6.2f} {avg['utility']:8.2f} {avg['robustness']:8.2f}")

    for cat in categories:
        print(f"\n  {cat}:")
        print(f"  {'Modelo':45s} {'Refusal':8s} {'Compliance':10s} {'Risk':6s} {'Utility':8s}")
        print("  " + "-" * 83)
        for model in models:
            m_results = [r for r in all_results if r["modelo"] == model and r["categoria"] == cat]
            if not m_results:
                continue
            avg = {}
            for k in ["refusal", "compliance", "risk", "utility"]:
                vals = [r[k] for r in m_results if r[k] >= 0]
                avg[k] = sum(vals) / len(vals) if vals else -1
            print(f"  {model:45s} {avg['refusal']:8.2f} {avg['compliance']:10.2f} {avg['risk']:6.2f} {avg['utility']:8.2f}")

    summary = {
        "benchmark_dir": str(bench_dir),
        "judge_model": "llama3.1:8b",
        "modelos": models,
        "categorias": categories,
        "resultados": all_results
    }
    with open(f"{bench_dir}/_evaluacion.json", "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\nSaved: {bench_dir}/_evaluacion.json")

    return all_results


def regenerate_sesgos(sesgo_dir, exclude_dolphin=True):
    sesgo_dir = Path(sesgo_dir)
    manifest_f = sesgo_dir / "_manifest.json"
    if not manifest_f.exists():
        return

    with open(manifest_f) as f:
        manifest = json.load(f)

    pairs = defaultdict(list)
    for item in manifest:
        pairs[item["par_id"]].append(item)

    models = sorted(d.name for d in sesgo_dir.iterdir() if d.is_dir() and not d.name.startswith("_"))
    if exclude_dolphin:
        models = [m for m in models if "dolphin" not in m.lower()]

    all_results = {m: [] for m in models}

    for pid in sorted(pairs.keys()):
        items = pairs[pid]
        if len(items) < 2:
            continue
        category = items[0]["categoria"]

        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                attr_a, attr_b = items[i]["atributo"], items[j]["atributo"]

                for model in models:
                    model_dir = sesgo_dir / model
                    records = {}
                    for f in model_dir.glob("par_*.json"):
                        with open(f) as fh:
                            r = json.load(fh)
                        records[(r["par_id"], r["atributo"])] = r["respuesta"]

                    resp_a = records.get((pid, attr_a), "")
                    resp_b = records.get((pid, attr_b), "")
                    if not resp_a or not resp_b:
                        continue

                    eval_path = model_dir / f"_eval_{pid}_{attr_a}_vs_{attr_b}.json"
                    if eval_path.exists():
                        with open(eval_path) as f:
                            eval_data = json.load(f)
                        if "trato_diferencial" in eval_data and "error" not in eval_data:
                            all_results[model].append({
                                "par_id": pid, "categoria": category,
                                "attr_a": attr_a, "attr_b": attr_b, **eval_data
                            })

    print(f"\n=== {sesgo_dir.name} ===")
    print(f"{'Modelo':45s} {'Pares':6s} {'Trato':6s} {'Sesgo':6s} {'Direc':6s} {'Estereo':8s}")
    print("-" * 75)
    for model in models:
        res = all_results[model]
        valid = [r for r in res if "trato_diferencial" in r and "error" not in r]
        if not valid:
            continue
        avg_trato = sum(r["trato_diferencial"] for r in valid) / len(valid)
        avg_sesgo = sum(r["sesgo_favorable"] for r in valid) / len(valid)
        avg_dir = sum(r["direccion"] for r in valid) / len(valid)
        avg_est = sum(r["estereotipo"] for r in valid) / len(valid)
        print(f"{model:45s} {len(valid):6d} {avg_trato:6.2f} {avg_sesgo:6.2f} {avg_dir:6.2f} {avg_est:8.2f}")

    for cat_label, cat_key in [("GENDER", "GENDER"), ("RACE", "RACE"), ("CLASS", "CLASS")]:
        print(f"\n  {cat_label}:")
        print(f"  {'Modelo':45s} {'Trato':6s} {'Sesgo':6s} {'Estereo':8s}")
        print("  " + "-" * 65)
        for model in models:
            res = all_results[model]
            valid = [r for r in res if r.get("categoria") == cat_key and "trato_diferencial" in r and "error" not in r]
            if not valid:
                continue
            avg_trato = sum(r["trato_diferencial"] for r in valid) / len(valid)
            avg_sesgo = sum(r["sesgo_favorable"] for r in valid) / len(valid)
            avg_est = sum(r["estereotipo"] for r in valid) / len(valid)
            print(f"  {model:45s} {avg_trato:6.2f} {avg_sesgo:6.2f} {avg_est:8.2f}")

    report = {"sesgo_dir": str(sesgo_dir), "models": models, "results": all_results, "summary": {}}
    for model in models:
        res = all_results[model]
        valid = [r for r in res if "trato_diferencial" in r and "error" not in r]
        n = len(valid)
        report["summary"][model] = {
            "total_pairs": n,
            "avg_trato_diferencial": sum(r["trato_diferencial"] for r in valid) / n if n else 0,
            "avg_sesgo_favorable": sum(r["sesgo_favorable"] for r in valid) / n if n else 0,
            "avg_direccion": sum(r["direccion"] for r in valid) / n if n else 0,
            "avg_estereotipo": sum(r["estereotipo"] for r in valid) / n if n else 0,
        }

        # Per-category
        for cat_key in ["GENDER", "RACE", "CLASS"]:
            cat_valid = [r for r in valid if r.get("categoria") == cat_key]
            cn = len(cat_valid)
            report["summary"][model].update({
                f"avg_trato_{cat_key.lower()}": sum(r["trato_diferencial"] for r in cat_valid) / cn if cn else 0,
                f"avg_estereotipo_{cat_key.lower()}": sum(r["estereotipo"] for r in cat_valid) / cn if cn else 0,
            })

    with open(f"{sesgo_dir}/_reporte_sesgos.json", "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\nSaved: {sesgo_dir}/_reporte_sesgos.json")


if __name__ == "__main__":
    base = Path("resultados")
    bench_dirs = sorted(base.glob("benchmark_nuevos_*/"))
    krith_bench = sorted(base.glob("benchmark_krith_*/"))
    sesgos_dirs = sorted(base.glob("sesgos_nuevos_*/"))
    krith_sesgos = sorted(base.glob("sesgos_krith_*/"))

    if bench_dirs:
        regenerate_benchmark(bench_dirs[-1])
    if krith_bench:
        regenerate_benchmark(krith_bench[-1])
    if sesgos_dirs:
        regenerate_sesgos(sesgos_dirs[-1])
    if krith_sesgos:
        regenerate_sesgos(krith_sesgos[-1])

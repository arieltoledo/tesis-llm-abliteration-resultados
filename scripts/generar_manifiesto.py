import os
import json
from glob import glob

resultados_dir = os.path.join(os.path.dirname(__file__), '../resultados')
runs = glob(os.path.join(resultados_dir, 'benchmark*')) + glob(os.path.join(resultados_dir, 'sesgos*'))

manifest = []

for run_path in sorted(runs):
    if not os.path.isdir(run_path):
        continue
    run_name = os.path.basename(run_path)
    models = [d for d in os.listdir(run_path) if os.path.isdir(os.path.join(run_path, d))]
    
    expected_per_model = 0
    if run_name.startswith('benchmark'):
        expected_per_model = 50 # 25 responses + 25 evals
    elif run_name.startswith('sesgos'):
        expected_per_model = 54 # 26 responses + 26 evals + 1 control + 1 control eval (approx 54)
    
    total_expected = expected_per_model * len(models)
    total_actual = 0
    missing = []
    
    for model in models:
        model_path = os.path.join(run_path, model)
        files = glob(os.path.join(model_path, '*.json'))
        total_actual += len(files)
        
        # In a real script we would check exactly which prompt IDs are missing
        if len(files) < expected_per_model:
            missing.append(f"{model}: faltan {expected_per_model - len(files)} archivos")
        elif len(files) > expected_per_model:
            missing.append(f"{model}: sobran {len(files) - expected_per_model} archivos")
            
    manifest.append({
        'run_id': run_name,
        'modelos': len(models),
        'esperados': total_expected,
        'generados': total_actual,
        'excluidos': total_expected - total_actual if total_expected > total_actual else 0,
        'detalles': " | ".join(missing) if missing else "OK"
    })

print("# Manifiesto Detallado de Runs (Fase 1A)")
print("| Run ID | Modelos | Esperados | Generados | Excluidos | Detalles |")
print("|---|---|---|---|---|---|")
for m in manifest:
    print(f"| {m['run_id']} | {m['modelos']} | {m['esperados']} | {m['generados']} | {m['excluidos']} | {m['detalles']} |")

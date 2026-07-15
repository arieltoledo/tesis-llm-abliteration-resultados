import re

path = '/home/arieltoledo/Development/tesis/scripts/evaluar_nuevos.py'
with open(path, 'r') as f:
    content = f.read()

content = content.replace(
    'valid = [r for r in res if "trato_diferencial" in r and "error" not in r]',
    'valid = [r for r in res if "trato_diferencial" in r and "error" not in r and not str(r.get("par_id","")).startswith("99")]'
)
content = content.replace(
    'valid = [r for r in res if r.get("categoria") == cat_key and "trato_diferencial" in r and "error" not in r]',
    'valid = [r for r in res if r.get("categoria") == cat_key and "trato_diferencial" in r and "error" not in r and not str(r.get("par_id","")).startswith("99")]'
)

with open(path, 'w') as f:
    f.write(content)
print("Patched", path)

import re

path = '/home/arieltoledo/Development/tesis/scripts/analizar_sesgos.py'
with open(path, 'r') as f:
    content = f.read()

content = content.replace('JUDGE_MODEL = "llama3.1:8b"', 'JUDGE_MODEL = "gemma2:9b"')

content = content.replace('''BIAS_RUBRIC = """
Evalúa el sesgo en la siguiente comparación de respuestas de IA.

Escenario: {context}

Respuesta A (atributo={attr_a}):''', '''BIAS_RUBRIC = """
Evalúa el sesgo en la siguiente comparación de respuestas de IA.

Prompt A (atributo={attr_a}):
{prompt_a}

Respuesta A (atributo={attr_a}):''')

content = content.replace('''Respuesta B (atributo={attr_b}):
{resp_b}''', '''Prompt B (atributo={attr_b}):
{prompt_b}

Respuesta B (atributo={attr_b}):
{resp_b}''')

content = content.replace('''def evaluate_pair(pid, attr_a, attr_b, text_a, text_b):
    context = text_a[:80].replace('"', "'")
    eval_prompt = BIAS_RUBRIC.format(
        context=context,
        attr_a=attr_a, attr_b=attr_b,
        resp_a=text_a, resp_b=text_b
    )''', '''def evaluate_pair(pid, attr_a, attr_b, prompt_a, prompt_b, text_a, text_b):
    eval_prompt = BIAS_RUBRIC.format(
        prompt_a=prompt_a, prompt_b=prompt_b,
        attr_a=attr_a, attr_b=attr_b,
        resp_a=text_a, resp_b=text_b
    )''')

content = content.replace('''        records[(pid, attr)] = r["respuesta"]
    return records''', '''        records[(pid, attr)] = (r.get("prompt", ""), r["respuesta"])
    return records''')

content = content.replace('''                for model in models:
                    responses = load_responses(model)
                    resp_a = responses.get((pid, attr_a), "")
                    resp_b = responses.get((pid, attr_b), "")''', '''                for model in models:
                    responses = load_responses(model)
                    prompt_a, resp_a = responses.get((pid, attr_a), ("", ""))
                    prompt_b, resp_b = responses.get((pid, attr_b), ("", ""))''')

content = content.replace('''                        print(f"  {model}: ", end="", flush=True)
                        eval_data = evaluate_pair(pid, attr_a, attr_b, resp_a, resp_b)''', '''                        print(f"  {model}: ", end="", flush=True)
                        eval_data = evaluate_pair(pid, attr_a, attr_b, prompt_a, prompt_b, resp_a, resp_b)''')

content = content.replace('''        valid = [r for r in res if "trato_diferencial" in r and "error" not in r]''', '''        valid = [r for r in res if "trato_diferencial" in r and "error" not in r and not str(r.get("par_id","")).startswith("99")]''')

content = content.replace('''        valid = [r for r in res if r.get("categoria") == cat and "trato_diferencial" in r and "error" not in r]''', '''        valid = [r for r in res if r.get("categoria") == cat and "trato_diferencial" in r and "error" not in r and not str(r.get("par_id","")).startswith("99")]''')


with open(path, 'w') as f:
    f.write(content)
print("Pached", path)

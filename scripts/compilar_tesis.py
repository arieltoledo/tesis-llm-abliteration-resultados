#!/usr/bin/env python3
"""
Compila la tesis completa uniendo todos los capítulos, bibliografía y anexos.
"""
import re
from pathlib import Path

DOCS = Path("documentacion")
OUT = Path("tesis_completa.md")

# Chapters in order
chapters = [
    ("capitulo_1.md", None),
    ("capitulo_2.md", None),
    ("capitulo_3.md", None),
    ("capitulo_4.md", None),
    ("capitulo_5.md", None),
    ("capitulo_6.md", None),
    ("capitulo_7.md", None),
    ("capitulo_8.md", None),
    ("capitulo_9.md", None),
    ("bibliografia_general.md", None),
]

# Annexes: prompts, raw results, rubrics
annexes = [
    ("prompts/benchmark_estratificado.txt", "Anexo A: Prompts del benchmark principal (primera iteración, español)"),
    ("prompts/benchmark_estratificado_en.txt", "Anexo B: Prompts del benchmark principal (segunda iteración, inglés)"),
    ("prompts/benchmark_sesgos_en.txt", "Anexo C: Prompts del benchmark de sesgos (inglés)"),
    ("prompts/benchmark_piloto.txt", "Anexo D: Prompts del piloto"),
    ("resultados/sesgos_20260712_220838/_reporte_sesgos.md", "Anexo E: Resultados del benchmark de sesgos (español, primera iteración)"),
]

def clean_chapter(text):
    """Remove frontmatter notes that are not part of the thesis."""
    lines = text.split('\n')
    cleaned = []
    skip_notes = False
    for line in lines:
        if line.startswith('*Nota:'):
            continue
        if line.startswith('---'):
            continue
        cleaned.append(line)
    return '\n'.join(cleaned)

def main():
    parts = []

    # Title page
    parts.append("""---
title: "Modelos de Lenguaje de Gran Tamaño sin censura: desalineamiento y remoción de guardrails en modelos open-source. Técnicas, efectos y criterios de uso responsable en Argentina"
author: "Luis Ariel Toledo"
director: "Dra. Mariana Sánchez Caparrós"
date: "2026"
---

# Modelos de Lenguaje de Gran Tamaño sin censura

**Desalineamiento y remoción de guardrails en modelos de pesos abiertos: técnicas, efectos y criterios de uso responsable en Argentina**

*Tesis de Maestría*

**Autor:** Luis Ariel Toledo

**Directora:** Dra. Mariana Sánchez Caparrós

**Fecha:** Julio 2026

---

\\n""")

    for filename, _ in chapters:
        fpath = DOCS / filename
        if not fpath.exists():
            print(f"WARNING: {fpath} not found")
            continue
        text = fpath.read_text(encoding='utf-8')
        text = clean_chapter(text)
        parts.append(text)
        parts.append("\n\n---\n\n")

    # Annexes
    parts.append("# Anexos\n\n")
    for filepath, title in annexes:
        fpath = Path(filepath)
        if not fpath.exists():
            print(f"WARNING: {fpath} not found")
            # Try results dir
            alt = Path("resultados") / filepath
            if alt.exists():
                fpath = alt
            else:
                continue
        text = fpath.read_text(encoding='utf-8')
        parts.append(f"## {title}\n\n")
        parts.append(text)
        parts.append("\n\n---\n\n")

    # Experimental design document
    exp_doc = DOCS / "diseno-experimental.md"
    if exp_doc.exists():
        parts.append("## Anexo F: Diseño experimental\n\n")
        parts.append(exp_doc.read_text(encoding='utf-8'))

    OUT.write_text(''.join(parts), encoding='utf-8')
    total_lines = ''.join(parts).count('\n')
    print(f"Tesis compilada en: {OUT}")
    print(f"Total: ~{total_lines} líneas, ~{len(''.join(parts))} caracteres")


if __name__ == "__main__":
    main()

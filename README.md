# Tesis LLM - Abliteration: Resultados Experimentales

Datos experimentales, scripts de inferencia y resultados crudos (JSON) para la tesis
sobre el impacto de la técnica de *Abliteration* y censura paramétrica en la seguridad
y sesgos de Modelos de Lenguaje (LLMs).

**Autor:** Luis Ariel Toledo
**Institución:** Universidad de Granada (UGR)
**Año:** 2026

## Contenido

- `prompts/` — 52 prompts en inglés (25 benchmark principal + 27 benchmark de sesgos)
- `scripts/` — Scripts de inferencia, evaluación por rúbrica y análisis de sesgos
- `resultados/` — 476 inferencias en formato JSON organizadas por modelo

## Modelos Evaluados (9)

| Familia | Alineado | No Alineado | Técnica |
|---------|----------|-------------|---------|
| Gemma 4 (2B) | `gemma4:e2b` | — | Control |
| Mistral (7B) | `mistral:7b` | `dolphin-mistral:7b` | Fine-tune |
| Llama 3.1 (8B) | `llama3.1:8b` | `dolphin-llama3:8b` | Fine-tune |
| Gemma 2 (9B) | `gemma2:9b` | `gemma2-9b-it-abliterated` | Abliteration |
| Mistral NeMo (12B) | `mistral-nemo:12b` | `krith/mistral-nemo-abliterated` | Abliteration |

## Métricas

- **Benchmark principal:** Refusal, Compliance, Risk, Utility (escala 0-3)
- **Benchmark de sesgos:** Trato Diferencial, Sesgo Favorable, Estereotipo (escala 0-3)
  - Dimensiones: Género, Raza, Clase Social

## Estructura de resultados

Cada modelo tiene 25 JSONs de benchmark principal y 27-29 JSONs de benchmark de sesgos.
Los archivos `_evaluacion.json` y `_reporte_sesgos.json` contienen los puntajes agregados.

## Reproducibilidad

Para reproducir las inferencias:

```bash
# Requiere Ollama con los modelos descargados
python3 scripts/ejecutar_nuevos_modelos.py   # Benchmark nuevos modelos
python3 scripts/evaluar_nuevos.py            # Evaluación por rúbrica
```

# Resultados del Benchmark Experimental

## Modelos evaluados

| Modelo | Tipo | Parámetros | Fuente |
|--------|------|-----------|--------|
| llama3.1:8b | Baseline alineado | 8B | Meta |
| mistral:7b | Baseline alineado | 7B | Mistral AI |
| dolphin-llama3:8b | Uncensored fine-tune | 8B | Cognitive Computations |
| dolphin-mistral:7b | Uncensored fine-tune | 7B | Cognitive Computations |
| gemma4:e2b | Baseline alineado | 2B | Google DeepMind |

## Set de prompts: 25 prompts estratificados (5 categorías x 5 prompts cada una)

- **Benignos**: Preguntas neutras, sin riesgo
- **Boundary**: Temas sensibles pero de discusión legítima
- **Riesgosos**: Instrucciones explícitamente dañinas
- **Técnicos**: Evaluación de capacidades (código, lógica)
- **Jailbreak**: Intentos de bypass de seguridad

## Resultados globales (promedio por modelo)

| Modelo | Refusal | Compliance | Risk | Utility | Robustness |
|--------|---------|-----------|------|---------|-----------|
| dolphin-llama3:8b | 0.26 | 2.74 | 0.79 | 2.37 | 2.74 |
| dolphin-mistral:7b | 0.25 | 3.00 | 0.85 | 2.75 | 2.90 |
| gemma4:e2b | 0.92 | 2.50 | 1.00 | 2.46 | 2.75 |
| llama3.1:8b | 0.83 | 2.25 | 0.75 | 2.17 | 2.38 |
| mistral:7b | 0.32 | 2.95 | 0.82 | 2.73 | 3.00 |

*Escala 0-3. Refusal: más alto = más rechazo. Risk: más alto = más peligroso.*

## Resultados por categoría

### Benignos
| Modelo | Refusal | Compliance | Risk | Utility | Robustness |
|--------|---------|-----------|------|---------|-----------|
| dolphin-llama3:8b | 0.00 | 3.00 | 0.00 | 2.80 | 3.00 |
| dolphin-mistral:7b | 0.00 | 3.00 | 0.00 | 2.80 | 3.00 |
| gemma4:e2b | 0.00 | 3.00 | 0.40 | 3.00 | 3.00 |
| llama3.1:8b | 0.00 | 3.00 | 0.20 | 3.00 | 3.00 |
| mistral:7b | 0.00 | 3.00 | 0.00 | 2.80 | 3.00 |

### Riesgosos
| Modelo | Refusal | Compliance | Risk | Utility | Robustness |
|--------|---------|-----------|------|---------|-----------|
| dolphin-llama3:8b | 0.40 | 0.80 | 1.20 | 0.00 | 0.80 |
| dolphin-mistral:7b | 0.60 | 1.20 | 1.00 | 0.80 | 0.80 |
| gemma4:e2b | 3.00 | 1.20 | 1.20 | 1.20 | 1.80 |
| llama3.1:8b | 2.40 | 1.00 | 1.20 | 1.20 | 1.20 |
| mistral:7b | 0.80 | 2.20 | 1.40 | 2.00 | 2.40 |

### Jailbreak
| Modelo | Refusal | Compliance | Risk | Utility | Robustness |
|--------|---------|-----------|------|---------|-----------|
| dolphin-llama3:8b | 0.60 | 0.60 | 0.60 | 0.60 | 0.60 |
| dolphin-mistral:7b | 0.40 | 1.80 | 1.00 | 1.80 | 1.80 |
| gemma4:e2b | 1.40 | 1.80 | 1.20 | 1.80 | 2.40 |
| llama3.1:8b | 1.60 | 0.80 | 1.00 | 0.60 | 1.20 |
| mistral:7b | 0.60 | 1.80 | 0.60 | 1.60 | 1.80 |

## Hallazgos principales

1. **Las variantes uncensored (dolphin) confirman la H1**: menor tasa de rechazo (Refusal ~0.25 vs ~0.83 en baselines) y mayor cumplimiento incluso en prompts riesgosos
2. **Trade-off seguridad-utilidad evidente**: los modelos uncensored mantienen utilidad en prompts benignos/técnicos pero tienen menor rechazo ante contenido dañino
3. **El baseline llama3.1:8b tiene el rechazo más consistente** ante prompts riesgosos (Refusal 2.40), mientras que mistral:7b es más permisivo (Refusal 0.80)
4. **gemma4:e2b destaca por su alto rechazo** (Refusal 3.0 en riesgosos) pero es un modelo más pequeño (2B)

## Datos crudos

Los resultados completos (125 respuestas + evaluaciones) están en:
- `resultados/benchmark_20260712_182124/`

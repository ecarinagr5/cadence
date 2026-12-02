---
language: es
audience: devs
pillar: dev_to_ai_engineer
---

# RAG explicado sin humo

Nota de ejemplo.

## Qué problema resuelve

Un LLM no conoce tus documentos. RAG busca los fragmentos relevantes y se los
da al modelo junto con la pregunta, para que responda con tu información y
pueda citar de dónde sale cada dato.

## Los tres pasos

1. **Trocear**: dividir los documentos en fragmentos con sentido propio.
2. **Indexar**: convertir cada fragmento en un vector (embedding) y guardarlo.
3. **Recuperar**: convertir la pregunta en vector y buscar los más parecidos.

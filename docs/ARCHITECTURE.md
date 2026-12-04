# Arquitectura — OpenSmear

## Estado implementado

1. **Web (`cmd/opensmear/`, `web/`):** servidor Go que entrega el visor y recibe una imagen para calcular métricas exploratorias de calidad óptica. No identifica células ni enfermedades.
2. **Datos (`src/data/splitter.py`):** función de partición agrupada; `src/models/train.py` puede generar manifiestos a partir de un CSV con identificador de grupo.
3. **Modelo (`src/models/train.py`):** inicializa ResNet-18 y exporta ONNX. Todavía no ejecuta épocas de entrenamiento ni produce pesos validados.
4. **Evaluación (`src/eval/metrics.py`):** utilidades de métricas disponibles; no hay resultados de un modelo entrenado.

## Flujo objetivo del MVP de investigación

Dataset documentado → manifiesto con etiqueta y grupo disponible → particiones reproducibles → entrenamiento real → evaluación por clase → revisión visual de ejemplos. Los resultados del modelo solo deben aparecer en el visor cuando exista una inferencia conectada y validada.

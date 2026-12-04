# Arquitectura — OpenSmear

## Flujo del pipeline

1. **Ingesta y partición (`src/data/`)**: carga de imágenes de frotis sanguíneos, aumentos propios de microscopía óptica (rotación 90°/180°/270°, flips, variación leve de tinción) y partición agrupada por `slide_id` / `patient_id` para evitar *data leakage*.
2. **Modelado y entrenamiento (`src/models/`)**: entrenamiento reproducible en PyTorch gobernado por archivos YAML en `configs/`.
3. **Evaluación (`src/eval/`)**: métricas de clasificación/detección (Recall, F1, mAP, matriz de confusión) e interpretabilidad visual.
4. **Interfaz MVP (`app/`)**: visualización lado a lado (original vs. anotada), conteos celulares y nivel de confianza por detección.

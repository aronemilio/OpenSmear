# Decisiones de diseño — OpenSmear

- **Alcance científico:** prototipo de investigación y aprendizaje; no es una herramienta de diagnóstico médico.
- **Cero fuga de datos (*data leakage*):** todas las imágenes de una misma lámina o paciente pertenecen estrictamente a un único split (`train`, `val` o `test`).
- **Reproducibilidad:** hiperparámetros, rutas y semillas declarados explícitamente en `configs/*.yaml`.
- **Simplicidad modular:** código desacoplado entre datos, modelos, evaluación e interfaz.

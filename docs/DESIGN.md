# Decisiones de diseño — OpenSmear

- **Producto:** explorador web de frotis para investigación y hackathon. El prototipo actual carga imágenes, permite zoom, calcula brillo, contraste y una medida exploratoria de nitidez, y exporta una ficha JSON.
- **Tarea objetivo:** clasificación de tipos de células en imágenes recortadas; no detección de dengue. La inferencia celular aún no está implementada.
- **Alcance clínico:** ninguna salida confirma o descarta enfermedad. El virus del dengue no se observa directamente con microscopía óptica estándar.
- **Datos:** exigir `slide_id` o `patient_id` para una evaluación agrupada. Si el dataset no ofrece esos identificadores, declarar la evaluación como exploratoria y no atribuirle independencia por paciente.
- **Literatura:** Valency Bond se usa desde el asistente del investigador. La página ofrece una pregunta para copiar y enlaces de ejemplo; no consulta MCP por sí misma.
- **Reproducibilidad:** registrar fuente y licencia del dataset, particiones, semilla, configuración, métricas por clase y versión del modelo antes de reportar resultados.

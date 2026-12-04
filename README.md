# OpenSmear

Pipeline modular y reproducible de visión por computadora para análisis de imágenes de microscopía óptica en frotis sanguíneos usando datasets públicos. Desarrollado como prototipo de código abierto para el **Machine Learning for Microscopy Hackathon 3** (15–17 de diciembre de 2026).

> **Aviso de alcance científico:** Este proyecto es un prototipo de investigación y aprendizaje para microscopía óptica; **no constituye una herramienta de diagnóstico médico**. Sus salidas se limitan a calidad óptica, conteo exploratorio de regiones y clasificación morfológica celular sobre datasets públicos.

---

## Objetivos del proyecto

1. Construir una plantilla reproducible de entrenamiento y evaluación para microscopía óptica en PyTorch.
2. Prevenir la fuga de datos (*data leakage*) mediante partición agrupada por lámina o paciente (`train / val / test`).
3. Proveer un explorador visual de imágenes y calidad óptica; la clasificación celular es la siguiente tarea de investigación, aún sin inferencia conectada.

---

## Interfaz web independiente

La interfaz de exploración funciona como una aplicación Go independiente y no requiere instalar dependencias externas:

```bash
go run ./cmd/opensmear
```

Abre `http://localhost:8080`. Permite cargar una imagen, ampliarla/reducirla, revisar sus metadatos y verificar métricas básicas de calidad óptica en el servidor local. La inferencia con un modelo sigue pendiente. También puedes definir `PORT` para cambiar el puerto.

El panel de literatura prepara una pregunta para usar con [Valency Bond](https://www.valency.io/bond/) en Claude o ChatGPT y muestra dos artículos abiertos de ejemplo. OpenSmear todavía no consulta Bond directamente; la conexión MCP se configura en el asistente del investigador.

**Prototipo definido:** subir una imagen de frotis, inspeccionarla, revisar brillo/contraste/nitidez y exportar la ficha. El primer benchmark propuesto es clasificación de células individuales con [PBC](https://data.mendeley.com/datasets/snkd93bnjr/1). No hay modelo entrenado ni detección de dengue. Consulta [datos candidatos](data/README.md) y [estado de arquitectura](docs/ARCHITECTURE.md) antes de interpretar resultados.

## Estructura del repositorio

```text
.
├── cmd/opensmear/       # Servidor web Go
├── web/                 # Plantilla HTML, CSS y JavaScript del frontend
├── configs/             # Configuraciones reproducibles en YAML (semillas, hiperparámetros)
├── data/                # Scripts de descarga y partición (no subir imágenes al repo)
├── docs/                # Documentación técnica y de diseño (ARCHITECTURE.md, DESIGN.md)
├── src/
│   ├── data/            # Partición agrupada por identificador disponible
│   ├── models/          # Inicialización y exportación de modelo; entrenamiento pendiente
│   └── eval/            # Utilidades de métricas
├── tests/               # Pruebas unitarias básicas del pipeline
├── requirements.txt     # Dependencias de Python
├── LICENSE              # Licencia de código abierto del repositorio
└── README.md
```

---

## Inicio rápido

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

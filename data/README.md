# Datos (`data/`)

Esta carpeta almacena únicamente scripts de descarga y partición de datasets públicos.
**No subas imágenes ni pesos de modelos al repositorio** (ignorados en `.gitignore`).

Estructura esperada en local:
- `data/raw/`: imágenes y anotaciones originales sin modificar.
- `data/processed/`: manifiestos de partición (`train.csv`, `val.csv`, `test.csv`) agrupados por lámina o paciente.

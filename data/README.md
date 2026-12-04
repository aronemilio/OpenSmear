# Datos (`data/`)

Esta carpeta almacena únicamente scripts de descarga y partición de datasets públicos.
**No subas imágenes ni pesos de modelos al repositorio** (ignorados en `.gitignore`).

Estructura esperada en local:
- `data/raw/`: imágenes y anotaciones originales sin modificar.
- `data/processed/`: manifiestos de partición (`train.csv`, `val.csv`, `test.csv`) agrupados por lámina o paciente.

## Datasets candidatos

| Dataset | Uso propuesto | Condición importante |
|---|---|---|
| [PBC / Acevedo et al.](https://data.mendeley.com/datasets/snkd93bnjr/1) | Principal para clasificar células individuales: 17.092 imágenes, ocho grupos celulares, CC BY 4.0 | El espejo público documenta imagen y clase, pero no identificador de paciente/lámina. No afirmar evaluación agrupada sin recuperar esa información. |
| [Raabin-WBC](https://raabindata.com/) | Validación externa exploratoria de leucocitos y estudio de variación entre microscopios | Revisar su licencia y metadatos originales; las clases no coinciden exactamente con PBC. |
| [BCCD](https://github.com/Shenggan/BCCD_Dataset) | Etapa posterior: detección de eritrocitos, leucocitos y plaquetas en campos completos | Pequeño y con anotaciones incompletas reportadas; no usar como prueba clínica ni como benchmark principal. |
| [NLM Malaria Cell Images](https://data.lhncbc.nlm.nih.gov/public/Malaria/) | Comparación metodológica de particiones por paciente; no es dataset de dengue | Incluye CSV de correspondencia paciente–célula; trata malaria, una tarea biológica distinta. |

Para el primer experimento se propone **PBC** porque coincide con clasificación celular. Antes de entrenar, verificar etiquetas, licencia, duplicados y disponibilidad de identificadores de grupo. Con los metadatos públicos conocidos, la comparación será exploratoria a nivel de imagen; la separación por paciente requiere otra fuente de datos.

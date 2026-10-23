# Analítica Predictiva — Industria Azucarera (Ingenio Providencia)

Laboratorio 1: **regresión** (predecir TCH y %Sac.Caña) y **clasificación**
(niveles alto/medio/bajo) sobre datos históricos de producción de caña.

## Estructura del repositorio

```
.
├── data/
│   ├── raw/          # datasets originales (.xlsx) — no se modifican
│   ├── interim/      # datos intermedios
│   └── processed/    # datos limpios listos para modelar
├── docs/             # enunciado, rúbrica, PDF de referencia, diccionario de datos
├── notebooks/
│   ├── Laboratorio1_Industria_Azucarera.ipynb  # TODO el laboratorio en un solo notebook (entregable)
│   └── 01..06_*.ipynb    # las mismas partes por separado (fuente del notebook único)
├── src/              # código reutilizable importado por los notebooks
│   ├── config.py         # rutas, targets, columnas de leakage, predictores
│   ├── data_loading.py   # carga de .xlsx y reporte de nulos
│   ├── preprocessing.py  # limpieza, terciles, pipelines (ColumnTransformer)
│   └── evaluation.py     # métricas de regresión/clasificación, VIF, confusión
├── scripts/
│   ├── audit_data.py     # verifica el andamiaje y genera el diccionario de datos
│   └── unir_notebooks.py # une los notebooks 01..06 en el notebook único
├── models/           # modelos serializados (.pkl)
├── reports/
│   ├── figures/      # gráficos generados
│   └── report/       # informe final IEEE (máx. 5 páginas)
├── requirements.txt
└── ROADMAP.md        # plan de ejecución paso a paso con verificación
```

## Puesta en marcha

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Verificar que los datos y la configuración están correctos:
python -m scripts.audit_data

# Notebook con todo el desarrollo (Tareas 1-4):
jupyter lab notebooks/Laboratorio1_Industria_Azucarera.ipynb

# Si se edita alguno de los notebooks 01..06, regenerar el notebook único:
python scripts/unir_notebooks.py
jupyter nbconvert --to notebook --execute --inplace notebooks/Laboratorio1_Industria_Azucarera.ipynb
```

## Datasets

| Dataset | Filas × Cols | Uso | Objetivos |
|---|---|---|---|
| `HISTORICO_SUERTES.xlsx` | 21027 × 85 | Regresión | `TCH`, `%Sac.Caña` |
| `BD_IPSA_1940.xlsx` | 2187 × 21 | Clasificación | niveles de `TCH` y `sacarosa` |

> **Data leakage:** variables como `TAH`, `Ton.Azucar`, `%ATR`, `KATRHM`, `Rdto`,
> `TCHM`, `TAHM`, `%Sac.Muestreadora` se derivan de las objetivo o solo se conocen
> tras la cosecha. Están listadas en `src/config.py` y **se excluyen del modelado**.

Ver `ROADMAP.md` para el plan completo y los criterios de verificación.

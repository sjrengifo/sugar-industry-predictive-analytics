"""Une los notebooks 01-06 en un solo notebook con todo el desarrollo del laboratorio.

Uso (desde la raíz del repo):
    python scripts/unir_notebooks.py
    jupyter nbconvert --to notebook --execute --inplace notebooks/Laboratorio1_Industria_Azucarera.ipynb
"""
import re
import uuid
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"
OUT = NB / "Laboratorio1_Industria_Azucarera.ipynb"

PARTES = [
    ("01_contexto_negocio", "Parte 1", "Tarea 1 — Contexto del negocio"),
    ("02_eda_regresion", "Parte 2", "Tarea 2 — EDA y preprocesamiento (regresión)"),
    ("03_eda_clasificacion", "Parte 3", "Tarea 2 — EDA y preprocesamiento (clasificación)"),
    ("04_regresion", "Parte 4", "Tarea 3 — Modelos de regresión"),
    ("05_clasificacion", "Parte 5", "Tarea 3 — Modelos de clasificación"),
    ("06_resultados_comparacion", "Parte 6", "Tarea 4 — Comparación de resultados y conclusiones"),
]

# Las Partes 2 y 3 numeraban sus fuentes por separado; se pasan a la numeración global (la de la Parte 1).
CITAS = {
    "02_eda_regresion": {1: 3, 2: 4, 3: 5, 4: 8},
    "03_eda_clasificacion": {1: 3, 2: 4, 3: 5},
}

# Referencias entre notebooks que ahora son referencias entre partes.
TEXTO = [
    ("En este notebook preparamos", "En esta parte preparamos"),
    ("Aquí preparamos", "En esta parte preparamos"),
    ("están al final del notebook", "están al final del notebook (sección *Fuentes*)"),
    ("se usa en todos los notebooks", "se usa en todo el laboratorio"),
    ("en el notebook 02", "en la Parte 2"),
    ("del notebook 02", "de la Parte 2"),
    ("que en el notebook 02", "que en la Parte 2"),
    ("## Funciones de apoyo del notebook", "## Funciones de apoyo"),
    ("Notebook de **consolidación**", "Parte de **consolidación**"),
    ("por los notebooks\n> 04 y 05", "en las Partes\n> 4 y 5"),
    ("por los notebooks 04 y 05", "en las Partes 4 y 5"),
    ("### Conclusiones de la Fase 3 (", "### Conclusiones ("),
]

SETUP = """\
import sys; sys.path.insert(0, '..')
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, joblib
import matplotlib.pyplot as plt, seaborn as sns
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset
from sklearn.base import clone
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.inspection import permutation_importance
from IPython.display import Image, display
from src import config as cfg, data_loading as dl, preprocessing as pp, modeling as md, evaluation as ev

pd.set_option('display.max_columns', 100)
sns.set_theme(style='whitegrid')
for carpeta in [cfg.FIGURES, cfg.DATA_PROCESSED, cfg.MODELS, cfg.TABLES]:
    carpeta.mkdir(parents=True, exist_ok=True)"""

# Líneas de configuración que ya están en la celda SETUP y se quitan de la primera celda de cada parte.
LINEA_SETUP = re.compile(r"^(import |from |sns\.set_theme|pd\.set_option|cfg\.\w+\.mkdir)")

INTRO = """\
# Laboratorio 1 — Predicción y clasificación en la industria azucarera
### Ingenio Providencia · TCH y %Sac.Caña

**Integrantes:** Juan Manuel Ramirez · Juan Sebastian Poveda · Samuel Jose Rengifo

Este notebook tiene **todo el desarrollo del laboratorio** en orden, siguiendo las cuatro tareas
del enunciado:

| Parte | Tarea | Contenido | Base de datos |
|---|---|---|---|
| 1 | Tarea 1 | Contexto del negocio: sector, factores del TCH y la sacarosa, Ingenio Providencia y ML en caña | — |
| 2 | Tarea 2 | Selección de variables, faltantes e imputación, EDA y VIF para **regresión** | `HISTORICO_SUERTES` |
| 3 | Tarea 2 | Lo mismo para **clasificación** (niveles bajo / medio / alto) | `BD_IPSA_1940` |
| 4 | Tarea 3 | Modelos de regresión: lineal (OLS) → Random Forest y XGBoost | `HISTORICO_SUERTES` |
| 5 | Tarea 3 | Modelos de clasificación: logística y KNN → Random Forest, XGBoost y SVM | `BD_IPSA_1940` |
| 6 | Tarea 4 | Comparación de todos los modelos e interpretación para el negocio | — |

Las fuentes están al final, con una sola numeración para todo el notebook (los números entre
corchetes, por ejemplo **[3]**, indican de dónde sale cada dato). El código reutilizable está en
la carpeta `src/` y los datos originales en `data/raw/`. El informe en formato IEEE está en
`reports/report/informe.pdf`.

> **Para ejecutarlo:** correr las celdas en orden de arriba a abajo. La Parte 2 y la Parte 3
> guardan los datos limpios que usan las Partes 4 y 5, y estas guardan las tablas de métricas que
> lee la Parte 6. La Parte 4 es la más lenta (unos 3 a 5 minutos) por la búsqueda de hiperparámetros."""


def renumerar(texto, mapa):
    return re.sub(r"\[(\d+)\]", lambda m: f"[{mapa.get(int(m.group(1)), int(m.group(1)))}]", texto)


def es_fuentes(celda):
    return celda.cell_type == "markdown" and "## Fuentes" in celda.source


def main():
    celdas = [nbformat.v4.new_markdown_cell(INTRO),
              nbformat.v4.new_markdown_cell("## Configuración\n\nLibrerías y módulos propios que se usan en todo el laboratorio."),
              nbformat.v4.new_code_cell(SETUP)]
    fuentes = None

    for nombre, parte, titulo in PARTES:
        nb = nbformat.read(NB / f"{nombre}.ipynb", as_version=4)
        primera_code = True
        for i, c in enumerate(nb.cells):
            c = nbformat.from_dict(dict(c))
            c["id"] = uuid.uuid4().hex[:8]
            if c.cell_type == "code":
                c.outputs, c.execution_count = [], None
                if primera_code:
                    lineas = [l for l in c.source.splitlines() if not LINEA_SETUP.match(l)]
                    c.source = "\n".join(lineas).strip("\n")
                    primera_code = False
                if not c.source:
                    continue
            else:
                if es_fuentes(c):
                    if nombre == "01_contexto_negocio":
                        fuentes = c.source
                        continue
                    # Demás partes: se conserva lo que haya antes (p. ej. el resumen) y se quita la lista local.
                    c.source = c.source.split("## Fuentes")[0].rstrip().rstrip("-").rstrip()
                    if not c.source:
                        continue
                if i == 0:
                    c.source = re.sub(r"^# .*", f"# {parte} · {titulo}", c.source, count=1)
                    c.source = "---\n" + c.source
                if nombre in CITAS:
                    c.source = renumerar(c.source, CITAS[nombre])
                for viejo, nuevo in TEXTO:
                    c.source = c.source.replace(viejo, nuevo)
            celdas.append(c)

    celdas.append(nbformat.v4.new_markdown_cell(
        "---\n" + fuentes.replace("## Fuentes", "# Fuentes\n\nSon las fuentes de todo el laboratorio "
                                                "(Partes 1, 2 y 3 y el informe).", 1)))

    out = nbformat.v4.new_notebook(cells=celdas)
    out.metadata = nbformat.read(NB / "02_eda_regresion.ipynb", as_version=4).metadata
    nbformat.validate(out)
    nbformat.write(out, OUT)
    print(f"{OUT.relative_to(ROOT)}: {len(celdas)} celdas")


if __name__ == "__main__":
    main()

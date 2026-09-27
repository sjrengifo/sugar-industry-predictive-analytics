"""Configuración central del laboratorio.

Concentra rutas, variables objetivo, columnas con fuga de información
(data leakage) y los conjuntos de predictores justificados en la Tarea 2.
Importar desde los notebooks: ``from src import config as cfg``.
"""
from pathlib import Path

# ----------------------------------------------------------------------
# Rutas
# ----------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
MODELS = ROOT / "models"

HISTORICO_XLSX = DATA_RAW / "HISTORICO_SUERTES.xlsx"      # regresión
IPSA_XLSX = DATA_RAW / "BD_IPSA_1940.xlsx"                # clasificación

RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5

# ----------------------------------------------------------------------
# Variables objetivo
# ----------------------------------------------------------------------
# Regresión (HISTORICO_SUERTES)
TARGET_TCH = "TCH"              # Toneladas de caña por hectárea
TARGET_SAC = "%Sac.Caña"        # Porcentaje de sacarosa

# Clasificación (BD_IPSA_1940): las continuas se discretizan en 3 niveles
TARGET_TCH_IPSA = "TCH"
TARGET_SAC_IPSA = "sacarosa"    # equivale a %Sac.Caña en esta base
CLASS_LABELS = ["bajo", "medio", "alto"]

# ----------------------------------------------------------------------
# FUGA DE INFORMACIÓN (data leakage)
# ----------------------------------------------------------------------
# Variables derivadas de las objetivo o conocidas solo DESPUÉS de cosechar.
# El enunciado las señala explícitamente; deben EXCLUIRSE del modelado.
LEAKAGE_HISTORICO = [
    "TAH", "TAHM", "TCHM", "Ton.Azucar", "Rdto", "%ATR", "KATRHM",
    "%Sac.Muestreadora", "Sac.Caña Precosecha", "Edad.Precosecha",
    "TonUltCorte", "Brix", "Pureza", "%AR Jugo", "%Fibra Caña",
    "%ME Min", "%ME Veg", "%ME Tot", "Fosfato Jugo",
]

# Identificadores sin poder predictivo (descartar).
ID_COLS_HISTORICO = [
    "Nombre", "Hacienda", "Suerte", "Cod.Estado #", "Cod.Estado",
    "Codigo Estacion", "Cod. T.Cultivo", "Destino 1=Semilla",
]

# En BD_IPSA la fuga es menor porque la base ya viene depurada, pero al
# clasificar UNA objetivo no debe usarse la OTRA como predictor directo.
ID_COLS_IPSA = ["Unnamed: 0", "NOME", "FAZ", "TAL"]

# ----------------------------------------------------------------------
# Predictores candidatos (Tarea 2 — justificar en el informe)
# ----------------------------------------------------------------------
# Regresión: agronomía + manejo + clima (pre-cosecha).
PREDICTORS_HISTORICO = [
    "Zona", "Tenencia", "Suelo", "Area Neta", "Dist Km", "Variedad",
    "Edad Ult Cos", "Vejez", "Dosis Madurante", "Semanas mad.",
    "Num.Riegos", "M3 Riego", "%Infest.Diatrea",
    "Lluvias (2 Meses Ant.)", "Lluvias Ciclo",
    "Temp. Media Ciclo", "Humedad Rel Media Ciclo", "Radiacion Solar Ciclo",
    "Precipitacion Ciclo",
]

# Clasificación (BD_IPSA): predictores sugeridos por el enunciado.
PREDICTORS_IPSA = [
    "tipocorte", "variedad", "madurada", "producto", "dosismad",
    "semsmad", "edad", "cortes", "me", "vejez", "mes", "periodo",
    "lluvias", "grupo_tenencia", "pct_diatrea",
]

CATEGORICAL_IPSA = ["tipocorte", "variedad", "madurada", "producto", "grupo_tenencia"]

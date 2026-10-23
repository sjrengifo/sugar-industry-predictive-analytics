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
TABLES = ROOT / "reports" / "tables"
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
# Nota: 'Cod.Estado #' NO es un identificador: es el número de corte (0 = plantilla,
# 1, 2, ... = socas). Se conserva renombrado como 'Num_corte'. 'Cod.Estado' es su
# versión en texto (redundante) y 'Cod. T.Cultivo' es el código de 'Cultivo'.
ID_COLS_HISTORICO = [
    "Nombre", "Hacienda", "Suerte", "Cod.Estado",
    "Codigo Estacion", "Cod. T.Cultivo", "Destino 1=Semilla",
]

# En BD_IPSA la fuga es menor porque la base ya viene depurada, pero al
# clasificar UNA objetivo no debe usarse la OTRA como predictor directo.
ID_COLS_IPSA = ["Unnamed: 0", "NOME", "FAZ", "TAL"]

# 'me' (materia extraña, %) tiene la misma escala que '%ME Tot' de HISTORICO, que se
# mide en el ingenio al recibir la caña cosechada -> post-cosecha, se excluye.
LEAKAGE_IPSA = ["me"]

# ----------------------------------------------------------------------
# Parámetros de preprocesamiento
# ----------------------------------------------------------------------
HIGH_MISSING_THRESHOLD = 60.0   # % de nulos por encima del cual se descarta una columna
TCH_VALID_RANGE = (20, 300)     # t/ha fuera de este rango = error de registro (se eliminan)
RARE_CATEGORY_TOP_N = 15        # niveles a conservar en categóricas de alta cardinalidad

# ----------------------------------------------------------------------
# Predictores candidatos (Tarea 2 — justificar en el informe)
# ----------------------------------------------------------------------
# Regresión (HISTORICO): agronomía + manejo + clima PRE-cosecha.
# NOTA: las climáticas de estación (Temp/Humedad/Radiación/Precipitación "Ciclo")
# se EXCLUYEN porque están ~78.5% nulas (solo lotes con 'Codigo Estacion'); la señal
# climática la aportan las variables 'Lluvias*' (con sus ceros falsos imputados).
# '%Infest.Diatrea' se excluye por tener 73% de nulos. La edad desde la siembra
# (derivada de 'F.Siembra') se descarta por ser casi igual a 'Num_corte' (r=0.96, VIF~14).
CATEGORICAL_HISTORICO = ["Zona", "Tenencia", "Suelo", "Variedad", "Cultivo"]
NUMERIC_HISTORICO = [
    "Area Neta", "Dist Km", "Edad Ult Cos", "Num_corte", "Vejez",
    "Dosis Madurante", "Semanas mad.", "Num.Riegos", "M3 Riego",
    "Lluvias (2 Meses Ant.)", "Lluvias Ciclo",
]
PREDICTORS_HISTORICO = CATEGORICAL_HISTORICO + NUMERIC_HISTORICO

# Clasificación (BD_IPSA): predictores del enunciado, SIN las columnas constantes
# (tipocorte, variedad, madurada, producto son monovalor en esta base → se descartan)
# y sin 'me' (post-cosecha, ver LEAKAGE_IPSA).
CATEGORICAL_IPSA = ["grupo_tenencia"]
NUMERIC_IPSA = [
    "dosismad", "semsmad", "edad", "cortes", "vejez",
    "mes", "periodo", "lluvias", "pct_diatrea",
]
PREDICTORS_IPSA = CATEGORICAL_IPSA + NUMERIC_IPSA

# Columnas constantes en BD_IPSA (una sola variedad): sin poder predictivo.
CONSTANT_IPSA = ["tipocorte", "variedad", "madurada", "producto"]

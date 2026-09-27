"""Limpieza, discretización y armado de pipelines de preprocesamiento."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from . import config as cfg


def drop_leakage(df: pd.DataFrame, extra: list[str] | None = None) -> pd.DataFrame:
    """Elimina columnas con fuga de información e identificadores."""
    cols = set(cfg.LEAKAGE_HISTORICO + cfg.ID_COLS_HISTORICO + (extra or []))
    return df.drop(columns=[c for c in cols if c in df.columns])


def make_tercile_labels(s: pd.Series, labels=None) -> pd.Series:
    """Discretiza una variable continua en 3 niveles por terciles (bajo/medio/alto).

    Se usa para construir la variable objetivo de clasificación a partir de
    TCH y %Sac.Caña, tal como pide el enunciado.
    """
    labels = labels or cfg.CLASS_LABELS
    return pd.qcut(s, q=3, labels=labels)


def build_preprocessor(numeric: list[str], categorical: list[str],
                       scale: bool = True) -> ColumnTransformer:
    """ColumnTransformer: imputa + escala numéricas, imputa + One-Hot categóricas.

    ``scale=True`` para modelos sensibles a escala (regresión lineal/logística,
    KNN, SVM); ``scale=False`` para modelos de árboles (RF, XGBoost).
    """
    num_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scaler", StandardScaler()))

    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    return ColumnTransformer([
        ("num", Pipeline(num_steps), numeric),
        ("cat", cat_pipe, categorical),
    ])


def high_missing_cols(df: pd.DataFrame, threshold: float = 60.0) -> list[str]:
    """Columnas con más de ``threshold``% de nulos (candidatas a descartar)."""
    pct = df.isnull().mean() * 100
    return pct[pct > threshold].index.tolist()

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


def high_missing_cols(df: pd.DataFrame, threshold: float | None = None) -> list[str]:
    """Columnas con más de ``threshold``% de nulos (candidatas a descartar)."""
    threshold = cfg.HIGH_MISSING_THRESHOLD if threshold is None else threshold
    pct = df.isnull().mean() * 100
    return pct[pct > threshold].index.tolist()


def impute_by_group(df: pd.DataFrame, col: str, by: list[str],
                    fallback_by: list[str] | None = None) -> pd.Series:
    """Rellena los nulos de ``col`` con la mediana de su grupo (p. ej. misma zona y periodo).

    Si el grupo no tiene datos, usa ``fallback_by`` y, al final, la mediana global.
    """
    s = df[col].copy()
    for keys in [by, fallback_by]:
        if keys:
            s = s.fillna(df.groupby(keys)[col].transform("median"))
    return s.fillna(df[col].median())


def group_rare_categories(s: pd.Series, top_n: int | None = None,
                          other: str = "Otros") -> pd.Series:
    """Conserva los ``top_n`` niveles más frecuentes y agrupa el resto en ``other``.

    Útil para categóricas de alta cardinalidad (p. ej. Suelo con 102 niveles o
    Variedad con 58) antes del One-Hot, para controlar la dimensionalidad.
    """
    top_n = cfg.RARE_CATEGORY_TOP_N if top_n is None else top_n
    top = s.value_counts().nlargest(top_n).index
    return s.where(s.isin(top), other)

"""Helpers de modelamiento (Fase 3): split, pipelines, tuning y CV.

Centraliza la lógica que se repite entre los dos objetivos de cada tarea
(TCH / %Sac.Caña en regresión; nivel_TCH / nivel_Sac en clasificación) para
mantener los notebooks concisos y evitar fuga de información.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from xgboost import XGBClassifier, XGBRegressor

from . import config as cfg
from . import preprocessing as pp


# ----------------------------------------------------------------------
# Datos
# ----------------------------------------------------------------------
def split_Xy(df: pd.DataFrame, target: str, predictors: list[str],
             dropna_target: bool = False, stratify: bool = False):
    """Separa X/y y hace hold-out 80/20 reproducible.

    ``dropna_target`` elimina filas con target nulo (p. ej. %Sac.Caña) — nunca
    se imputa la variable objetivo. ``stratify`` para clasificación.
    """
    data = df.dropna(subset=[target]) if dropna_target else df
    X = data[predictors].copy()
    y = data[target].copy()
    strat = y if stratify else None
    return train_test_split(X, y, test_size=cfg.TEST_SIZE,
                            random_state=cfg.RANDOM_STATE, stratify=strat)


def preprocessors(numeric: list[str], categorical: list[str]):
    """Devuelve (preprocesador_escalado, preprocesador_sin_escalar).

    El escalado se usa para modelos sensibles (lineales, KNN, SVM); los árboles
    (RF, XGBoost) no lo necesitan.
    """
    scaled = pp.build_preprocessor(numeric, categorical, scale=True)
    unscaled = pp.build_preprocessor(numeric, categorical, scale=False)
    return scaled, unscaled


# ----------------------------------------------------------------------
# Catálogo de modelos (pipeline = preprocesador + estimador)
# ----------------------------------------------------------------------
def make_regressors(numeric, categorical) -> dict[str, tuple[Pipeline, dict]]:
    """{nombre: (pipeline, param_grid)} para regresión (RF y XGBoost).

    Los estimadores usan n_jobs=1: el paralelismo lo pone GridSearchCV (n_jobs=-1);
    si ambos usan todos los núcleos, los procesos compiten y el ajuste se vuelve muy lento.
    """
    _, unscaled = preprocessors(numeric, categorical)
    rf = Pipeline([("prep", unscaled),
                   ("model", RandomForestRegressor(random_state=cfg.RANDOM_STATE, n_jobs=1))])
    xgb = Pipeline([("prep", unscaled),
                    ("model", XGBRegressor(random_state=cfg.RANDOM_STATE, n_jobs=1,
                                           tree_method="hist"))])
    return {
        # Grids modestos: prioridad que el notebook corra de punta a punta en
        # tiempo razonable sobre ~21k filas (ver plan de la Fase 3).
        "RandomForest": (rf, {
            "model__n_estimators": [300],
            "model__max_depth": [None, 20],
            "model__min_samples_leaf": [1, 5],
        }),
        "XGBoost": (xgb, {
            "model__n_estimators": [400],
            "model__max_depth": [4, 6, 8],
            "model__learning_rate": [0.05, 0.1],
        }),
    }


def make_classifiers(numeric, categorical) -> dict[str, tuple[Pipeline, dict]]:
    """{nombre: (pipeline, param_grid)} para clasificación.

    Benchmarks: Logística (L1/L2) y KNN. Avanzados: RF, XGBoost, SVM (RBF).
    """
    scaled, unscaled = preprocessors(numeric, categorical)

    def scaled_pipe(est):
        return Pipeline([("prep", scaled), ("model", est)])

    logit = scaled_pipe(LogisticRegression(max_iter=2000, solver="saga"))
    knn = scaled_pipe(KNeighborsClassifier())
    svm = scaled_pipe(SVC(random_state=cfg.RANDOM_STATE))
    rf = Pipeline([("prep", unscaled),
                   ("model", RandomForestClassifier(random_state=cfg.RANDOM_STATE, n_jobs=1))])
    xgb = Pipeline([("prep", unscaled),
                    ("model", XGBClassifier(random_state=cfg.RANDOM_STATE, n_jobs=1,
                                            tree_method="hist"))])
    return {
        "Logistica": (logit, {
            "model__penalty": ["l1", "l2"],
            "model__C": [0.1, 1.0, 10.0],
        }),
        "KNN": (knn, {
            "model__n_neighbors": list(range(1, 80, 2)),  # curva de k en el notebook
            "model__weights": ["uniform", "distance"],
        }),
        "RandomForest": (rf, {
            "model__n_estimators": [200, 400],
            "model__max_depth": [None, 15],
        }),
        "XGBoost": (xgb, {
            "model__n_estimators": [300, 600],
            "model__max_depth": [3, 5],
            "model__learning_rate": [0.05, 0.1],
        }),
        "SVM": (svm, {
            "model__C": [1.0, 10.0],
            "model__gamma": ["scale", "auto"],
            "model__kernel": ["rbf"],
        }),
    }


# ----------------------------------------------------------------------
# Ajuste y validación
# ----------------------------------------------------------------------
def tune_and_fit(pipe: Pipeline, param_grid: dict, X_tr, y_tr, scoring: str,
                 cv: int | None = None) -> GridSearchCV:
    """GridSearchCV (k-fold) sobre el conjunto de entrenamiento."""
    cv = cfg.CV_FOLDS if cv is None else cv
    gs = GridSearchCV(pipe, param_grid, scoring=scoring, cv=cv, n_jobs=-1)
    gs.fit(X_tr, y_tr)
    return gs


def cv_score(pipe: Pipeline, X_tr, y_tr, scoring: str, cv: int | None = None) -> np.ndarray:
    """cross_val_score k-fold (comparación honesta en entrenamiento)."""
    cv = cfg.CV_FOLDS if cv is None else cv
    return cross_val_score(pipe, X_tr, y_tr, scoring=scoring, cv=cv, n_jobs=-1)


def feature_names(fitted_pipe: Pipeline) -> list[str]:
    """Nombres de columnas tras el ColumnTransformer (para feature importance)."""
    return list(fitted_pipe.named_steps["prep"].get_feature_names_out())

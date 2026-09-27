"""Métricas y utilidades de evaluación (regresión y clasificación)."""
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, cohen_kappa_score, confusion_matrix, f1_score,
    mean_absolute_error, mean_squared_error, precision_score, r2_score,
    recall_score,
)
from statsmodels.stats.outliers_influence import variance_inflation_factor


def regression_metrics(y_true, y_pred) -> dict:
    """R², RMSE y MAE (métricas pedidas en el enunciado)."""
    return {
        "R2": r2_score(y_true, y_pred),
        "RMSE": np.sqrt(mean_squared_error(y_true, y_pred)),
        "MAE": mean_absolute_error(y_true, y_pred),
    }


def classification_metrics(y_true, y_pred, average: str = "macro") -> dict:
    """Accuracy, Precision, Recall, F1 y Kappa (enunciado)."""
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, average=average, zero_division=0),
        "Recall": recall_score(y_true, y_pred, average=average, zero_division=0),
        "F1": f1_score(y_true, y_pred, average=average, zero_division=0),
        "Kappa": cohen_kappa_score(y_true, y_pred),
    }


def compute_vif(X: pd.DataFrame) -> pd.DataFrame:
    """Factor de Inflación de la Varianza por columna (detección de multicolinealidad).

    ``X`` debe contener solo columnas numéricas sin nulos.
    """
    X = X.assign(_const=1.0)
    rows = [
        {"variable": col, "VIF": variance_inflation_factor(X.values, i)}
        for i, col in enumerate(X.columns) if col != "_const"
    ]
    return pd.DataFrame(rows).sort_values("VIF", ascending=False).reset_index(drop=True)


def confusion_df(y_true, y_pred, labels) -> pd.DataFrame:
    """Matriz de confusión etiquetada como DataFrame."""
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return pd.DataFrame(cm, index=[f"real_{l}" for l in labels],
                        columns=[f"pred_{l}" for l in labels])

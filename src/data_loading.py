"""Carga de los datasets crudos desde data/raw."""
import pandas as pd

from . import config as cfg


def load_historico() -> pd.DataFrame:
    """HISTORICO_SUERTES (regresión). Hoja1 contiene los datos."""
    return pd.read_excel(cfg.HISTORICO_XLSX, sheet_name="Hoja1")


def load_ipsa() -> pd.DataFrame:
    """BD_IPSA_1940 (clasificación). La hoja de datos es 'BD_IPSA'."""
    return pd.read_excel(cfg.IPSA_XLSX, sheet_name="BD_IPSA")


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Porcentaje y conteo de nulos por columna, ordenado desc."""
    n = len(df)
    rep = pd.DataFrame({
        "n_missing": df.isnull().sum(),
        "pct_missing": (df.isnull().mean() * 100).round(2),
        "dtype": df.dtypes.astype(str),
    })
    return rep.sort_values("pct_missing", ascending=False)

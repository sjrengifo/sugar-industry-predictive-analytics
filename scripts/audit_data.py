"""Auditoría de datos y verificación del andamiaje.

Ejecuta:  python -m scripts.audit_data   (desde la raíz del repo)

- Carga ambos datasets.
- Verifica que las columnas declaradas en src/config.py existan realmente.
- Reporta nulos y genera docs/data_dictionary.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config as cfg
from src import data_loading as dl


def _check(cols, df, name):
    missing = [c for c in cols if c not in df.columns]
    status = "OK" if not missing else f"FALTAN: {missing}"
    print(f"  [{name}] {len(cols) - len(missing)}/{len(cols)} presentes -> {status}")
    return missing


def main() -> int:
    hist = dl.load_historico()
    ipsa = dl.load_ipsa()
    print(f"HISTORICO_SUERTES: {hist.shape}   BD_IPSA_1940: {ipsa.shape}\n")

    print("Verificación de columnas configuradas:")
    problems = []
    problems += _check([cfg.TARGET_TCH, cfg.TARGET_SAC], hist, "targets regresión")
    problems += _check(cfg.PREDICTORS_HISTORICO, hist, "predictores regresión")
    problems += _check(cfg.LEAKAGE_HISTORICO, hist, "leakage regresión")
    problems += _check([cfg.TARGET_TCH_IPSA, cfg.TARGET_SAC_IPSA], ipsa, "targets clasif.")
    problems += _check(cfg.PREDICTORS_IPSA, ipsa, "predictores clasif.")

    # Diccionario de datos
    out = cfg.ROOT / "docs" / "data_dictionary.md"
    with out.open("w") as f:
        for name, df in [("HISTORICO_SUERTES", hist), ("BD_IPSA_1940", ipsa)]:
            f.write(f"# {name}\n\nFilas: {df.shape[0]} — Columnas: {df.shape[1]}\n\n")
            f.write("| Columna | Tipo | % Nulos |\n|---|---|---|\n")
            for c in df.columns:
                f.write(f"| {c} | {df[c].dtype} | {df[c].isnull().mean()*100:.1f} |\n")
            f.write("\n")
    print(f"\nDiccionario de datos -> {out.relative_to(cfg.ROOT)}")

    if problems:
        print(f"\n[!] Revisar {len(problems)} columnas ausentes en config.py")
        return 1
    print("\n[OK] Andamiaje verificado: todas las columnas configuradas existen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

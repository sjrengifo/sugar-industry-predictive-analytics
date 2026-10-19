# Roadmap de ejecución

Plan paso a paso alineado con las 4 tareas del enunciado y la rúbrica
(5 criterios × 20%). Cada fase incluye **entregable** y **verificación**.

Leyenda de estado: `[ ]` pendiente · `[~]` en progreso · `[x]` hecho.

---

## Fase 0 — Setup ✅ (hecho)

- [x] Estructura de carpetas y `.gitignore`.
- [x] `requirements.txt` + entorno virtual instalado.
- [x] Módulos `src/` (config, data_loading, preprocessing, evaluation).
- [x] `scripts/audit_data.py` ejecutado sin errores.
- **Verificación:** `python -m scripts.audit_data` → todas las columnas OK y
  `docs/data_dictionary.md` generado.

---

## Fase 1 — Contexto del negocio (Tarea 1) · notebook `01` ✅ (hecho)

Rúbrica: alimenta *Claridad y Rigor* + *Comunicación*.

- [x] Importancia económica/social (PIB ~0,7%, ~180k empleos, ~13 ingenios) con cifras citadas.
- [x] Factores de TCH (clima, suelo, variedad, edad, riego, fertilización) mapeados a variables.
- [x] Factores de %Sac.Caña (maduración, variedad, clima, madurantes).
- [x] Ingenio Providencia: historia, azúcar orgánica, B Corp y su efecto en los datos.
- [x] Estado del arte: ML en agricultura de precisión (RF, XGBoost, SVM, percepción remota).
- [x] Tabla de síntesis contexto → decisiones de modelado + 16 referencias citadas.
- **Entregable:** `notebooks/01_contexto_negocio.ipynb` (9 secciones, insumo directo del informe).
- **Verificación:** cada afirmación cuantitativa tiene fuente; cada factor se conecta con
  columnas concretas de los datasets (`Lluvias Ciclo`, `Variedad`, `Dosis Madurante`, etc.).

---

## Fase 2 — EDA y preprocesamiento (Tarea 2) · notebooks `02` y `03` ✅ (hecho)

Rúbrica: *Claridad y Rigor* (20%).

### Regresión (`02`, HISTORICO_SUERTES) ✅
- [x] Reporte de nulos por columna (`dl.missing_report`) + gráfico.
- [x] Descartar columnas con >60% nulos (incl. clima de estación 78.5% nulo) y justificarlo.
- [x] Distribuciones + boxplots de TCH y %Sac.Caña; outliers por IQR (se conservan).
- [x] **Matriz de correlación y detección de data leakage** (Rdto 0.97, TAH 0.87...; excluidas).
- [x] Selección y justificación de predictores; descartar identificadores; agrupar raras.
- [x] **VIF** sobre numéricas (`ev.compute_vif`).
- [x] Imputación justificada (mediana; `Dosis Madurante`→0) + `ColumnTransformer`.
- [x] Guardado `data/processed/historico_clean.parquet` (verificado sin leakage).

### Clasificación (`03`, BD_IPSA_1940) ✅
- [x] Descartar columnas **constantes** (`tipocorte`, `variedad`, `madurada`, `producto` — una sola variedad).
- [x] Crear objetivos por terciles (`pp.make_tercile_labels`) para TCH y sacarosa.
- [x] EDA de predictores y balance de clases (3 clases ~705–761, balanceadas).
- [x] Correlaciones del enunciado verificadas (edad~cortes = −0.28; TCH~sacarosa = −0.21).
- [x] Guardado `data/processed/ipsa_clean.parquet`.
- **Verificación:** ✅ ningún predictor final es leakage/constante; decisiones documentadas;
  3 clases balanceadas; ambos notebooks ejecutan de punta a punta (nbconvert).

---

## Fase 3 — Modelamiento (Tarea 3) · notebooks `04` y `05` ✅ (hecho)

Rúbrica: *Desarrollo de Modelos* (20%) + *Validación y Métricas* (20%).
Helpers reutilizables en `src/modeling.py` (split, pipelines, tuning, CV).

**Transversal:** split 80/20 desde el inicio + CV k=5 en entrenamiento.

### Regresión (`04`) — para TCH y para %Sac.Caña ✅
- [x] Benchmark: OLS (statsmodels) — p-values, signos, magnitud (40/52 signif. en TCH).
- [x] Diagnóstico de supuestos (residuos vs. ajustados, Q-Q, Breusch-Pagan → heterocedasticidad).
- [x] Avanzados: Random Forest y XGBoost (tuning CV=5).
- [x] Métricas R²/RMSE/MAE + feature importance + real-vs-predicho.
- **Resultado:** TCH → **XGBoost** test R²=0.47, RMSE=24.2 (vs lineal R²=0.28);
  %Sac.Caña → **RandomForest** test R²=0.40, RMSE=0.89 (vs lineal R²=0.23).

### Clasificación (`05`) — para niveles de TCH y de %Sac.Caña ✅
- [x] Benchmark: Logística multinomial (L1/L2) + KNN (k óptimo por CV).
- [x] Avanzados: Random Forest, XGBoost, SVM (RBF).
- [x] Métricas Accuracy/Precision/Recall/F1/Kappa + matriz de confusión + importancias.
- **Resultado:** niveles TCH → **RandomForest** Acc=0.53, F1=0.52, Kappa=0.29;
  niveles %Sac.Caña → **RandomForest** Acc=0.61, F1=0.60, Kappa=0.41 (vs logística ~0.47).
- **Verificación:** ✅ hiperparámetros por CV (no sobre test); test solo al final; árboles sin
  escalado, lineales/KNN/SVM con escalado; reproducible con `cfg.RANDOM_STATE`; ambos notebooks
  ejecutan de punta a punta (nbconvert). Mejores modelos serializados en `models/`.

---

## Fase 4 — Resultados e informe (Tarea 4) · notebook `06` + `reports/report/` ✅ (hecho)

Rúbrica: *Comunicación* (20%) + *Innovación* (20%).
Fuente de verdad: tablas de métricas en `reports/tables/*.csv` (generadas por 04/05);
el notebook 06 y el informe **no re-entrenan**, consolidan.

- [x] Tablas comparativas de todos los modelos (4 CSV → tablas unificadas en `06`).
- [x] Visualizaciones: importancia de variables, real vs. predicho, matrices de confusión
      + figura nueva `resumen_comparativo.png` (benchmark vs. avanzados).
- [x] Interpretación de negocio conectada con la Tarea 1 (no linealidad clima–suelo–variedad–manejo).
- [x] Informe IEEE **3 páginas** (`reports/report/informe.pdf`, clase IEEEtran, español, dos
      columnas, sin código): Resumen, Introducción, Metodología, Resultados/Discusión,
      Conclusiones y trabajo futuro + 12 referencias.
- [x] Propuestas de mejora (NDVI/Sentinel, sensores de campo, monitoreo en tiempo real,
      selección de variables/regularización) y limitaciones éticas/prácticas.
- **Resultado consolidado:** TCH→XGBoost R²=0.47 (+0.19 vs lineal); %Sac.Caña→RF R²=0.40 (+0.17);
  nivel_TCH→RF Acc=0.53/κ=0.29; nivel_Sac→RF Acc=0.61/κ=0.41 (+0.20 vs logística).
- **Verificación:** ✅ cada número del informe sale de los CSV; `informe.pdf` ≤5 páginas (3),
  formato IEEE, sin código; notebook 06 ejecuta de punta a punta (nbconvert) sin re-entrenar.

---

## Checklist final de entrega
- [x] Notebook(s) documentados y ejecutables de principio a fin (01–06, nbconvert).
- [x] Informe PDF (≤5 pág., IEEE) sin el código embebido (`reports/report/informe.pdf`, 3 pág.).
- [x] Sin data leakage en ningún modelo (columnas derivadas/post-cosecha excluidas en `config.py`).
- [x] Validación (hold-out 80/20 + CV k=5) y métricas correctamente aplicadas.
- [x] Los 5 criterios de la rúbrica cubiertos.

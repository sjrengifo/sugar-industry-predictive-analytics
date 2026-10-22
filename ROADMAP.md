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

### Regresión (`02`, HISTORICO_SUERTES) ✅ (refinado)
- [x] Leakage por correlación (Rdto 0.97, TAH 0.87...) excluido; identificadores revisados:
      `Cod.Estado #` resultó ser el **número de corte** → se conserva como `Num_corte`.
- [x] Predictores justificados con la Tarea 1 (+ `Cultivo` orgánico/normal); edad derivada de
      `F.Siembra` descartada por redundante con `Num_corte` (r=0.96, VIF≈14).
- [x] % nulos por columna; >60% descartadas (insumos, clima de estación, diatrea).
- [x] **Ceros falsos de lluvia (37%)** imputados con la mediana de la misma zona y mes;
      madurante/semanas/riegos vacíos → 0 (no se aplicó); suelo desde el mismo lote o "Desconocido".
- [x] Calidad: zona `ip05`, semanas negativas, lotes de semilla y TCH fuera de 20–300 t/ha (300 filas).
- [x] Distribuciones (hist, boxplot, Q-Q, D'Agostino), outliers por IQR, correlaciones y
      dispersión (TCH vs edad, %Sac vs lluvia de maduración), VIF final < 2.5.

### Clasificación (`03`, BD_IPSA_1940) ✅ (refinado)
- [x] Descartar 4 columnas **constantes** y `me` (materia extraña, post-cosecha → leakage).
- [x] Sin nulos, pero **31% de ceros falsos en lluvias** → mediana del mismo mes; valores
      imposibles (`semsmad` < 0, `dosismad` = 9) y un TCH de 6 t/ha corregidos.
- [x] Terciles → 3 clases balanceadas (705–760); cruce de niveles TCH × sacarosa.
- [x] Correlaciones del enunciado verificadas (edad~cortes −0.28; TCH~sacarosa −0.21;
      lluvias~sacarosa −0.29 tras imputar) y VIF < 2.5.
- **Verificación:** ✅ ningún predictor final es leakage/constante; decisiones documentadas;
  ambos notebooks ejecutan de punta a punta (nbconvert).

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
- **Resultado:** TCH → **XGBoost** test R²=0.50, RMSE=22.7 (vs lineal R²=0.27);
  %Sac.Caña → **RandomForest** test R²=0.41, RMSE=0.87 (vs lineal R²=0.26).

### Clasificación (`05`) — para niveles de TCH y de %Sac.Caña ✅
- [x] Benchmark: Logística multinomial (L1/L2) + KNN (k óptimo por CV).
- [x] Avanzados: Random Forest, XGBoost, SVM (RBF).
- [x] Métricas Accuracy/Precision/Recall/F1/Kappa + matriz de confusión + importancias.
- **Resultado:** niveles TCH → **RandomForest** Acc=0.52, F1=0.52, Kappa=0.28 (vs logística 0.18);
  niveles %Sac.Caña → **RandomForest** Acc=0.57, F1=0.56, Kappa=0.35 (vs logística 0.27).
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
- **Resultado consolidado:** TCH→XGBoost R²=0.50 (+0.23 vs lineal); %Sac.Caña→RF R²=0.41 (+0.15);
  nivel_TCH→RF Acc=0.52/κ=0.28; nivel_Sac→RF Acc=0.57/κ=0.35 (+0.09 vs logística).
- **Verificación:** ✅ cada número del informe sale de los CSV; `informe.pdf` ≤5 páginas (3),
  formato IEEE, sin código; notebook 06 ejecuta de punta a punta (nbconvert) sin re-entrenar.

---

## Checklist final de entrega
- [x] Notebook(s) documentados y ejecutables de principio a fin (01–06, nbconvert).
- [x] Informe PDF (≤5 pág., IEEE) sin el código embebido (`reports/report/informe.pdf`, 3 pág.).
- [x] Sin data leakage en ningún modelo (columnas derivadas/post-cosecha excluidas en `config.py`).
- [x] Validación (hold-out 80/20 + CV k=5) y métricas correctamente aplicadas.
- [x] Los 5 criterios de la rúbrica cubiertos.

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

## Fase 3 — Modelamiento (Tarea 3) · notebooks `04` y `05`

Rúbrica: *Desarrollo de Modelos* (20%) + *Validación y Métricas* (20%).

**Transversal:** split 80/20 desde el inicio + CV k=5 en entrenamiento.

### Regresión (`04`) — para TCH y para %Sac.Caña
- [ ] Benchmark: Regresión Lineal Múltiple (OLS) — p-values, signos, magnitud.
- [ ] Diagnóstico de supuestos (linealidad, homocedasticidad, normalidad residuos).
- [ ] ≥2 avanzados: Random Forest, XGBoost (opc. SVM).
- [ ] Métricas R²/RMSE/MAE (`ev.regression_metrics`) + feature importance.

### Clasificación (`05`) — para niveles de TCH y de %Sac.Caña
- [ ] Benchmark: Regresión Logística multinomial (L1/L2) + KNN (optimizar k).
- [ ] ≥2 avanzados: Random Forest, XGBoost, SVM (kernel no lineal).
- [ ] Métricas Accuracy/Precision/Recall/F1/Kappa (`ev.classification_metrics`).
- [ ] Matriz de confusión (`ev.confusion_df`) + feature importance.
- **Verificación:** hiperparámetros ajustados por CV (no sobre test); el test solo
  se toca al final; árboles sin escalado, modelos lineales/KNN/SVM con escalado;
  resultados reproducibles con `cfg.RANDOM_STATE`.

---

## Fase 4 — Resultados e informe (Tarea 4) · notebook `06` + `reports/report/`

Rúbrica: *Comunicación* (20%) + *Innovación* (20%).

- [ ] Tablas comparativas de todos los modelos.
- [ ] Visualizaciones: importancia de variables, real vs. predicho, confusión.
- [ ] Interpretación de negocio conectada con la Tarea 1.
- [ ] Informe IEEE ≤5 páginas (sin código anexo): Resumen, Introducción,
      Metodología, Resultados/Discusión, Conclusiones y trabajo futuro.
- [ ] Propuestas de mejora (sensores, imágenes satelitales, monitoreo en tiempo
      real) y limitaciones éticas/prácticas.
- **Verificación:** cada número del informe reproduce lo de los notebooks; el
  documento respeta el límite de páginas y el formato IEEE.

---

## Checklist final de entrega
- [ ] Notebook(s) documentados y ejecutables de principio a fin.
- [ ] Informe PDF (≤5 pág., IEEE) sin el código embebido.
- [ ] Sin data leakage en ningún modelo.
- [ ] Validación (hold-out + CV) y métricas correctamente aplicadas.
- [ ] Los 5 criterios de la rúbrica cubiertos.

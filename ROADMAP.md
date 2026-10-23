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
      dispersión (TCH vs edad, %Sac vs lluvia de maduración), VIF final ≤ 2.5.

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

## Fase 3 — Modelamiento (Tarea 3) · notebooks `04` y `05` ✅ (refinado)

Rúbrica: *Desarrollo de Modelos* (20%) + *Validación y Métricas* (20%).
Helpers reutilizables en `src/modeling.py` (split, pipelines, grids). Textos en tono estudiantil
con una lectura "¿Qué vemos?" después de cada tabla y gráfica.

**Transversal:** split 80/20 desde el inicio; hiperparámetros **y selección del mejor modelo** con
CV k=5 en entrenamiento; la prueba solo confirma al final.

### Regresión (`04`) — para TCH y para %Sac.Caña ✅
- [x] Benchmark OLS (statsmodels): coeficientes, efecto de 1 desv. estándar (magnitud), signo y
      p-values robustos (HC3); categóricas contra la categoría más común.
- [x] Supuestos: 4 gráficos (residuos vs. predichos, escala-localización, histograma, Q-Q) + RESET,
      Breusch-Pagan y Jarque-Bera. El diagnóstico reveló una edad de 78 meses (error), corregida en la Tarea 2.
- [x] Justificación de RF y XGBoost (interacciones/curvas + literatura) y tabla de hiperparámetros.
- [x] Importancia por permutación (por variable original) + real vs. predicho.
- **Resultado:** TCH → **XGBoost** test R²=0.52, RMSE=22.4 (vs lineal 0.27);
  %Sac.Caña → **XGBoost** test R²=0.42, RMSE=0.86 (vs lineal 0.26; RF 0.41, empatado).

### Clasificación (`05`) — para niveles de TCH y de %Sac.Caña ✅
- [x] Logística multinomial L1/L2 (grilla de C) + mapa de coeficientes + **ruta de regularización L1**
      para la selección de variables.
- [x] KNN con curva de F1 en CV para k = 1…79 (uniform vs. distance).
- [x] Avanzados: Random Forest, XGBoost, SVM (RBF), con justificación e hiperparámetros explicados.
- [x] Métricas Accuracy/Precision/Recall/F1/Kappa explicadas + matriz de confusión (bajo/medio/alto)
      + importancia por permutación con barras de variación.
- **Resultado:** niveles TCH → **RandomForest** Acc=0.52, F1=0.52, κ=0.28 (logística 0.18, KNN 0.24);
  niveles %Sac.Caña → **RandomForest** Acc=0.57, F1=0.56, κ=0.35 (logística 0.27).
- **Verificación:** ✅ test solo al final; árboles sin escalado, lineales/KNN/SVM con escalado;
  estimadores con `n_jobs=1` (el paralelismo lo pone GridSearchCV); reproducible con `cfg.RANDOM_STATE`.

---

## Fase 4 — Resultados e informe (Tarea 4) · notebook `06` + `reports/report/` ✅ (refinado)

Rúbrica: *Comunicación* (20%) + *Innovación* (20%).
Fuente de verdad: tablas de métricas en `reports/tables/*.csv` (generadas por 04/05);
el notebook 06 y el informe **no re-entrenan**, consolidan.

- [x] Notebook 06 reescrito en tono estudiantil: tablas comparativas, gráfica resumen, lecturas
      "¿Qué vemos?", coeficientes de la logística L1 y conclusiones para el negocio.
- [x] Informe IEEE de **4 páginas** (`reports/report/informe.pdf`, IEEEtran, español, sin código),
      reescrito en lenguaje sencillo y con más espacio para resultados y discusión:
  - Introducción con las cifras y fuentes verificadas de la Tarea 1 (9 referencias en formato IEEE).
  - Metodología: datos, selección de variables, faltantes (explicados por su significado),
    atípicos, modelos, validación 80/20 + CV k=5 y métricas.
  - Resultados: tablas con **todos** los modelos (3 de regresión y 5 de clasificación), importancia
    por permutación, real vs. predicho, coeficientes de la logística L1 y matriz de confusión.
  - Conclusiones: utilidad para el ingenio, mejoras concretas (NDVI, sensores, monitoreo semanal
    con reentrenamiento) y limitaciones prácticas y éticas.
- **Resultado consolidado:** TCH→XGBoost R²=0.52 (+0.25 vs lineal); %Sac.Caña→XGBoost R²=0.42 (+0.16);
  nivel_TCH→RF Acc=0.52/κ=0.28; nivel_Sac→RF Acc=0.57/κ=0.35 (+0.09 vs logística).
- **Verificación:** ✅ cada número del informe sale de los CSV; ≤5 páginas (4); notebook único
  ejecuta de punta a punta.

---

## Checklist final de entrega
- [x] Notebook(s) documentados y ejecutables de principio a fin (01–06, nbconvert).
- [x] Informe PDF (≤5 pág., IEEE) sin el código embebido (`reports/report/informe.pdf`, 4 pág.).
- [x] Sin data leakage en ningún modelo (columnas derivadas/post-cosecha excluidas en `config.py`).
- [x] Validación (hold-out 80/20 + CV k=5) y métricas correctamente aplicadas.
- [x] Los 5 criterios de la rúbrica cubiertos.

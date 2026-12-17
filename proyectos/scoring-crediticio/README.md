# Scoring de riesgo crediticio (Diplomado de Ciencia de Datos)
Modelo de probabilidad de incumplimiento con **datos 100 % sintéticos** (20.000 solicitudes, 24 meses).
- Validación **fuera de tiempo**: entrena con el 70 % más antiguo y prueba con el 30 % más reciente.
- Métricas bancarias: **AUC, Gini, KS, PSI** y calibración por deciles. Regresión logística (interpretable) frente a Gradient Boosting.
- Resultado (prueba): logística AUC 0,706 · Gini 0,411 · KS 0,326; Gradient Boosting AUC 0,692. La logística gana: los datos se generaron con relaciones casi lineales, así que no sorprende.
- Límites: los datos son inventados, el AUC refleja el generador y no un banco real; no hay tratamiento de desbalance, ni variables regulatorias, ni equidad (fairness).
```
pip install -r requirements.txt && python src/scoring.py && pytest -q tests
```

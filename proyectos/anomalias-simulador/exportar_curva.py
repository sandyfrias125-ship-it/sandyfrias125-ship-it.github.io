"""Exporta, para el simulador de la pagina web, cuantos fraudes se encuentran al revisar
una fraccion dada de las transacciones, con los mismos datos, semillas y modelos del
proyecto github.com/sandyfrias125-ship-it/deteccion-anomalias-auditoria."""
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

SEMILLA = 42
df = fetch_openml(data_id=1597, as_frame=True, parser="auto").frame
df["Class"] = df["Class"].astype(int)
X, y = df.drop(columns="Class"), df["Class"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=SEMILLA)
esc = StandardScaler().fit(X_tr)
Xtr, Xte = esc.transform(X_tr), esc.transform(X_te)
iso = IsolationForest(n_estimators=300, contamination="auto", random_state=SEMILLA, n_jobs=-1).fit(Xtr)
lr = LogisticRegression(max_iter=2000, class_weight="balanced").fit(Xtr, y_tr)
puntajes = {"no_supervisado": -iso.score_samples(Xte), "supervisado": lr.predict_proba(Xte)[:, 1]}

total, n = int(y_te.sum()), len(y_te)
fracciones = [0.0005, 0.001, 0.002, 0.003, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.04, 0.05]
salida = {"transacciones_prueba": n, "fraudes_prueba": total, "modelos": {}}
for nombre, p in puntajes.items():
    y_ord = y_te.values[np.argsort(-p)]
    pts = []
    for f in fracciones:
        k = max(1, int(n * f))
        h = int(y_ord[:k].sum())
        pts.append({"fraccion": f, "revisados": k, "fraudes": h,
                    "recall": round(h / total, 3), "precision": round(h / k, 3)})
    salida["modelos"][nombre] = pts
Path(__file__).resolve().parents[2].joinpath("assets/curva_revision.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: [p for p in v if p["fraccion"] == 0.01] for k, v in salida["modelos"].items()}))

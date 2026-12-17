"""Scoring de riesgo crediticio con datos SINTETICOS: modelo, KS, Gini, PSI y calibracion."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

FEATS = ["edad", "ingreso_mensual", "deuda_ingreso", "antiguedad_empleo", "atrasos_12m", "utilizacion_tarjeta", "monto_prestamo"]

def generar(n=20000, seed=7):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({
        "mes": np.sort(r.integers(1, 25, n)),                     # orden temporal (24 meses)
        "edad": r.integers(21, 70, n),
        "ingreso_mensual": np.round(r.lognormal(10.9, 0.5, n), 0),
        "deuda_ingreso": np.clip(r.normal(0.35, 0.15, n), 0.02, 1.2),
        "antiguedad_empleo": np.clip(r.gamma(2.0, 3.0, n), 0, 35),
        "atrasos_12m": r.poisson(0.6, n),
        "utilizacion_tarjeta": np.clip(r.beta(2, 3, n), 0, 1),
    })
    d["monto_prestamo"] = np.round(d.ingreso_mensual * r.uniform(2, 14, n), 0)
    z = (-4.6 + 3.2*d.deuda_ingreso + 0.55*d.atrasos_12m + 1.4*d.utilizacion_tarjeta
         - 0.04*d.antiguedad_empleo - 0.012*(d.edad-40) + 0.9*(d.monto_prestamo/d.ingreso_mensual/10))
    d["incumplimiento"] = (r.random(n) < 1/(1+np.exp(-z))).astype(int)
    return d

def ks(y, s):
    """Estadistico KS: maxima separacion entre las distribuciones acumuladas de malos y buenos."""
    d = pd.DataFrame({"y": y, "s": s}).sort_values("s")
    cm = (d.y == 1).cumsum() / max((d.y == 1).sum(), 1)
    cb = (d.y == 0).cumsum() / max((d.y == 0).sum(), 1)
    return float((cm - cb).abs().max())

def psi(esperado, actual, bins=10):
    """Indice de estabilidad poblacional entre dos distribuciones de score."""
    cortes = np.unique(np.quantile(esperado, np.linspace(0, 1, bins + 1)))
    cortes[0], cortes[-1] = -np.inf, np.inf
    e = np.histogram(esperado, cortes)[0] / len(esperado)
    a = np.histogram(actual, cortes)[0] / len(actual)
    e, a = np.clip(e, 1e-4, None), np.clip(a, 1e-4, None)
    return float(np.sum((a - e) * np.log(a / e)))

def correr(salida=None):
    d = generar()
    corte = d.mes.quantile(0.7)                                   # fuera de tiempo: entrena pasado, prueba futuro
    tr, te = d[d.mes <= corte], d[d.mes > corte]
    res = {"filas": len(d), "tasa_incumplimiento": round(float(d.incumplimiento.mean()), 4),
           "entrenamiento": len(tr), "prueba": len(te), "modelos": {}}
    modelos = {"Regresion logistica": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
               "Gradient Boosting": GradientBoostingClassifier(random_state=7)}
    for n, m in modelos.items():
        m.fit(tr[FEATS], tr.incumplimiento)
        s_tr, s_te = m.predict_proba(tr[FEATS])[:, 1], m.predict_proba(te[FEATS])[:, 1]
        auc = roc_auc_score(te.incumplimiento, s_te)
        res["modelos"][n] = {"AUC": round(auc, 3), "Gini": round(2*auc-1, 3), "KS": round(ks(te.incumplimiento, s_te), 3),
                             "PSI_entrenamiento_vs_prueba": round(psi(s_tr, s_te), 4)}
        if n == "Regresion logistica":
            dec = pd.DataFrame({"p": s_te, "y": te.incumplimiento.values})
            dec["decil"] = pd.qcut(dec.p.rank(method="first"), 10, labels=range(1, 11))
            res["calibracion_deciles"] = [{"decil": int(k), "pd_media": round(float(g.p.mean()), 4), "tasa_real": round(float(g.y.mean()), 4)}
                                          for k, g in dec.groupby("decil", observed=True)]
            res["coeficientes_estandarizados"] = {f: round(float(c), 3) for f, c in zip(FEATS, m[-1].coef_[0])}
    if salida:
        Path(salida).mkdir(exist_ok=True, parents=True)
        (Path(salida) / "resultados.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        c = pd.DataFrame(res["calibracion_deciles"]); fig, ax = plt.subplots(figsize=(6, 4), dpi=130)
        ax.plot(c.decil, c.pd_media, "o-", color="#1F5FBF", label="Predicha"); ax.plot(c.decil, c.tasa_real, "s--", color="#C27A00", label="Real")
        ax.set_xlabel("Decil de riesgo (10 = más riesgoso)"); ax.set_ylabel("Tasa de incumplimiento"); ax.legend()
        ax.set_title("Calibración por deciles (periodo de prueba)", loc="left", fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(Path(salida) / "calibracion.png")
    return res

if __name__ == "__main__":
    print(json.dumps(correr(Path(__file__).resolve().parents[1] / "resultados"), indent=2, ensure_ascii=False))

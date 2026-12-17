"""Buscador de preguntas frecuentes con TF-IDF y similitud coseno (NLP clasico, SIN modelos de lenguaje).
Genera datos/indice.json que usa la pagina web (misma tokenizacion en JavaScript)."""
import json, math, re, unicodedata
from pathlib import Path

PARADA = set("a al algo como con cual cuales cuanto de del el ella en es esta este la las lo los me mi mis o para por que se si su sus un una y yo hago puedo quiero tengo".split())

def tokenizar(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return [w for w in re.split(r"[^a-z0-9]+", t) if w and w not in PARADA]

def construir(faq):
    docs = [tokenizar(f["pregunta"] + " " + f["respuesta"]) for f in faq]
    n = len(docs); df = {}
    for d in docs:
        for w in set(d): df[w] = df.get(w, 0) + 1
    idf = {w: math.log((1 + n) / (1 + c)) + 1 for w, c in df.items()}
    def vec(tokens):
        tf = {}
        for w in tokens:
            if w in idf: tf[w] = tf.get(w, 0) + 1
        v = {w: c * idf[w] for w, c in tf.items()}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norma for w, x in v.items()}
    return {"idf": idf, "vectores": [vec(d) for d in docs], "faq": faq}, vec

def buscar(indice, vec, consulta, umbral=0.12, k=3):
    q = vec(tokenizar(consulta))
    pts = [(sum(x * dv.get(w, 0) for w, x in q.items()), i) for i, dv in enumerate(indice["vectores"])]
    pts = sorted(pts, reverse=True)[:k]
    return [(round(s, 3), indice["faq"][i]) for s, i in pts if s >= umbral]

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    idx, _ = construir(json.load(open(raiz / "datos" / "faq.json", encoding="utf-8")))
    json.dump({"idf": {w: round(v, 4) for w, v in idx["idf"].items()},
               "vectores": [{w: round(x, 4) for w, x in v.items()} for v in idx["vectores"]], "faq": idx["faq"]},
              open(raiz / "datos" / "indice.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("indice generado")

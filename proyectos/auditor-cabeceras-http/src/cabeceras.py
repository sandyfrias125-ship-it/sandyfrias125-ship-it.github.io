"""Auditor de cabeceras de seguridad HTTP. Solo hace una peticion GET normal: usalo en sitios propios o con permiso."""
import sys, urllib.request

REGLAS = [  # (cabecera, peso, por que importa)
    ("strict-transport-security", 25, "HSTS: obliga a usar HTTPS y frena ataques de degradacion"),
    ("content-security-policy", 25, "CSP: limita de donde se cargan scripts y reduce el impacto de XSS"),
    ("x-content-type-options", 15, "Evita que el navegador adivine el tipo de archivo (MIME sniffing)"),
    ("x-frame-options", 10, "Protege contra clickjacking (o usa frame-ancestors en CSP)"),
    ("referrer-policy", 10, "Controla cuanta informacion de la URL se envia a otros sitios"),
    ("permissions-policy", 5, "Restringe funciones del navegador (camara, ubicacion, etc.)"),
]
FUGAS = ["server", "x-powered-by"]   # revelan tecnologia y version

def evaluar(cab):
    c = {k.lower(): v for k, v in cab.items()}
    hallazgos, puntos = [], 0
    for nombre, peso, porque in REGLAS:
        if nombre == "x-frame-options" and "frame-ancestors" in c.get("content-security-policy", ""):
            puntos += peso; continue
        if nombre in c: puntos += peso
        else: hallazgos.append(("FALTA", nombre, porque))
    hsts = c.get("strict-transport-security", "")
    if hsts:
        try:
            edad = int(next(p.split("=")[1] for p in hsts.replace(" ", "").split(";") if p.lower().startswith("max-age=")))
            if edad < 15552000: puntos -= 5; hallazgos.append(("DEBIL", "strict-transport-security", f"max-age={edad} es menor a 180 dias"))
        except (StopIteration, ValueError): hallazgos.append(("DEBIL", "strict-transport-security", "max-age no valido"))
    csp = c.get("content-security-policy", "")
    if "unsafe-inline" in csp or "unsafe-eval" in csp:
        puntos -= 10; hallazgos.append(("DEBIL", "content-security-policy", "usa unsafe-inline/unsafe-eval: anula gran parte de la proteccion"))
    for f in FUGAS:
        if f in c and any(ch.isdigit() for ch in c[f]): hallazgos.append(("FUGA", f, f"revela version: {c[f]}"))
    puntos = max(0, min(100, puntos))
    nota = "A" if puntos >= 90 else "B" if puntos >= 75 else "C" if puntos >= 55 else "D" if puntos >= 35 else "F"
    return {"puntos": puntos, "nota": nota, "hallazgos": hallazgos}

def obtener(url):
    req = urllib.request.Request(url, headers={"User-Agent": "auditor-cabeceras/1.0 (aprendizaje)"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return dict(r.headers.items())

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("uso: python src/cabeceras.py https://tu-sitio.com")
    r = evaluar(obtener(sys.argv[1]))
    print(f"Nota {r['nota']} ({r['puntos']}/100)")
    for t, n, m in r["hallazgos"]: print(f"  [{t}] {n}: {m}")

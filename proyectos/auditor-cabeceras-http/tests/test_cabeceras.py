import sys, pathlib, threading, http.server
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from cabeceras import evaluar, obtener

BUENAS = {"Strict-Transport-Security": "max-age=31536000; includeSubDomains", "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
          "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Permissions-Policy": "geolocation=()"}

def test_sitio_bien_configurado():
    r = evaluar(BUENAS); assert r["nota"] == "A" and r["hallazgos"] == []
def test_sin_cabeceras():
    r = evaluar({}); assert r["nota"] == "F" and len(r["hallazgos"]) == 6
def test_hsts_debil():
    b = dict(BUENAS, **{"Strict-Transport-Security": "max-age=100"}); assert any(h[0] == "DEBIL" for h in evaluar(b)["hallazgos"])
def test_csp_unsafe_inline_penaliza():
    b = dict(BUENAS, **{"Content-Security-Policy": "script-src 'unsafe-inline'; frame-ancestors 'none'"}); assert evaluar(b)["puntos"] < evaluar(BUENAS)["puntos"]
def test_fuga_de_version():
    assert ("FUGA", "server", "revela version: Apache/2.4.1") in evaluar(dict(BUENAS, Server="Apache/2.4.1"))["hallazgos"]
def test_contra_servidor_local():
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(200); s.send_header("X-Content-Type-Options", "nosniff"); s.end_headers()
        def log_message(s, *a): pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    r = evaluar(obtener(f"http://127.0.0.1:{srv.server_port}/")); srv.shutdown()
    assert r["puntos"] == 15 and len(r["hallazgos"]) == 6  # 5 faltantes + fuga de version del Server de Python

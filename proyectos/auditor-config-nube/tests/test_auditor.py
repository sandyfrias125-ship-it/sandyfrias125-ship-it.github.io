import sys, json, pathlib; R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "src"))
from auditor import auditar, resumen

def reglas(inv): return {x["regla"] for x in auditar(inv)}
def test_bucket_publico_y_sin_cifrar():
    assert {"ALM-01", "ALM-02", "ALM-03"} <= reglas({"almacenamiento": [{"nombre": "b", "acceso_publico": True}]})
def test_bucket_seguro_sin_hallazgos():
    assert auditar({"almacenamiento": [{"nombre": "b", "acceso_publico": False, "cifrado": True, "versionado": True}]}) == []
def test_ssh_abierto_es_critico():
    h = auditar({"grupos_seguridad": [{"nombre": "g", "reglas_entrada": [{"puerto": 22, "origen": "0.0.0.0/0"}]}]})
    assert h[0]["regla"] == "RED-01" and h[0]["severidad"] == "CRITICA"
def test_web_publica_es_normal():
    assert auditar({"grupos_seguridad": [{"nombre": "g", "reglas_entrada": [{"puerto": 443, "origen": "0.0.0.0/0"}]}]}) == []
def test_origen_interno_no_alerta():
    assert auditar({"grupos_seguridad": [{"nombre": "g", "reglas_entrada": [{"puerto": 5432, "origen": "10.0.0.0/16"}]}]}) == []
def test_iam_sin_mfa_y_admin():
    assert {"IAM-01", "IAM-02", "IAM-03"} <= reglas({"usuarios": [{"nombre": "u", "consola": True, "mfa": False, "politica_admin_total": True, "clave_acceso_dias": 120}]})
def test_ejemplo_completo():
    r = resumen(auditar(json.load(open(R / "datos" / "inventario_ejemplo.json"))))
    assert r == {"CRITICA": 3, "ALTA": 5, "MEDIA": 4}, r

import sys, json, pathlib; R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "src"))
from buscador import tokenizar, construir, buscar
FAQ = json.load(open(R / "datos" / "faq.json", encoding="utf-8")); IDX, VEC = construir(FAQ)
def top(q):
    r = buscar(IDX, VEC, q); return r[0][1]["id"] if r else None

def test_tokeniza_sin_acentos_ni_vacias(): assert tokenizar("¿Cómo cambio mi contraseña?") == ["cambio", "contrasena"]
def test_perdi_tarjeta(): assert top("perdí mi tarjeta de débito") == 2
def test_contrasena(): assert top("quiero cambiar la contraseña") == 3
def test_correo_falso_phishing(): assert top("me llegó un correo falso que dice ser del banco") == 7
def test_dos_pasos(): assert top("activar verificacion en dos pasos") == 9
def test_prestamo(): assert top("necesito un préstamo personal") == 5
def test_fuera_de_tema_no_responde(): assert top("receta de pizza napolitana") is None
def test_vacia(): assert buscar(IDX, VEC, "") == []

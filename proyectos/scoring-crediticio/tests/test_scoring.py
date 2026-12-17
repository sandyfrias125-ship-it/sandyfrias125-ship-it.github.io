import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from scoring import ks, psi, generar

def test_ks_separacion_perfecta():
    assert ks([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0
def test_ks_sin_poder():
    r = np.random.default_rng(1); assert ks(r.integers(0, 2, 5000), r.random(5000)) < 0.06
def test_psi_igual_es_cero():
    x = np.random.default_rng(2).random(5000); assert psi(x, x) < 1e-9
def test_psi_detecta_cambio():
    r = np.random.default_rng(3); assert psi(r.random(5000), r.random(5000) ** 3) > 0.25
def test_datos_reproducibles():
    assert generar(500).equals(generar(500))
def test_tasa_razonable():
    t = generar(5000).incumplimiento.mean(); assert 0.03 < t < 0.4

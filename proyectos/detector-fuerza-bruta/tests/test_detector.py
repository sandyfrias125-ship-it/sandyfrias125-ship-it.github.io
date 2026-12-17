import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from detector import detectar, parsear, reporte  # noqa: E402


def linea(seg, ip, ok=False, usuario="root"):
    res = "Accepted" if ok else "Failed"
    return f"2026-12-01T10:00:{seg:02d} sshd {res} password for {usuario} from {ip}"


def test_parsea_y_ignora_basura():
    ev = parsear([linea(1, "10.0.0.1"), "linea rara", "", "2026-99-99T99:99:99 sshd Failed password for x from 1.1.1.1"])
    assert len(ev) == 1 and ev[0].ip == "10.0.0.1" and not ev[0].exito


def test_detecta_rafaga_de_fallos():
    ev = parsear([linea(s, "10.0.0.5") for s in range(0, 10)])
    a = detectar(ev, umbral=5, ventana=60)
    assert len(a) == 1 and a[0].ip == "10.0.0.5" and a[0].fallos_en_ventana == 10


def test_fallos_espaciados_no_alertan():
    lineas = [f"2026-12-01T10:{m:02d}:00 sshd Failed password for root from 10.0.0.9" for m in range(0, 10)]
    assert detectar(parsear(lineas), umbral=5, ventana=60) == []


def test_exito_despues_de_la_rafaga_es_posible_compromiso():
    ev = parsear([linea(s, "10.0.0.7") for s in range(0, 6)] + [linea(30, "10.0.0.7", ok=True)])
    assert detectar(ev, umbral=5, ventana=60)[0].posible_compromiso is True


def test_exito_antes_de_la_rafaga_no_es_compromiso():
    ev = parsear([linea(0, "10.0.0.7", ok=True)] + [linea(s, "10.0.0.7") for s in range(10, 16)])
    assert detectar(ev, umbral=5, ventana=60)[0].posible_compromiso is False


def test_ips_distintas_no_se_mezclan():
    ev = parsear([linea(s, "10.0.0.1") for s in range(0, 3)] + [linea(s, "10.0.0.2") for s in range(3, 6)])
    assert detectar(ev, umbral=5, ventana=60) == []


def test_los_comprometidos_van_primero_en_el_reporte():
    ev = parsear([linea(s, "10.0.0.1") for s in range(0, 9)]
                 + [linea(s, "10.0.0.2") for s in range(0, 5)] + [linea(50, "10.0.0.2", ok=True)])
    assert detectar(ev)[0].ip == "10.0.0.2"
    assert "POSIBLE COMPROMISO" in reporte(detectar(ev))


def test_parametros_invalidos():
    with pytest.raises(ValueError):
        detectar([], umbral=0)

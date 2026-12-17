import sys
from pathlib import Path
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from validador import Regla, validar  # noqa: E402


def df(**cols):
    return pd.DataFrame(cols, dtype=str)


def test_fila_correcta_es_valida():
    r = validar(df(id=["1"], monto=["10.5"]), [Regla("id", obligatorio=True), Regla("monto", minimo=0.01)])
    assert (r.total, r.validas, r.rechazadas) == (1, 1, 0)


def test_detecta_vacios_y_espacios():
    r = validar(df(id=["1", "", "  ", None]), [Regla("id", obligatorio=True)])
    assert r.rechazadas == 3 and r.por_motivo == {"id: vacio": 3}


def test_detecta_duplicados_pero_deja_la_primera():
    r = validar(df(id=["a", "b", "a", "a"]), [Regla("id", unico=True)])
    assert r.rechazadas == 2 and r.validas == 2


def test_rango_y_no_numerico():
    r = validar(df(monto=["5", "-1", "abc", "2000000"]), [Regla("monto", minimo=0.01, maximo=1_000_000)])
    assert r.rechazadas == 3
    assert "monto: no numerico" in r.por_motivo


def test_valores_permitidos():
    r = validar(df(tipo=["retiro", "pago"]), [Regla("tipo", permitidos=["retiro", "deposito"])])
    assert r.rechazadas == 1


def test_fechas_invalidas():
    r = validar(df(fecha=["2026-12-01", "2026-13-45", "01/12/2026"]), [Regla("fecha", formato_fecha="%Y-%m-%d")])
    assert r.rechazadas == 2


def test_una_fila_con_varios_errores_cuenta_una_vez_pero_suma_motivos():
    r = validar(df(id=[""], monto=["-5"]), [Regla("id", obligatorio=True), Regla("monto", minimo=0)])
    assert r.rechazadas == 1 and len(r.por_motivo) == 2
    assert "; " in r.filas_rechazadas["motivos"].iloc[0]


def test_columna_inexistente_lanza_error_claro():
    with pytest.raises(KeyError):
        validar(df(id=["1"]), [Regla("monto")])

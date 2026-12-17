"""Validador de calidad de datos para archivos CSV (estilo reporteria regulatoria).

Aplica reglas simples y declarativas (obligatorio, unico, rango, valores permitidos, formato de
fecha) y produce un reporte con el numero de filas validas, rechazadas y el motivo.
"""
from __future__ import annotations
import json
import sys
from dataclasses import dataclass, field
import pandas as pd


@dataclass
class Regla:
    columna: str
    obligatorio: bool = False
    unico: bool = False
    minimo: float | None = None
    maximo: float | None = None
    permitidos: list[str] | None = None
    formato_fecha: str | None = None


@dataclass
class Resultado:
    total: int
    validas: int
    rechazadas: int
    por_motivo: dict[str, int] = field(default_factory=dict)
    filas_rechazadas: pd.DataFrame | None = None

    def resumen(self) -> dict:
        return {"total": self.total, "validas": self.validas,
                "rechazadas": self.rechazadas, "por_motivo": self.por_motivo}


def validar(df: pd.DataFrame, reglas: list[Regla]) -> Resultado:
    """Devuelve el resultado de validar df. Una fila puede incumplir varias reglas."""
    motivos = pd.Series([[] for _ in range(len(df))], index=df.index, dtype=object)

    def marcar(mascara: pd.Series, texto: str) -> None:
        for i in df.index[mascara.fillna(False)]:
            motivos[i].append(texto)

    for r in reglas:
        if r.columna not in df.columns:
            raise KeyError(f"Falta la columna requerida: {r.columna}")
        col = df[r.columna]
        vacio = col.isna() | (col.astype(str).str.strip() == "")
        if r.obligatorio:
            marcar(vacio, f"{r.columna}: vacio")
        if r.unico:
            marcar(col.duplicated(keep="first") & ~vacio, f"{r.columna}: duplicado")
        if r.minimo is not None or r.maximo is not None:
            num = pd.to_numeric(col, errors="coerce")
            marcar(num.isna() & ~vacio, f"{r.columna}: no numerico")
            if r.minimo is not None:
                marcar(num < r.minimo, f"{r.columna}: menor que {r.minimo}")
            if r.maximo is not None:
                marcar(num > r.maximo, f"{r.columna}: mayor que {r.maximo}")
        if r.permitidos is not None:
            marcar(~col.isin(r.permitidos) & ~vacio, f"{r.columna}: valor no permitido")
        if r.formato_fecha:
            fecha = pd.to_datetime(col, format=r.formato_fecha, errors="coerce")
            marcar(fecha.isna() & ~vacio, f"{r.columna}: fecha invalida")

    malas = motivos.map(len) > 0
    conteo: dict[str, int] = {}
    for lista in motivos[malas]:
        for m in lista:
            conteo[m] = conteo.get(m, 0) + 1
    rech = df[malas].copy()
    rech["motivos"] = motivos[malas].map("; ".join)
    return Resultado(len(df), int((~malas).sum()), int(malas.sum()),
                     dict(sorted(conteo.items(), key=lambda x: -x[1])), rech)


REGLAS_TRANSACCIONES = [
    Regla("id", obligatorio=True, unico=True),
    Regla("cuenta", obligatorio=True),
    Regla("monto", obligatorio=True, minimo=0.01, maximo=1_000_000),
    Regla("tipo", obligatorio=True, permitidos=["deposito", "retiro", "transferencia"]),
    Regla("fecha", obligatorio=True, formato_fecha="%Y-%m-%d"),
]

if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "datos/transacciones_ejemplo.csv"
    res = validar(pd.read_csv(ruta, dtype=str), REGLAS_TRANSACCIONES)
    print(json.dumps(res.resumen(), indent=2, ensure_ascii=False))

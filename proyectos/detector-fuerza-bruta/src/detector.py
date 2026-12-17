"""Detector de intentos de fuerza bruta en registros de autenticacion (estilo SSH).

Lee lineas como:
  2026-12-01T10:00:05 sshd Failed password for root from 10.0.0.5
  2026-12-01T10:03:10 sshd Accepted password for root from 10.0.0.5

Reglas:
  1. Una IP con >= UMBRAL fallos dentro de una ventana de VENTANA segundos es sospechosa.
  2. Si esa misma IP tiene un inicio de sesion exitoso despues, se marca como POSIBLE COMPROMISO.
Solo usa la libreria estandar de Python.
"""
from __future__ import annotations
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

PATRON = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s+\S+\s+"
    r"(?P<resultado>Failed|Accepted) password for (?P<usuario>\S+) from (?P<ip>\d{1,3}(?:\.\d{1,3}){3})")


@dataclass(frozen=True)
class Evento:
    momento: datetime
    exito: bool
    usuario: str
    ip: str


@dataclass
class Alerta:
    ip: str
    fallos_en_ventana: int
    primer_fallo: datetime
    posible_compromiso: bool


def parsear(lineas) -> list[Evento]:
    """Convierte lineas de texto en eventos. Las lineas que no encajan se ignoran."""
    eventos = []
    for linea in lineas:
        m = PATRON.match(linea.strip())
        if not m:
            continue
        try:
            momento = datetime.fromisoformat(m["ts"])
        except ValueError:
            continue
        eventos.append(Evento(momento, m["resultado"] == "Accepted", m["usuario"], m["ip"]))
    return sorted(eventos, key=lambda e: e.momento)


def detectar(eventos: list[Evento], umbral: int = 5, ventana: int = 60) -> list[Alerta]:
    if umbral < 1 or ventana < 1:
        raise ValueError("umbral y ventana deben ser positivos")
    por_ip = defaultdict(list)
    for e in eventos:
        por_ip[e.ip].append(e)
    alertas = []
    delta = timedelta(seconds=ventana)
    for ip, evs in por_ip.items():
        fallos = [e.momento for e in evs if not e.exito]
        mejor, inicio_mejor, j = 0, None, 0
        for i, t in enumerate(fallos):                      # ventana deslizante
            while t - fallos[j] > delta:
                j += 1
            if i - j + 1 > mejor:
                mejor, inicio_mejor = i - j + 1, fallos[j]
        if mejor >= umbral:
            ultimo = max(f for f in fallos if f <= inicio_mejor + delta)
            compromiso = any(e.exito and e.momento > ultimo for e in evs)
            alertas.append(Alerta(ip, mejor, inicio_mejor, compromiso))
    return sorted(alertas, key=lambda a: (-a.posible_compromiso, -a.fallos_en_ventana))


def reporte(alertas: list[Alerta]) -> str:
    if not alertas:
        return "Sin actividad sospechosa."
    out = []
    for a in alertas:
        marca = "POSIBLE COMPROMISO" if a.posible_compromiso else "sospechosa"
        out.append(f"{a.ip:<15} {a.fallos_en_ventana:>3} fallos desde {a.primer_fallo:%H:%M:%S}  [{marca}]")
    return "\n".join(out)


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "datos/auth_ejemplo.log"
    with open(ruta, encoding="utf-8") as f:
        print(reporte(detectar(parsear(f))))

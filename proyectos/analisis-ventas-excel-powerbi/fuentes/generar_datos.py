"""Genera datos SINTETICOS de ventas y CRM para el proyecto de analisis en Excel y Power BI.
Ningun dato representa personas ni empresas reales. Semilla fija: mismo resultado siempre."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
SALIDA = Path(__file__).resolve().parents[1] / "datos"

# ---- Clientes (CRM)
n_cli = 500
segmentos = rng.choice(["Individual", "Pequeña empresa", "Mediana empresa", "Corporativo"], n_cli, p=[.35, .35, .2, .1])
ciudades = rng.choice(["Santo Domingo", "Santiago", "La Vega", "San Cristóbal", "Higüey", "La Romana", "Puerto Plata"],
                      n_cli, p=[.35, .2, .1, .1, .1, .08, .07])
canales = rng.choice(["Referido", "Redes sociales", "Web", "Llamada en frío", "Evento"], n_cli, p=[.25, .3, .25, .1, .1])
alta = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 545, n_cli), unit="D")
clientes = pd.DataFrame({"cliente_id": [f"C{i:04d}" for i in range(1, n_cli + 1)],
                         "nombre": [f"Cliente {i:04d}" for i in range(1, n_cli + 1)],
                         "segmento": segmentos, "ciudad": ciudades, "canal_captacion": canales,
                         "fecha_alta": alta.date})

# ---- Productos
cats = {"Software": [("Licencia básica", 4500, 1200), ("Licencia profesional", 9800, 2600), ("Licencia empresarial", 21000, 6000),
                     ("Módulo de reportes", 6200, 1500), ("Módulo de facturación", 7400, 1900)],
        "Hardware": [("Laptop estándar", 38000, 31000), ("Laptop avanzada", 62000, 51000), ("Impresora multifunción", 14500, 11000),
                     ("Router empresarial", 8200, 5900), ("Monitor 24 pulgadas", 9600, 7000)],
        "Servicios": [("Instalación y configuración", 5200, 2200), ("Migración de datos", 16000, 7500), ("Capacitación (grupo)", 12000, 4800),
                      ("Consultoría (8 horas)", 24000, 9500), ("Auditoría de seguridad", 30000, 12500)],
        "Soporte": [("Plan de soporte mensual", 3500, 1300), ("Plan de soporte anual", 36000, 13000), ("Soporte por incidente", 1800, 700),
                    ("Mantenimiento preventivo", 4200, 1600), ("Monitoreo remoto", 5200, 1900)]}
filas = []
for cat, items in cats.items():
    for nombre, precio, costo in items:
        filas.append((cat, nombre, precio, costo))
productos = pd.DataFrame({"producto_id": [f"P{i:02d}" for i in range(1, len(filas) + 1)],
                          "producto": [f[1] for f in filas], "categoria": [f[0] for f in filas],
                          "precio_lista": [f[2] for f in filas], "costo_unitario": [f[3] for f in filas]})

# ---- Ventas (2026): tendencia creciente, pico en diciembre, corporativos compran mas
n_v = 6000
dias = pd.date_range("2026-01-01", "2026-12-15")
peso_dia = np.linspace(1.0, 1.6, len(dias)) * np.where(dias.month == 12, 1.35, 1.0) * np.where(dias.dayofweek >= 5, .35, 1.0)
fechas = rng.choice(dias, n_v, p=peso_dia / peso_dia.sum())
peso_cli = clientes["segmento"].map({"Individual": 1, "Pequeña empresa": 2.2, "Mediana empresa": 4, "Corporativo": 8}).to_numpy(float)
cli_v = rng.choice(clientes["cliente_id"], n_v, p=peso_cli / peso_cli.sum())
seg_v = clientes.set_index("cliente_id").loc[cli_v, "segmento"].to_numpy()
peso_prod = np.where(productos["categoria"] == "Soporte", 2.0, np.where(productos["categoria"] == "Hardware", 1.0, 1.3))
prod_v = rng.choice(productos["producto_id"], n_v, p=peso_prod / peso_prod.sum())
cant = np.where(np.isin(seg_v, ["Corporativo", "Mediana empresa"]), rng.integers(1, 9, n_v), rng.integers(1, 4, n_v))
desc = np.where(seg_v == "Corporativo", rng.choice([0, .05, .1, .15], n_v, p=[.2, .3, .3, .2]),
                rng.choice([0, .05, .1], n_v, p=[.6, .3, .1]))
ventas = pd.DataFrame({"venta_id": [f"V{i:05d}" for i in range(1, n_v + 1)], "fecha": pd.to_datetime(fechas).date,
                       "cliente_id": cli_v, "producto_id": prod_v, "cantidad": cant, "descuento": desc})
ventas = ventas.sort_values(["fecha", "venta_id"]).reset_index(drop=True)
ventas["venta_id"] = [f"V{i:05d}" for i in range(1, len(ventas) + 1)]

# ---- Oportunidades del CRM
n_o = 400
etapas = rng.choice(["Prospecto", "Calificado", "Propuesta", "Negociación", "Ganada", "Perdida"], n_o, p=[.15, .15, .15, .1, .25, .2])
valor = np.round(rng.lognormal(10.6, .8, n_o) / 100) * 100
crea = pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 340, n_o), unit="D")
oport = pd.DataFrame({"oportunidad_id": [f"O{i:04d}" for i in range(1, n_o + 1)],
                      "cliente_id": rng.choice(clientes["cliente_id"], n_o), "etapa": etapas,
                      "valor_estimado": valor.astype(int), "fecha_creacion": crea.date})

SALIDA.mkdir(exist_ok=True)
for nombre, d in {"clientes": clientes, "productos": productos, "ventas": ventas, "oportunidades": oport}.items():
    d.to_csv(SALIDA / f"{nombre}.csv", index=False, encoding="utf-8")
    print(nombre, d.shape)

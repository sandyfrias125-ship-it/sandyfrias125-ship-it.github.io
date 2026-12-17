"""Genera las graficas PNG del proyecto a partir de los CSV (para la web y el README)."""
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[1]; D = R / "datos"; O = R / "graficos"; O.mkdir(exist_ok=True)
v = pd.read_csv(D/"ventas.csv", parse_dates=["fecha"]); p = pd.read_csv(D/"productos.csv"); c = pd.read_csv(D/"clientes.csv")
m = v.merge(p, on="producto_id").merge(c, on="cliente_id")
m["importe"] = m.cantidad*m.precio_lista*(1-m.descuento)
AZ, GR = "#1F5FBF", "#52606D"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
fmt = lambda x, _: f"{x/1e6:,.0f} M".replace(",", ".")
mes = m.groupby(m.fecha.dt.month).importe.sum()
fig, ax = plt.subplots(figsize=(8, 4), dpi=130)
ax.bar(range(1, 13), mes.values, color=AZ)
ax.bar(12, mes.values[-1], color="#9DB9E3")
ax.set_xticks(range(1, 13)); ax.set_xticklabels(["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic*"])
ax.yaxis.set_major_formatter(plt.FuncFormatter(fmt)); ax.set_ylabel("Ventas (RD$ millones)", color=GR)
ax.set_title("Ventas por mes, 2026 (datos sintéticos)", loc="left", fontweight="bold")
fig.text(0.01, 0.01, "*Diciembre llega solo hasta el día 15.", fontsize=8, color=GR)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(O/"ventas_por_mes.png"); plt.close()
cat = m.groupby("categoria").importe.sum().sort_values()
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=130)
ax.barh(cat.index, cat.values, color=AZ)
for i, x in enumerate(cat.values): ax.text(x, i, f"  {x/1e6:,.1f} M".replace(",", "."), va="center", fontsize=9)
ax.xaxis.set_major_formatter(plt.FuncFormatter(fmt)); ax.set_xlim(0, cat.max()*1.18)
ax.set_title("Ventas por categoría (RD$ millones)", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig(O/"ventas_por_categoria.png"); plt.close()
print("ok")

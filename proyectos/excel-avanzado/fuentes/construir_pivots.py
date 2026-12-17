"""Libro con TABLAS DINAMICAS reales (creadas con LibreOffice UNO) sobre las ventas sinteticas del proyecto de CRM."""
import pandas as pd, uno
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from pivot_uno import *

D = "/home/user/ventas-proyecto/datos/"
v = pd.read_csv(D+"ventas.csv", parse_dates=["fecha"]); p = pd.read_csv(D+"productos.csv"); c = pd.read_csv(D+"clientes.csv")
m = v.merge(p, on="producto_id").merge(c, on="cliente_id")
m["importe"] = (m.cantidad*m.precio_lista*(1-m.descuento)).round(2); m["margen"] = (m.importe - m.cantidad*m.costo_unitario).round(2)
m["mes"] = m.fecha.dt.strftime("%Y-%m")
cols = ["venta_id", "fecha", "mes", "cliente_id", "segmento", "canal_captacion", "categoria", "producto", "cantidad", "importe", "margen"]
m = m[cols].rename(columns={"canal_captacion": "canal"})
m.to_csv("pivots_datos_control.csv", index=False)

F = "Arial"
wb = Workbook(); ws = wb.active; ws.title = "Datos"
ws.append(list(m.columns))
for t in m.itertuples(index=False): ws.append([t.venta_id, t.fecha.to_pydatetime(), t.mes, t.cliente_id, t.segmento, t.canal, t.categoria, t.producto, int(t.cantidad), float(t.importe), float(t.margen)])
n = len(m) + 1
for row in ws.iter_rows(min_row=1, max_row=n):
    for cc in row: cc.font = Font(name=F, size=10, bold=(cc.row == 1), color=("FFFFFF" if cc.row == 1 else "000000"))
    if row[0].row > 1: row[1].number_format = "dd/mm/yyyy"; row[9].number_format = "#,##0.00"; row[10].number_format = "#,##0.00"
for cc in ws[1]: cc.fill = PatternFill("solid", fgColor="0B2A4A")
t = Table(displayName="tblDatos", ref=f"A1:K{n}"); t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
ws.freeze_panes = "A2"
for col, w in zip("ABCDEFGHIJK", [10, 12, 9, 11, 17, 16, 12, 28, 9, 14, 14]): ws.column_dimensions[col].width = w
pv_ = wb.create_sheet("Pivots"); pv_.sheet_view.showGridLines = False
titulos = {"A1": ("Tablas dinámicas reales sobre la hoja Datos (6.000 ventas sintéticas de 2026). Clic derecho > Actualizar para refrescar.", 12, True),
           "A3": ("1. Ventas por categoría y segmento (RD$)", 11, True), "H3": ("2. Ventas y margen por mes", 11, True),
           "A15": ("3. Resultado por canal de captación", 11, True), "H24": ("4. Ventas por segmento y categoría (con margen)", 11, True)}
for k, (txt, sz, b) in titulos.items(): pv_[k] = txt; pv_[k].font = Font(name=F, size=sz, bold=b, color="0B2A4A")
lm = wb.create_sheet("Leeme", 0)
for i, x in enumerate(["Tablas dinámicas de ventas (Excel)", "Datos 100 % sintéticos. Las 4 tablas de la hoja Pivots son tablas dinámicas reales (no fórmulas): se pueden arrastrar campos y actualizar.",
    "", "CÓMO SE HIZO: la hoja Datos se generó con pandas; las tablas dinámicas se crearon por programa con LibreOffice y se guardaron como .xlsx.",
    "LÍMITES: no incluye segmentadores (slicers), gráficos dinámicos ni modelo de datos; se verificó con LibreOffice y con pandas, no se abrió en Microsoft Excel.",
    "Para agregar segmentadores en Excel: clic en la tabla dinámica > Analizar > Insertar segmentación de datos."], 1):
    lm[f"A{i}"] = x; lm[f"A{i}"].font = Font(name=F, size=16 if i == 1 else 10, bold=(i == 1)); lm[f"A{i}"].alignment = Alignment(wrap_text=True)
lm.column_dimensions["A"].width = 130
wb.save("_base_pivots.xlsx")

proc, ctx = conectar(2003)
try:
    desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desk.loadComponentFromURL(uno.systemPathToFileUrl("/home/user/excel-avanzado/_base_pivots.xlsx"), "_blank", 0, (pv("Hidden", True),))
    R = f"A1:K{n}"
    pivote(doc, "Datos", R, "Pivots", "A4", "Pivot_Categoria_Segmento", ["categoria"], ["segmento"], [("importe", SUM)])
    pivote(doc, "Datos", R, "Pivots", "H4", "Pivot_Mes", ["mes"], [], [("importe", SUM), ("margen", SUM)])
    pivote(doc, "Datos", R, "Pivots", "A16", "Pivot_Canal", ["canal"], [], [("importe", SUM), ("margen", SUM), ("venta_id", COUNT)])
    pivote(doc, "Datos", R, "Pivots", "H25", "Pivot_Segmento_Categoria", ["segmento", "categoria"], [], [("importe", SUM), ("margen", SUM)])
    guardar(doc, "Tablas_Dinamicas_Ventas.xlsx"); doc.close(True)
finally:
    proc.terminate()
print("ok")

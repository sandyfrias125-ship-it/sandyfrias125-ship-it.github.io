"""Construye el libro de Excel del proyecto (formulas reales, tablas y graficos)."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parents[1]
D = RAIZ / "datos"
cli = pd.read_csv(D / "clientes.csv"); pro = pd.read_csv(D / "productos.csv")
ven = pd.read_csv(D / "ventas.csv", parse_dates=["fecha"]); opo = pd.read_csv(D / "oportunidades.csv")

F = "Arial"
f_norm = Font(name=F, size=10); f_bold = Font(name=F, size=10, bold=True)
f_in = Font(name=F, size=10, color="0000FF")                      # entradas (datos)
f_head = Font(name=F, size=10, bold=True, color="FFFFFF")
f_title = Font(name=F, size=16, bold=True, color="0B2A4A")
f_sub = Font(name=F, size=11, bold=True, color="0B2A4A")
fill_head = PatternFill("solid", fgColor="0B2A4A")
fill_kpi = PatternFill("solid", fgColor="E6F0FD")
fill_note = PatternFill("solid", fgColor="FFF8DC")
borde = Border(bottom=Side(style="thin", color="DBE4EE"))
MONEDA = '"RD$"#,##0;("RD$"#,##0);"-"'
PCT = "0.0%"; FECHA = "dd/mm/yyyy"; MES = "mmm yyyy"

wb = Workbook()

def tabla(ws, df, nombre, inputs=True, fechas=(), enteros=()):
    ws.append(list(df.columns))
    for fila in df.itertuples(index=False):
        ws.append(list(fila))
    n = len(df) + 1
    for c in ws[1]:
        c.font, c.fill = f_head, fill_head
    for r in ws.iter_rows(min_row=2, max_row=n):
        for c in r:
            c.font = f_in if inputs else f_norm
    ref = f"A1:{ws.cell(1, len(df.columns)).column_letter}{n}"
    t = Table(displayName=nombre, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.freeze_panes = "A2"
    return n

# ---------------- hojas de datos ----------------
ws_v = wb.active; ws_v.title = "Ventas"
ven_in = ven[["venta_id", "fecha", "cliente_id", "producto_id", "cantidad", "descuento"]].copy()
ven_in["fecha"] = ven_in["fecha"].dt.to_pydatetime()
n_v = len(ven_in) + 1                                           # ultima fila de ventas
heads_calc = ["segmento", "canal", "categoria", "precio_lista", "costo_unitario", "importe", "margen", "mes"]
ws_v.append(list(ven_in.columns) + heads_calc)
for r, fila in enumerate(ven_in.itertuples(index=False), start=2):
    ws_v.append(list(fila) + [
        f"=INDEX(Clientes!$C$2:$C$501,MATCH(C{r},Clientes!$A$2:$A$501,0))",
        f"=INDEX(Clientes!$E$2:$E$501,MATCH(C{r},Clientes!$A$2:$A$501,0))",
        f"=VLOOKUP(D{r},Productos!$A$2:$E$21,3,FALSE)",
        f"=VLOOKUP(D{r},Productos!$A$2:$E$21,4,FALSE)",
        f"=VLOOKUP(D{r},Productos!$A$2:$E$21,5,FALSE)",
        f"=E{r}*J{r}*(1-F{r})",
        f"=L{r}-E{r}*K{r}",
        f"=DATE(YEAR(B{r}),MONTH(B{r}),1)"])
for c in ws_v[1]:
    c.font, c.fill = f_head, fill_head
for r in ws_v.iter_rows(min_row=2, max_row=n_v):
    for i, c in enumerate(r):
        c.font = f_in if i < 6 else f_norm
    r[1].number_format = FECHA; r[5].number_format = "0%"
    for i in (9, 10, 11, 12): r[i].number_format = MONEDA
    r[13].number_format = MES
t = Table(displayName="tblVentas", ref=f"A1:N{n_v}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws_v.add_table(t)
ws_v.freeze_panes = "A2"
for col, w in zip("ABCDEFGHIJKLMN", [10, 12, 11, 11, 9, 10, 17, 16, 12, 13, 14, 14, 14, 11]):
    ws_v.column_dimensions[col].width = w

ws_c = wb.create_sheet("Clientes"); cli2 = cli.copy(); cli2["fecha_alta"] = pd.to_datetime(cli2["fecha_alta"]).dt.to_pydatetime()
tabla(ws_c, cli2, "tblClientes")
for r in ws_c.iter_rows(min_row=2, min_col=6, max_col=6):
    r[0].number_format = FECHA
for col, w in zip("ABCDEF", [11, 16, 17, 16, 17, 12]): ws_c.column_dimensions[col].width = w

ws_p = wb.create_sheet("Productos"); tabla(ws_p, pro, "tblProductos")
for r in ws_p.iter_rows(min_row=2, min_col=4, max_col=5):
    for c in r: c.number_format = MONEDA
for col, w in zip("ABCDE", [11, 28, 12, 13, 15]): ws_p.column_dimensions[col].width = w

ws_o = wb.create_sheet("Oportunidades"); opo2 = opo.copy(); opo2["fecha_creacion"] = pd.to_datetime(opo2["fecha_creacion"]).dt.to_pydatetime()
tabla(ws_o, opo2, "tblOportunidades")
for r in ws_o.iter_rows(min_row=2):
    r[3].number_format = MONEDA; r[4].number_format = FECHA
for col, w in zip("ABCDE", [14, 11, 14, 15, 15]): ws_o.column_dimensions[col].width = w

# ---------------- Calculos (auxiliar) ----------------
ws_k = wb.create_sheet("Calculos")
ws_k["A1"], ws_k["B1"], ws_k["C1"] = "cliente_id", "nombre", "ventas_del_cliente"
for c in ws_k[1]: c.font, c.fill = f_head, fill_head
for i in range(2, 502):
    ws_k[f"A{i}"] = f"=Clientes!A{i}"; ws_k[f"B{i}"] = f"=Clientes!B{i}"
    ws_k[f"C{i}"] = f"=SUMIFS(Ventas!$L$2:$L${n_v},Ventas!$C$2:$C${n_v},A{i})"
    ws_k[f"C{i}"].number_format = MONEDA
    for col in "ABC": ws_k[f"{col}{i}"].font = f_norm
ws_k["E1"] = "Hoja auxiliar: ventas acumuladas por cliente, usada por el Top 10 de la hoja Resumen."
ws_k["E1"].font = Font(name=F, size=9, italic=True)
for col, w in zip("ABC", [11, 16, 20]): ws_k.column_dimensions[col].width = w

# ---------------- Resumen ----------------
ws = wb.create_sheet("Resumen", 0)
ws.sheet_view.showGridLines = False
ws["B1"] = "Análisis de ventas y clientes (CRM)"; ws["B1"].font = f_title
ws["B2"] = "Datos SINTÉTICOS de 2026. Todas las cifras de esta hoja son fórmulas que se recalculan al cambiar los datos."
ws["B2"].font = Font(name=F, size=9, italic=True, color="52606D")
ws["B3"] = "Fecha de corte de los datos:"; ws["B3"].font = f_bold
ws["D3"] = f"=MAX(Ventas!$B$2:$B${n_v})"; ws["D3"].number_format = FECHA; ws["D3"].font = f_norm

def titulo(celda, texto):
    ws[celda] = texto; ws[celda].font = f_sub

def cab(fila, col0, textos):
    for i, t in enumerate(textos):
        c = ws.cell(fila, col0 + i, t); c.font, c.fill = f_head, fill_head
        c.alignment = Alignment(horizontal="center", wrap_text=True)

# KPIs
titulo("B5", "Indicadores clave")
kpis = [("Ventas totales", f"=SUM(Ventas!$L$2:$L${n_v})", MONEDA),
        ("Margen bruto", f"=SUM(Ventas!$M$2:$M${n_v})", MONEDA),
        ("Margen bruto (%)", "=IFERROR(D7/D6,0)", PCT),
        ("Número de ventas", f"=COUNTA(Ventas!$A$2:$A${n_v})", "#,##0"),
        ("Ticket promedio", "=IFERROR(D6/D9,0)", MONEDA),
        ("Descuento promedio", f"=AVERAGE(Ventas!$F$2:$F${n_v})", PCT),
        ("Clientes con compras", "=SUMPRODUCT(--(Calculos!$C$2:$C$501>0))", "#,##0")]
for i, (n, fml, fmt) in enumerate(kpis):
    r = 6 + i
    ws[f"B{r}"] = n; ws[f"B{r}"].font = f_bold; ws[f"B{r}"].fill = fill_kpi; ws[f"C{r}"].fill = fill_kpi
    ws[f"D{r}"] = fml; ws[f"D{r}"].number_format = fmt; ws[f"D{r}"].font = f_bold; ws[f"D{r}"].fill = fill_kpi

# Mensual
titulo("B15", "Ventas por mes")
cab(16, 2, ["Mes", "Ventas", "Margen", "N.º ventas"])
for m in range(1, 13):
    r = 16 + m
    ws[f"B{r}"] = f"=DATE(2026,{m},1)"; ws[f"B{r}"].number_format = MES
    ws[f"C{r}"] = f"=SUMIFS(Ventas!$L$2:$L${n_v},Ventas!$N$2:$N${n_v},B{r})"
    ws[f"D{r}"] = f"=SUMIFS(Ventas!$M$2:$M${n_v},Ventas!$N$2:$N${n_v},B{r})"
    ws[f"E{r}"] = f"=COUNTIFS(Ventas!$N$2:$N${n_v},B{r})"
    ws[f"C{r}"].number_format = MONEDA; ws[f"D{r}"].number_format = MONEDA; ws[f"E{r}"].number_format = "#,##0"
ws["B29"] = "Total"; ws["C29"] = "=SUM(C17:C28)"; ws["D29"] = "=SUM(D17:D28)"; ws["E29"] = "=SUM(E17:E28)"
for c in "BCDE": ws[f"{c}29"].font = f_bold
ws["C29"].number_format = MONEDA; ws["D29"].number_format = MONEDA; ws["E29"].number_format = "#,##0"
ws["B30"] = "Control: el total mensual debe igualar las ventas totales:"; ws["B30"].font = Font(name=F, size=9, italic=True)
ws["E30"] = '=IF(ROUND(C29-D6,2)=0,"OK","REVISAR")'; ws["E30"].font = f_bold
ws["B31"] = "Nota: diciembre llega solo hasta la fecha de corte, por eso parece menor."; ws["B31"].font = Font(name=F, size=9, italic=True, color="C27A00")

# Categoria
titulo("B33", "Ventas por categoría")
cab(34, 2, ["Categoría", "Ventas", "% del total", "Margen %"])
for i, cat in enumerate(["Hardware", "Servicios", "Soporte", "Software"]):
    r = 35 + i
    ws[f"B{r}"] = cat
    ws[f"C{r}"] = f"=SUMIFS(Ventas!$L$2:$L${n_v},Ventas!$I$2:$I${n_v},B{r})"
    ws[f"D{r}"] = f"=IFERROR(C{r}/$D$6,0)"
    ws[f"E{r}"] = f"=IFERROR(SUMIFS(Ventas!$M$2:$M${n_v},Ventas!$I$2:$I${n_v},B{r})/C{r},0)"
    ws[f"C{r}"].number_format = MONEDA; ws[f"D{r}"].number_format = PCT; ws[f"E{r}"].number_format = PCT

# Segmento
titulo("B41", "Ventas por segmento de cliente")
cab(42, 2, ["Segmento", "Ventas", "% del total", "Clientes"])
for i, s in enumerate(["Corporativo", "Mediana empresa", "Pequeña empresa", "Individual"]):
    r = 43 + i
    ws[f"B{r}"] = s
    ws[f"C{r}"] = f"=SUMIFS(Ventas!$L$2:$L${n_v},Ventas!$G$2:$G${n_v},B{r})"
    ws[f"D{r}"] = f"=IFERROR(C{r}/$D$6,0)"
    ws[f"E{r}"] = f"=COUNTIF(Clientes!$C$2:$C$501,B{r})"
    ws[f"C{r}"].number_format = MONEDA; ws[f"D{r}"].number_format = PCT

# Canal
titulo("B49", "Ventas por canal de captación")
cab(50, 2, ["Canal", "Ventas", "Clientes", "Ventas por cliente"])
for i, ch in enumerate(["Referido", "Redes sociales", "Web", "Llamada en frío", "Evento"]):
    r = 51 + i
    ws[f"B{r}"] = ch
    ws[f"C{r}"] = f"=SUMIFS(Ventas!$L$2:$L${n_v},Ventas!$H$2:$H${n_v},B{r})"
    ws[f"D{r}"] = f"=COUNTIF(Clientes!$E$2:$E$501,B{r})"
    ws[f"E{r}"] = f"=IFERROR(C{r}/D{r},0)"
    ws[f"C{r}"].number_format = MONEDA; ws[f"E{r}"].number_format = MONEDA

# Top 10
titulo("G5", "Top 10 clientes por ventas")
cab(6, 7, ["#", "Cliente", "Ventas"])
for k in range(1, 11):
    r = 6 + k
    ws[f"G{r}"] = k
    ws[f"I{r}"] = f"=LARGE(Calculos!$C$2:$C$501,G{r})"
    ws[f"H{r}"] = f"=INDEX(Calculos!$B$2:$B$501,MATCH(I{r},Calculos!$C$2:$C$501,0))"
    ws[f"I{r}"].number_format = MONEDA
ws.conditional_formatting.add("I7:I16", DataBarRule(start_type="num", start_value=0, end_type="max", color="2F80ED"))

# Pipeline CRM
titulo("G19", "Pipeline del CRM (oportunidades)")
cab(20, 7, ["Etapa", "N.º", "Valor estimado"])
etapas = ["Prospecto", "Calificado", "Propuesta", "Negociación", "Ganada", "Perdida"]
for i, e in enumerate(etapas):
    r = 21 + i
    ws[f"G{r}"] = e
    ws[f"H{r}"] = f"=COUNTIF(Oportunidades!$C$2:$C$401,G{r})"
    ws[f"I{r}"] = f"=SUMIF(Oportunidades!$C$2:$C$401,G{r},Oportunidades!$D$2:$D$401)"
    ws[f"I{r}"].number_format = MONEDA
ws["G28"] = "Tasa de cierre (ganadas / cerradas)"; ws["G28"].font = f_bold
ws["J28"] = "=IFERROR(H25/(H25+H26),0)"; ws["J28"].number_format = PCT; ws["J28"].font = f_bold
ws["G29"] = "Valor del pipeline abierto"; ws["G29"].font = f_bold
ws["J29"] = "=SUM(I21:I24)"; ws["J29"].number_format = MONEDA; ws["J29"].font = f_bold

for r in ws.iter_rows(min_row=5, max_row=60, min_col=2, max_col=10):
    for c in r:
        if c.font == Font() or c.font.name != F: c.font = f_norm
for col, w in zip("ABCDEFGHIJ", [2, 22, 16, 16, 16, 3, 22, 20, 16, 16]): ws.column_dimensions[col].width = w

# Graficos
def marcar(ch, titulo_):
    ch.title = titulo_; ch.title.overlay = False; ch.roundedCorners = False
    if ch.legend is not None: ch.legend.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False

lin = LineChart(); marcar(lin, "Ventas por mes (RD$)"); lin.legend = None
lin.add_data(Reference(ws, min_col=3, min_row=16, max_row=28), titles_from_data=True)
lin.set_categories(Reference(ws, min_col=2, min_row=17, max_row=28)); lin.x_axis.number_format = "mmm"
lin.y_axis.number_format = '#,##0'; lin.height, lin.width = 7.5, 15
ws.add_chart(lin, "L5")
bar = BarChart(); bar.type = "col"; marcar(bar, "Ventas por categoría (RD$)"); bar.legend = None
bar.add_data(Reference(ws, min_col=3, min_row=34, max_row=38), titles_from_data=True)
bar.set_categories(Reference(ws, min_col=2, min_row=35, max_row=38)); bar.y_axis.number_format = '#,##0'
bar.height, bar.width = 7.5, 15; ws.add_chart(bar, "L21")
pip = BarChart(); pip.type = "bar"; marcar(pip, "Oportunidades por etapa (cantidad)"); pip.legend = None
pip.add_data(Reference(ws, min_col=8, min_row=20, max_row=26), titles_from_data=True)
pip.set_categories(Reference(ws, min_col=7, min_row=21, max_row=26)); pip.height, pip.width = 7.5, 15
ws.add_chart(pip, "L37")

# ---------------- BUSCARX (XLOOKUP) y comparacion ----------------
wx = wb.create_sheet("BUSCARX_ejemplos")
wx["A1"] = "BUSCARX (XLOOKUP) frente a BUSCARV (VLOOKUP) e INDICE+COINCIDIR"; wx["A1"].font = f_sub
wx["A2"] = "Escribe un ID de cliente en la celda azul. Las tres columnas deben dar el mismo resultado."; wx["A2"].font = Font(name=F, size=9, italic=True)
wx["A4"] = "ID de cliente (entrada):"; wx["A4"].font = f_bold
wx["B4"] = "C0001"; wx["B4"].font = f_in; wx["B4"].fill = PatternFill("solid", fgColor="FFFF00")
cab_x = ["Dato", "BUSCARX (XLOOKUP)", "BUSCARV (VLOOKUP)", "INDICE + COINCIDIR"]
for i, t in enumerate(cab_x):
    c = wx.cell(6, 1 + i, t); c.font, c.fill = f_head, fill_head
datos_x = [("Segmento", "C", 3), ("Ciudad", "D", 4), ("Canal de captación", "E", 5)]
for j, (nombre, col, idx) in enumerate(datos_x):
    r = 7 + j
    wx[f"A{r}"] = nombre
    wx[f"B{r}"] = f'=_xlfn.XLOOKUP($B$4,Clientes!$A$2:$A$501,Clientes!${col}$2:${col}$501,"No encontrado")'
    wx[f"C{r}"] = f'=IFERROR(VLOOKUP($B$4,Clientes!$A$2:$F$501,{idx},FALSE),"No encontrado")'
    wx[f"D{r}"] = f'=IFERROR(INDEX(Clientes!${col}$2:${col}$501,MATCH($B$4,Clientes!$A$2:$A$501,0)),"No encontrado")'
wx["A11"] = "Nota: BUSCARX/XLOOKUP requiere Excel 2021 o Microsoft 365. Si tu Excel no lo tiene, usa las otras dos columnas."
wx["A11"].font = Font(name=F, size=9, italic=True, color="C27A00")
for r in wx.iter_rows(min_row=7, max_row=9):
    for c in r: c.font = f_norm
for col, w in zip("ABCD", [28, 24, 24, 24]): wx.column_dimensions[col].width = w

# ---------------- Guia ----------------
wg = wb.create_sheet("Guia_tablas_dinamicas")
lineas = [
 ("Guía: tablas dinámicas y Power Query (para hacer en Excel)", f_sub),
 ("Este libro incluye fórmulas, tablas y gráficos. Las tablas dinámicas y las consultas de Power Query se crean desde la interfaz de Excel; aquí están los pasos.", f_norm),
 ("", f_norm),
 ("TABLAS DINÁMICAS (Insertar > Tabla dinámica > Desde tabla o rango: tblVentas)", f_bold),
 ("1. Ventas por mes y categoría: Filas = mes · Columnas = categoria · Valores = Suma de importe.", f_norm),
 ("2. Margen por segmento: Filas = segmento · Valores = Suma de importe y Suma de margen.", f_norm),
 ("3. Top clientes: Filas = cliente_id · Valores = Suma de importe · ordena de mayor a menor y filtra los 10 primeros.", f_norm),
 ("4. Segmentación: agrega segmentaciones de datos (slicers) por segmento y categoria y una escala de tiempo por fecha.", f_norm),
 ("", f_norm),
 ("POWER QUERY (Datos > Obtener datos > Desde texto/CSV)", f_bold),
 ("1. Importa los 4 archivos CSV de la carpeta datos/ del proyecto.", f_norm),
 ("2. En ventas: tipos de dato (fecha, número, porcentaje), quitar duplicados por venta_id, rellenar vacíos.", f_norm),
 ("3. Combina (Merge) ventas con productos y clientes, y agrega las columnas importe y margen. El script M está en power_query/ventas.pq.", f_norm),
 ("4. Cierra y carga. Al actualizar los CSV, Datos > Actualizar todo repite los pasos.", f_norm),
 ("", f_norm),
 ("Cuando hayas creado estas tablas dinámicas y consultas, puedes decir que las sabes hacer: es lo que se pregunta en una entrevista.", f_norm),
]
for i, (t, f) in enumerate(lineas, start=1):
    wg[f"A{i}"] = t; wg[f"A{i}"].font = f; wg[f"A{i}"].alignment = Alignment(wrap_text=True, vertical="top")
wg.column_dimensions["A"].width = 120

# ---------------- Leeme ----------------
wl = wb.create_sheet("Leeme", 0)
wl.sheet_view.showGridLines = False
filas = [
 ("Análisis de ventas y clientes (CRM) · Excel", f_title),
 ("Autor: Sandy Antonio Ferreras Frías · Datos 100 % sintéticos (no representan personas ni empresas reales).", f_norm),
 ("", f_norm),
 ("HOJAS", f_sub),
 ("Resumen: indicadores, ventas por mes/categoría/segmento/canal, Top 10, pipeline del CRM y 3 gráficos (todo con fórmulas).", f_norm),
 ("Ventas, Clientes, Productos, Oportunidades: datos en tablas de Excel (tblVentas, tblClientes, tblProductos, tblOportunidades).", f_norm),
 ("Calculos: hoja auxiliar con las ventas por cliente (alimenta el Top 10).", f_norm),
 ("BUSCARX_ejemplos: BUSCARX (XLOOKUP) comparado con BUSCARV (VLOOKUP) e INDICE+COINCIDIR.", f_norm),
 ("Guia_tablas_dinamicas: pasos para las tablas dinámicas y Power Query.", f_norm),
 ("", f_norm),
 ("CÓMO LEERLO", f_sub),
 ("Texto azul = datos de entrada. Texto negro = fórmulas. Amarillo = celda que puedes cambiar.", f_norm),
 ("En Ventas, las columnas segmento, canal, categoria, precio_lista, costo_unitario, importe, margen y mes son fórmulas (BUSCARV / INDICE+COINCIDIR).", f_norm),
 ("importe = cantidad × precio_lista × (1 − descuento) · margen = importe − cantidad × costo_unitario.", f_norm),
 ("", f_norm),
 ("LIMITACIONES", f_sub),
 ("Los datos son inventados con un generador (fuentes/generar_datos.py), por lo que los hallazgos describen el método, no un negocio real.", f_norm),
 ("Diciembre llega solo hasta el 15. Este libro no contiene tablas dinámicas ni consultas de Power Query (ver la guía).", f_norm),
]
for i, (t, f) in enumerate(filas, start=1):
    wl[f"A{i}"] = t; wl[f"A{i}"].font = f; wl[f"A{i}"].alignment = Alignment(wrap_text=True, vertical="top")
wl.column_dimensions["A"].width = 130

wb.move_sheet("Leeme", offset=-wb.index(wb["Leeme"]))
wb.active = 1
wb.save(RAIZ / "Analisis_Ventas_CRM.xlsx")
print("guardado")

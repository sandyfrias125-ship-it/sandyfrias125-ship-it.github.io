"""Modelo de prestamos: amortizacion (frances/aleman), abonos extra, TIR/costo real, sensibilidad y escenarios."""
from openpyxl import Workbook
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule, FormulaRule
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

F = "Arial"
fn = Font(name=F, size=10); fb = Font(name=F, size=10, bold=True); fin = Font(name=F, size=10, color="0000FF")
fh = Font(name=F, size=10, bold=True, color="FFFFFF"); ft = Font(name=F, size=16, bold=True, color="0B2A4A"); fs = Font(name=F, size=11, bold=True, color="0B2A4A")
hd = PatternFill("solid", fgColor="0B2A4A"); amar = PatternFill("solid", fgColor="FFFF99"); gris = PatternFill("solid", fgColor="E6F0FD")
MON = '"RD$"#,##0.00;("RD$"#,##0.00);"-"'; MON0 = '"RD$"#,##0;("RD$"#,##0);"-"'; PCT = "0.00%"
N = 360                                                    # filas maximas del calendario

wb = Workbook(); ws = wb.active; ws.title = "Parametros"; ws.sheet_view.showGridLines = False
ws["B1"] = "Modelo de préstamos: amortización, costo real y escenarios"; ws["B1"].font = ft
ws["B2"] = "Celdas amarillas con texto azul = entradas. Todo lo demás son fórmulas. Moneda: RD$. Datos de ejemplo, no una oferta real."
ws["B2"].font = Font(name=F, size=9, italic=True, color="52606D")
datos = [("Monto del préstamo", 1500000, MON0, "Monto"), ("Tasa anual nominal", 0.14, PCT, "TasaAnual"), ("Plazo (meses, 1 a 360)", 60, "0", "Plazo"),
         ("Sistema de amortización", "Francés", "@", "Sistema"), ("Comisión de apertura (% del monto)", 0.015, PCT, "ComisionPct"),
         ("Seguro mensual fijo", 350, MON0, "Seguro"), ("Abono extra mensual a capital", 0, MON0, "AbonoExtra")]
for i, (t, v, f, nom) in enumerate(datos):
    r = 4 + i
    ws[f"B{r}"] = t; ws[f"B{r}"].font = fb
    c = ws[f"C{r}"]; c.value = v; c.number_format = f; c.font = fin; c.fill = amar
    wb.defined_names[nom] = DefinedName(nom, attr_text=f"Parametros!$C${r}")
dv = DataValidation(type="list", formula1='"Francés,Alemán"', allow_blank=False, showErrorMessage=True, errorTitle="Valor no válido", error="Elige Francés o Alemán")
ws.add_data_validation(dv); dv.add("C7")
dv2 = DataValidation(type="whole", operator="between", formula1="1", formula2=str(N), showErrorMessage=True, errorTitle="Plazo", error=f"Entre 1 y {N} meses"); ws.add_data_validation(dv2); dv2.add("C6")
dv3 = DataValidation(type="decimal", operator="between", formula1="0", formula2="1", showErrorMessage=True, error="Entre 0 % y 100 %"); ws.add_data_validation(dv3); dv3.add("C5"); dv3.add("C8")
dv4 = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", showErrorMessage=True, error="Debe ser positivo"); ws.add_data_validation(dv4); dv4.add("C4"); dv4.add("C9"); dv4.add("C10")
ws["C7"].comment = Comment("Francés: cuota fija. Alemán: capital fijo y cuota decreciente.", "Modelo")

ws["B13"] = "Resultados"; ws["B13"].font = fs
res = [("Tasa mensual", "=TasaAnual/12", "0.0000%"),
       ("Cuota base (capital + interés)", '=IF(Sistema="Francés",IF(C14=0,Monto/Plazo,-PMT(C14,Plazo,Monto)),Monto/Plazo+Monto*C14)', MON),
       ("Primera cuota total (con seguro)", "=Calendario!G3", MON),
       ("Última cuota total", "=INDEX(Calendario!G3:G362,C18)", MON),
       ("Meses reales de pago", '=COUNTIF(Calendario!B3:B362,">0.005")', "0"),
       ("Total de intereses", "=SUM(Calendario!C3:C362)", MON),
       ("Total de seguros", "=SUM(Calendario!H3:H362)", MON),
       ("Comisión de apertura", "=Monto*ComisionPct", MON),
       ("Total pagado (cuotas + comisión)", "=SUM(Calendario!G3:G362)+C21", MON0),
       ("Costo del crédito sobre el monto", "=(C22-Monto)/Monto", PCT),
       ("Tasa efectiva anual real (TIR con comisión y seguro)", "=(1+IRR(Calendario!J2:J362,0.01))^12-1", PCT),
       ("Tasa efectiva anual nominal (sin cargos)", "=(1+C14)^12-1", PCT)]
for i, (t, fml, f) in enumerate(res):
    r = 14 + i
    ws[f"B{r}"] = t; ws[f"B{r}"].font = fb; ws[f"B{r}"].fill = gris; ws[f"C{r}"] = fml; ws[f"C{r}"].number_format = f; ws[f"C{r}"].font = fb; ws[f"C{r}"].fill = gris
ws["B27"] = "Control: cuando el abono extra es 0 y el sistema es Francés, la TIR del calendario debe igualar la tasa calculada con RATE:"; ws["B27"].font = Font(name=F, size=9, italic=True)
ws["C27"] = '=IF(AND(AbonoExtra=0,Sistema="Francés"),IF(ABS(C24-((1+RATE(Plazo,-(C15+Seguro),Monto*(1-ComisionPct),0,0,0.01))^12-1))<0.000001,"OK","REVISAR"),"n/a")'
ws["C27"].font = fb
ws["B28"] = "Control: el saldo final del calendario debe ser cero:"; ws["B28"].font = Font(name=F, size=9, italic=True)
ws["C28"] = '=IF(ABS(INDEX(Calendario!I2:I362,C18+1))<0.01,"OK","REVISAR")'; ws["C28"].font = fb
ws.column_dimensions["A"].width = 2; ws.column_dimensions["B"].width = 56; ws.column_dimensions["C"].width = 22

# ---------- Calendario ----------
cs = wb.create_sheet("Calendario"); cs.sheet_view.showGridLines = False
cs["A1"] = "Calendario de pagos (se recalcula con los parámetros)"; cs["A1"].font = fs
heads = ["N.º", "Saldo inicial", "Interés", "Capital programado", "Abono extra", "Capital total", "Cuota total", "Seguro", "Saldo final", "Flujo del cliente"]
for j, h in enumerate(heads):
    c = cs.cell(2, 1 + j, h); c.font, c.fill = fh, hd; c.alignment = Alignment(horizontal="center", wrap_text=True)
# fila 2 (n=0): saldo final = monto, flujo = desembolso neto de comision
cs["A2"] = 0; cs["I2"] = "=Monto"; cs["J2"] = "=Monto*(1-ComisionPct)"
# columnas: A n, B saldo inicial, C interes, D capital prog, E abono extra, F capital total, G cuota total, H seguro, I saldo final, J flujo
for k in range(1, N + 1):
    r = 2 + k
    cs[f"A{r}"] = k
    cs[f"B{r}"] = f"=I{r-1}"
    cs[f"C{r}"] = f"=IF(B{r}>0.005,B{r}*Parametros!$C$14,0)"
    cs[f"D{r}"] = f'=IF(B{r}>0.005,MIN(B{r},IF(Sistema="Francés",Parametros!$C$15-C{r},Monto/Plazo)),0)'
    cs[f"E{r}"] = f"=IF(B{r}>0.005,MIN(B{r}-D{r},AbonoExtra),0)"
    cs[f"F{r}"] = f"=D{r}+E{r}"
    cs[f"H{r}"] = f"=IF(B{r}>0.005,Seguro,0)"
    cs[f"G{r}"] = f"=C{r}+F{r}+H{r}"
    cs[f"I{r}"] = f"=B{r}-F{r}"
    cs[f"J{r}"] = f"=-G{r}"
    for col in "BCDEFGHIJ": cs[f"{col}{r}"].number_format = MON
for row in cs.iter_rows(min_row=2, max_row=N + 2):
    for c in row:
        if c.font.name != F or not c.font.bold: c.font = fn
cs["I2"].number_format = MON; cs["J2"].number_format = MON
cs.freeze_panes = "B3"
for col, w in zip("ABCDEFGHIJ", [6, 16, 14, 16, 13, 14, 15, 10, 16, 16]): cs.column_dimensions[col].width = w
cs.conditional_formatting.add(f"A3:J{N+2}", FormulaRule(formula=["$B3<=0.005"], font=Font(name=F, color="BBBBBB")))
ch = BarChart(); ch.type = "col"; ch.grouping = "stacked"; ch.overlap = 100; ch.title = "Interés y capital por mes (primeros 60 meses)"; ch.title.overlay = False
ch.roundedCorners = False; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.legend.overlay = False; ch.legend.position = "b"
ch.add_data(Reference(cs, min_col=3, min_row=2, max_row=62), titles_from_data=True); ch.add_data(Reference(cs, min_col=6, min_row=2, max_row=62), titles_from_data=True)
ch.set_categories(Reference(cs, min_col=1, min_row=3, max_row=62)); ch.height, ch.width = 8, 18; ch.y_axis.number_format = "#,##0"
ws.add_chart(ch, "E3")
lc = LineChart(); lc.title = "Saldo del préstamo"; lc.title.overlay = False; lc.roundedCorners = False; lc.x_axis.delete = False; lc.y_axis.delete = False; lc.legend = None
lc.add_data(Reference(cs, min_col=9, min_row=2, max_row=122), titles_from_data=True); lc.set_categories(Reference(cs, min_col=1, min_row=3, max_row=122))
lc.height, lc.width = 8, 18; lc.y_axis.number_format = "#,##0"; ws.add_chart(lc, "E20")

# ---------- Sensibilidad ----------
ss = wb.create_sheet("Sensibilidad"); ss.sheet_view.showGridLines = False
ss["A1"] = "Sensibilidad: cuota mensual (sistema francés) según tasa y plazo, sobre el monto de Parametros"; ss["A1"].font = fs
ss["A2"] = "Cada celda es una fórmula PMT directa; cambia el monto en Parametros y se actualiza."; ss["A2"].font = Font(name=F, size=9, italic=True)
plazos = [12, 24, 36, 48, 60, 84, 120]; tasas = [0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.24]
def matriz(r0, titulo, fml, fmt):
    ss[f"A{r0}"] = titulo; ss[f"A{r0}"].font = fb
    ss[f"A{r0+1}"] = "Tasa \\ Plazo"; ss[f"A{r0+1}"].font, ss[f"A{r0+1}"].fill = fh, hd
    for j, p in enumerate(plazos):
        c = ss.cell(r0 + 1, 2 + j, p); c.font, c.fill = fh, hd; c.number_format = '0" m"'
    for i, t in enumerate(tasas):
        r = r0 + 2 + i; c = ss[f"A{r}"]; c.value = t; c.font = fh; c.fill = hd; c.number_format = "0%"
        for j in range(len(plazos)):
            col = ss.cell(1, 2 + j).column_letter
            cc = ss.cell(r, 2 + j); cc.value = fml(f"$A{r}", f"{col}${r0+1}"); cc.number_format = fmt; cc.font = fn
    rng = f"B{r0+2}:{ss.cell(r0+1+len(tasas), 1+len(plazos)).coordinate}"
    ss.conditional_formatting.add(rng, ColorScaleRule(start_type="min", start_color="DFF0D8", mid_type="percentile", mid_value=50, mid_color="FFF3CD", end_type="max", end_color="F5C6CB"))
matriz(4, "Cuota mensual (RD$)", lambda t, p: f"=-PMT({t}/12,{p},Monto)", MON0)
matriz(15, "Total de intereses pagados (RD$)", lambda t, p: f"=-PMT({t}/12,{p},Monto)*{p}-Monto", MON0)
ss.column_dimensions["A"].width = 16
for j in range(2, 9): ss.column_dimensions[ss.cell(1, j).column_letter].width = 14

# ---------- Escenarios ----------
es = wb.create_sheet("Escenarios"); es.sheet_view.showGridLines = False
es["A1"] = "Comparación de 3 ofertas (sistema francés, fórmulas cerradas, sin abonos extra)"; es["A1"].font = fs
cols = ["Oferta A (banco)", "Oferta B (cooperativa)", "Oferta C (financiera)"]
ent = [("Monto", [1500000] * 3, MON0), ("Tasa anual nominal", [0.14, 0.12, 0.22], PCT), ("Plazo (meses)", [60, 48, 60], "0"),
       ("Comisión de apertura", [0.015, 0.03, 0.0], PCT), ("Seguro mensual", [350, 0, 600], MON0)]
for j, h in enumerate(cols):
    c = es.cell(3, 2 + j, h); c.font, c.fill = fh, hd
es["A3"] = "Concepto"; es["A3"].font, es["A3"].fill = fh, hd
for i, (t, vals, f) in enumerate(ent):
    r = 4 + i; es[f"A{r}"] = t; es[f"A{r}"].font = fb
    for j, v in enumerate(vals):
        c = es.cell(r, 2 + j, v); c.number_format = f; c.font = fin; c.fill = amar
sal = [("Cuota mensual con seguro", "=-PMT({c}5/12,{c}6,{c}4)+{c}8", MON), ("Total de intereses", "=-PMT({c}5/12,{c}6,{c}4)*{c}6-{c}4", MON0),
       ("Comisión", "={c}4*{c}7", MON0), ("Total de seguros", "={c}8*{c}6", MON0),
       ("Costo total del crédito", "={c}precio_int+{c}precio_com+{c}precio_seg", MON0),
       ("Tasa efectiva anual real (RATE)", "=(1+RATE({c}6,-{c}9,{c}4*(1-{c}7),0,0,0.01))^12-1", PCT),
       ("Ranking (1 = más barata)", "=RANK({c}15,$B$15:$D$15,1)", "0")]
for i, (t, fml, f) in enumerate(sal):
    r = 9 + i; es[f"A{r}"] = t; es[f"A{r}"].font = fb
    for j in range(3):
        c = "BCD"[j]
        x = fml.replace("{c}precio_int", f"{c}10").replace("{c}precio_com", f"{c}11").replace("{c}precio_seg", f"{c}12").replace("{c}", c)
        cell = es.cell(r, 2 + j, x); cell.number_format = f; cell.font = fb; cell.fill = gris
# fila 13 = costo total, 14 = tasa efectiva, 15 = ranking: ajustar referencias
es["A13"].value = "Costo total del crédito"
for j in range(3):
    c = "BCD"[j]
    es[f"{c}13"] = f"={c}10+{c}11+{c}12"; es[f"{c}14"] = f"=(1+RATE({c}6,-{c}9,{c}4*(1-{c}7),0,0,0.01))^12-1"; es[f"{c}15"] = f"=RANK({c}14,$B$14:$D$14,1)"
    es[f"{c}15"].number_format = "0"; es[f"{c}14"].number_format = PCT; es[f"{c}13"].number_format = MON0
es["A15"].value = "Ranking por tasa real (1 = más barata)"
es["A17"] = "Lectura:"; es["A17"].font = fb
es["A18"] = '="La oferta más barata por tasa real es: "&INDEX($B$3:$D$3,MATCH(1,$B$15:$D$15,0))&" ("&TEXT(MIN($B$14:$D$14),"0.0%")&")"'
es["A18"].font = fn
es.column_dimensions["A"].width = 40
for c in "BCD": es.column_dimensions[c].width = 22

# ---------- Leeme ----------
lm = wb.create_sheet("Leeme", 0); lm.sheet_view.showGridLines = False
txt = ["Modelo de préstamos (Excel avanzado)", "Datos de ejemplo. No es una oferta de crédito ni asesoría financiera.", "",
 "HOJAS", "Parametros: entradas (amarillo/azul), resultados, controles y 2 gráficos.", "Calendario: tabla de 360 filas con interés, capital, abono extra, seguro, saldo y flujo del cliente.",
 "Sensibilidad: cuota e intereses según tasa (10-24 %) y plazo (12-120 meses), con escala de color.", "Escenarios: comparación de 3 ofertas con RATE y ranking.", "",
 "TÉCNICAS", "Nombres definidos (Monto, TasaAnual, Plazo...), validación de datos con lista, PMT, IRR, RATE, INDEX, RANK, MIN, formato condicional y gráficos.",
 "La tasa efectiva real incluye comisión y seguro: es la que conviene comparar entre ofertas.", "",
 "LÍMITES", "Cálculo mensual con tasa nominal/12 (no incluye ITBIS, cargos por mora ni tasas variables). Un banco real puede calcular distinto."]
for i, t in enumerate(txt, 1):
    lm[f"A{i}"] = t; lm[f"A{i}"].font = ft if i == 1 else (fs if t.isupper() else fn); lm[f"A{i}"].alignment = Alignment(wrap_text=True)
lm.column_dimensions["A"].width = 120
wb.active = 1
wb.save("Modelo_Prestamos.xlsx"); print("ok")

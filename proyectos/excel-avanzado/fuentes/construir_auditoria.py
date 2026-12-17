"""Libro de auditoria: conciliacion bancaria, duplicados, ley de Benford y atipicos. Datos SINTETICOS con anomalias inyectadas."""
import json
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.styles import Font, PatternFill, Alignment

r = np.random.default_rng(2026)
N = 3000
fechas = pd.to_datetime("2026-01-01") + pd.to_timedelta(r.integers(0, 335, N), unit="D")
montos = np.round(np.exp(r.normal(6.3, 1.6, N)), 2)                       # lognormal ancho: cumple Benford de forma natural
montos = np.clip(montos, 5, 2_000_000)
libro = pd.DataFrame({"id": [f"L{i:05d}" for i in range(N)], "fecha": fechas, "referencia": [f"REF{100000+i}" for i in range(N)],
                      "cuenta": r.choice(["1101-01", "1101-02", "1102-01"], N), "monto": montos}).sort_values("fecha").reset_index(drop=True)
libro["id"] = [f"L{i:05d}" for i in range(N)]
banco = libro.copy(); banco["id"] = [f"B{i:05d}" for i in range(N)]
# --- anomalias inyectadas (conocidas, para verificar que el libro las detecta) ---
iny = {}
idx = r.permutation(N)
solo_libro = idx[:40]; solo_banco_n = 25; difmonto = idx[40:52]; dup = idx[52:70]; umbral = 45
iny["solo_en_libro"], iny["solo_en_banco"], iny["diferencia_monto"], iny["duplicados_en_libro"], iny["fraccionamiento_bajo_umbral"] = 40, solo_banco_n, 12, 18, umbral
banco = banco.drop(index=solo_libro).reset_index(drop=True)                     # en libro y no en banco
bm = banco.set_index("referencia")
for i in difmonto:
    ref = libro.loc[i, "referencia"]
    if ref in bm.index: banco.loc[banco.referencia == ref, "monto"] = np.round(libro.loc[i, "monto"] * 0.9, 2)   # banco cobro 10 % menos
extra_b = pd.DataFrame({"id": [f"B9{i:04d}" for i in range(solo_banco_n)], "fecha": pd.to_datetime("2026-01-01") + pd.to_timedelta(r.integers(0, 335, solo_banco_n), unit="D"),
                        "referencia": [f"BCO{200000+i}" for i in range(solo_banco_n)], "cuenta": r.choice(["1101-01", "1102-01"], solo_banco_n), "monto": np.round(np.exp(r.normal(5.5, 1, solo_banco_n)), 2)})
banco = pd.concat([banco, extra_b], ignore_index=True)
dups = libro.loc[dup].copy(); dups["id"] = [f"D{i:05d}" for i in range(len(dups))]                  # doble registro (misma ref y monto)
libro_final = pd.concat([libro, dups], ignore_index=True)
# fraccionamiento: pagos justo debajo de un umbral de aprobacion de 5,000 (digito inicial 4 abunda)
frac = pd.DataFrame({"id": [f"F{i:05d}" for i in range(umbral)], "fecha": pd.to_datetime("2026-03-01") + pd.to_timedelta(r.integers(0, 40, umbral), unit="D"),
                     "referencia": [f"REF{300000+i}" for i in range(umbral)], "cuenta": "1101-01", "monto": np.round(r.uniform(4700, 4990, umbral), 2)})
libro_final = pd.concat([libro_final, frac], ignore_index=True); banco = pd.concat([banco, frac.assign(id=[f"BF{i:04d}" for i in range(umbral)])], ignore_index=True)
libro_final = libro_final.sort_values("fecha").reset_index(drop=True); banco = banco.sort_values("fecha").reset_index(drop=True)
libro_final.to_csv("auditoria_libro.csv", index=False); banco.to_csv("auditoria_banco.csv", index=False)
json.dump(iny, open("auditoria_inyectadas.json", "w"), indent=1)
NL, NB = len(libro_final), len(banco)

F = "Arial"; fn = Font(name=F, size=10); fb = Font(name=F, size=10, bold=True); fin = Font(name=F, size=10, color="0000FF")
fh = Font(name=F, size=10, bold=True, color="FFFFFF"); ft = Font(name=F, size=16, bold=True, color="0B2A4A"); fs = Font(name=F, size=11, bold=True, color="0B2A4A")
hd = PatternFill("solid", fgColor="0B2A4A"); amar = PatternFill("solid", fgColor="FFFF99"); gris = PatternFill("solid", fgColor="E6F0FD")
MON = '#,##0.00;(#,##0.00);"-"'
wb = Workbook()

def hoja_datos(nombre, df, extra_heads):
    ws = wb.create_sheet(nombre)
    ws.append(["id", "fecha", "referencia", "cuenta", "monto"] + extra_heads)
    for t in df.itertuples(index=False): ws.append([t.id, t.fecha.to_pydatetime(), t.referencia, t.cuenta, float(t.monto)])
    for c in ws[1]: c.font, c.fill = fh, hd; c.alignment = Alignment(wrap_text=True, horizontal="center")
    ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:{ws.cell(1, 5 + len(extra_heads)).column_letter}{len(df)+1}"
    return ws

# ---------- Libro ----------  columnas: F ocurrencia, G veces_en_banco, H estado, I primer_digito, J z_log
wl = hoja_datos("Libro", libro_final, ["ocurrencia", "veces_en_banco", "estado", "primer_digito", "atipico"])
wbk = hoja_datos("Banco", banco, ["ocurrencia", "veces_en_libro", "estado"])
LB, BB = NL + 1, NB + 1
for i in range(2, LB + 1):
    wl[f"F{i}"] = f"=COUNTIFS($C$2:C{i},C{i},$E$2:E{i},E{i})"
    wl[f"G{i}"] = f"=COUNTIFS(Banco!$C$2:$C${BB},C{i},Banco!$E$2:$E${BB},E{i})"
    wl[f"H{i}"] = (f'=IF(F{i}<=G{i},"Conciliado",IF(COUNTIFS($C$2:$C${LB},C{i},$E$2:$E${LB},E{i})>1,"Duplicado",'
                   f'IF(COUNTIF(Banco!$C$2:$C${BB},C{i})>0,"Diferencia de monto","Solo en libro")))')
    wl[f"I{i}"] = f"=IF(E{i}>=1,INT(E{i}/10^INT(LOG10(E{i}))),\"\")"
    wl[f"J{i}"] = f'=IF(E{i}>Resumen!$C$30,"Atípico","")'
for i in range(2, BB + 1):
    wbk[f"F{i}"] = f"=COUNTIFS($C$2:C{i},C{i},$E$2:E{i},E{i})"
    wbk[f"G{i}"] = f"=COUNTIFS(Libro!$C$2:$C${LB},C{i},Libro!$E$2:$E${LB},E{i})"
    wbk[f"H{i}"] = f'=IF(F{i}<=G{i},"Conciliado",IF(COUNTIF(Libro!$C$2:$C${LB},C{i})>0,"Diferencia de monto","Solo en banco"))'
for ws, n in ((wl, LB), (wbk, BB)):
    for row in ws.iter_rows(min_row=2, max_row=n):
        for c in row: c.font = fn
        row[1].number_format = "dd/mm/yyyy"; row[4].number_format = MON
    for col, w in zip("ABCDEFGHIJ", [10, 12, 14, 10, 15, 11, 14, 20, 12, 10]): ws.column_dimensions[col].width = w
    ws.conditional_formatting.add(f"H2:H{n}", FormulaRule(formula=['$H2<>"Conciliado"'], fill=PatternFill("solid", bgColor="FFD9D9", fgColor="FFD9D9")))

# ---------- Resumen ----------
rs = wb.create_sheet("Resumen", 0); rs.sheet_view.showGridLines = False
rs["B1"] = "Auditoría: conciliación bancaria, duplicados, Benford y atípicos"; rs["B1"].font = ft
rs["B2"] = "Datos SINTÉTICOS con anomalías inyectadas a propósito para comprobar que el libro las detecta. No representan una empresa real."; rs["B2"].font = Font(name=F, size=9, italic=True, color="52606D")
def cab(row, c0, ts):
    for i, t in enumerate(ts):
        c = rs.cell(row, c0 + i, t); c.font, c.fill = fh, hd; c.alignment = Alignment(horizontal="center", wrap_text=True)
rs["B4"] = "1. Conciliación libro contra banco"; rs["B4"].font = fs
cab(5, 2, ["Estado", "Líneas", "Monto"])
estL = ["Conciliado", "Duplicado", "Diferencia de monto", "Solo en libro"]
rs["B6"] = "LIBRO"; rs["B6"].font = fb
for i, e in enumerate(estL):
    r_ = 7 + i; rs[f"B{r_}"] = e; rs[f"C{r_}"] = f'=COUNTIF(Libro!$H$2:$H${LB},B{r_})'; rs[f"D{r_}"] = f'=SUMIF(Libro!$H$2:$H${LB},B{r_},Libro!$E$2:$E${LB})'
rs["B11"] = "Total libro"; rs["C11"] = "=SUM(C7:C10)"; rs["D11"] = "=SUM(D7:D10)"
rs["B12"] = "BANCO"; rs["B12"].font = fb
for i, e in enumerate(["Conciliado", "Diferencia de monto", "Solo en banco"]):
    r_ = 13 + i; rs[f"B{r_}"] = e; rs[f"C{r_}"] = f'=COUNTIF(Banco!$H$2:$H${BB},B{r_})'; rs[f"D{r_}"] = f'=SUMIF(Banco!$H$2:$H${BB},B{r_},Banco!$E$2:$E${BB})'
rs["B16"] = "Total banco"; rs["C16"] = "=SUM(C13:C15)"; rs["D16"] = "=SUM(D13:D15)"
for rr in (11, 16):
    for c in "BCD": rs[f"{c}{rr}"].font = fb
rs["B18"] = "Diferencia total (libro − banco)"; rs["D18"] = "=D11-D16"
rs["B19"] = "Explicada por partidas no conciliadas del libro"; rs["D19"] = "=D8+D9+D10"
rs["B20"] = "Menos partidas no conciliadas del banco"; rs["D20"] = "=D14+D15"
rs["B21"] = "Diferencia sin explicar"; rs["D21"] = "=ROUND(D18-(D19-D20),2)"
rs["B22"] = "Control (debe ser OK)"; rs["D22"] = '=IF(D21=0,"OK","REVISAR")'
for rr in range(18, 23): rs[f"B{rr}"].font = fb; rs[f"D{rr}"].font = fb
for rr in list(range(7, 12)) + list(range(13, 17)) + list(range(18, 22)):
    rs[f"D{rr}"].number_format = MON
    if rr < 18: rs[f"C{rr}"].number_format = "#,##0"
rs["B24"] = "2. Atípicos (regla del rango intercuartílico)"; rs["B24"].font = fs
rs["B25"] = "Cuartil 1"; rs["C25"] = f"=QUARTILE(Libro!$E$2:$E${LB},1)"
rs["B26"] = "Cuartil 3"; rs["C26"] = f"=QUARTILE(Libro!$E$2:$E${LB},3)"
rs["B27"] = "Multiplicador del rango (entrada)"; rs["C27"] = 3; rs["C27"].font = fin; rs["C27"].fill = amar
rs["B28"] = "Rango intercuartílico"; rs["C28"] = "=C26-C25"
rs["B29"] = "Mediana"; rs["C29"] = f"=MEDIAN(Libro!$E$2:$E${LB})"
rs["B30"] = "Umbral de atípico (Q3 + k × rango)"; rs["C30"] = "=C26+C27*C28"
rs["B31"] = "Transacciones atípicas"; rs["C31"] = f'=COUNTIF(Libro!$J$2:$J${LB},"Atípico")'
for rr in range(25, 32): rs[f"C{rr}"].number_format = MON if rr != 31 else "0"
rs["B33"] = "3. Fraccionamiento: pagos justo debajo del umbral de aprobación"; rs["B33"].font = fs
rs["B34"] = "Umbral de aprobación (entrada)"; rs["C34"] = 5000; rs["C34"].font = fin; rs["C34"].fill = amar; rs["C34"].number_format = MON
rs["B35"] = "Banda sospechosa: % bajo el umbral (entrada)"; rs["C35"] = 0.06; rs["C35"].font = fin; rs["C35"].fill = amar; rs["C35"].number_format = "0%"
rs["B36"] = "Pagos en la banda inmediatamente debajo del umbral"; rs["C36"] = f'=COUNTIFS(Libro!$E$2:$E${LB},"<"&C34,Libro!$E$2:$E${LB},">="&C34*(1-C35))'
rs["B37"] = "Pagos en la banda inmediatamente encima del umbral (misma amplitud)"; rs["C37"] = f'=COUNTIFS(Libro!$E$2:$E${LB},">="&C34,Libro!$E$2:$E${LB},"<"&C34*(1+C35))'
rs["B38"] = "Razón debajo / encima (cerca de 1 = normal)"; rs["C38"] = "=IFERROR(C36/C37,0)"; rs["C38"].number_format = "0.0"
rs["B39"] = "Alerta"; rs["C39"] = '=IF(C38>2,"REVISAR: concentración bajo el umbral","Sin concentración")'
for rr in range(34, 40): rs[f"B{rr}"].font = fb if rr in (38, 39) else fn
rs["C39"].font = fb
rs.column_dimensions["A"].width = 2; rs.column_dimensions["B"].width = 66; rs.column_dimensions["C"].width = 18; rs.column_dimensions["D"].width = 20
for row in rs.iter_rows(min_row=4, max_row=39, min_col=2, max_col=4):
    for c in row:
        if c.font.name != F or (not c.font.bold and c.font.color is None): c.font = c.font if c.font.name == F and c.font.bold else fn

# ---------- Benford ----------
bf = wb.create_sheet("Benford"); bf.sheet_view.showGridLines = False
bf["A1"] = "Ley de Benford: distribución del primer dígito de los montos del libro"; bf["A1"].font = fs
bf["A2"] = "Si las cifras son naturales, el 1 aparece ~30 % y el 9 ~4,6 %. Un exceso en un dígito puede indicar cifras inventadas, topes o fraccionamiento; no prueba fraude por sí solo."; bf["A2"].font = Font(name=F, size=9, italic=True)
for j, h in enumerate(["Dígito", "Observado (n)", "Observado %", "Esperado % (Benford)", "Esperado (n)", "χ² por dígito", "Diferencia (pp)"]):
    c = bf.cell(4, 1 + j, h); c.font, c.fill = fh, hd; c.alignment = Alignment(wrap_text=True, horizontal="center")
for d in range(1, 10):
    r_ = 4 + d
    bf[f"A{r_}"] = d; bf[f"B{r_}"] = f"=COUNTIF(Libro!$I$2:$I${LB},A{r_})"; bf[f"C{r_}"] = f"=B{r_}/$B$14"; bf[f"D{r_}"] = f"=LOG10(1+1/A{r_})"
    bf[f"E{r_}"] = f"=D{r_}*$B$14"; bf[f"F{r_}"] = f"=(B{r_}-E{r_})^2/E{r_}"; bf[f"G{r_}"] = f"=(C{r_}-D{r_})*100"
    for col, fm in zip("BCDEFG", ["#,##0", "0.0%", "0.0%", "#,##0.0", "0.0", "0.0"]): bf[f"{col}{r_}"].number_format = fm
bf["A14"] = "Total"; bf["B14"] = "=SUM(B5:B13)"; bf["F14"] = "=SUM(F5:F13)"; bf["F14"].number_format = "0.0"; bf["B14"].number_format = "#,##0"
bf["A16"] = "Valor crítico χ² (8 gl, 5 %)"; bf["B16"] = "=CHIINV(0.05,8)"; bf["B16"].number_format = "0.00"
bf["A17"] = "Resultado"; bf["B17"] = '=IF(F14>B16,"Se aparta de Benford (revisar)","Compatible con Benford")'
bf["A18"] = "Dígito con mayor exceso"; bf["B18"] = "=INDEX(A5:A13,MATCH(MAX(G5:G13),G5:G13,0))"
for rr in (14, 16, 17, 18): bf[f"A{rr}"].font = fb; bf[f"B{rr}"].font = fb
bf["A20"] = "Lectura: con muchas transacciones, χ² casi siempre se dispara por diferencias pequeñas; mira también la columna «Diferencia (pp)»."; bf["A20"].font = Font(name=F, size=9, italic=True)
for rr in range(5, 14):
    for c in "ABCDEFG": bf[f"{c}{rr}"].font = fn
bf.conditional_formatting.add("G5:G13", CellIsRule(operator="greaterThan", formula=["1.5"], fill=PatternFill("solid", bgColor="FFD9D9", fgColor="FFD9D9")))
bf.column_dimensions["A"].width = 28
for c in "BCDEFG": bf.column_dimensions[c].width = 17
ch = BarChart(); ch.type = "col"; ch.title = "Primer dígito: observado frente a Benford"; ch.title.overlay = False; ch.roundedCorners = False
ch.x_axis.delete = False; ch.y_axis.delete = False; ch.legend.overlay = False; ch.legend.position = "b"; ch.y_axis.number_format = "0%"
ch.add_data(Reference(bf, min_col=3, min_row=4, max_row=13), titles_from_data=True); ch.set_categories(Reference(bf, min_col=1, min_row=5, max_row=13))
ln = LineChart(); ln.add_data(Reference(bf, min_col=4, min_row=4, max_row=13), titles_from_data=True); ch += ln
ch.height, ch.width = 8.5, 17; bf.add_chart(ch, "I4")

# ---------- Leeme ----------
lm = wb.create_sheet("Leeme", 0); lm.sheet_view.showGridLines = False
t = ["Auditoría en Excel: conciliación, duplicados, Benford y atípicos", "Datos sintéticos con anomalías inyectadas (ver Resumen). No es una auditoría real.", "",
 "HOJAS", "Resumen: conciliación por estado con control de diferencia sin explicar, atípicos por rango intercuartílico y alerta de fraccionamiento bajo umbral.",
 "Libro y Banco: transacciones con fórmulas COUNTIFS que concilian por referencia y monto (soportan líneas repetidas), clasifican el estado y marcan atípicos.",
 "Benford: primer dígito observado frente a lo esperado, χ² y gráfico.", "",
 "ANOMALÍAS INYECTADAS: 40 solo en libro · 25 solo en banco · 12 con monto distinto · 18 duplicados en libro · 45 pagos entre 4.700 y 4.990 (bajo un umbral de 5.000).",
 "HALLAZGO HONESTO: con 3.063 transacciones, Benford global NO alertó (χ² 9,9 < 15,5), aunque el dígito 4 muestra el mayor exceso (+1,1 pp). Quien sí detectó el fraccionamiento fue la prueba de pagos bajo el umbral (razón 3,9). Moraleja: combinar pruebas.",
 "LÍMITES: la conciliación usa referencia exacta + monto exacto; un caso real necesita tolerancias de fecha y de monto. Benford no demuestra fraude: solo orienta dónde mirar."]
for i, x in enumerate(t, 1):
    lm[f"A{i}"] = x; lm[f"A{i}"].font = ft if i == 1 else (fs if x.isupper() else fn); lm[f"A{i}"].alignment = Alignment(wrap_text=True)
lm.column_dimensions["A"].width = 125
del wb["Sheet"]; wb.move_sheet("Leeme", -wb.index(wb["Leeme"]))
wb.save("Auditoria_Conciliacion_Benford.xlsx"); print("ok", NL, NB, iny)

"""Agrega TABLAS DINAMICAS reales (DataPilot) a un .xlsx usando LibreOffice por UNO y lo guarda como .xlsx."""
import subprocess, time, sys, os, uno
from com.sun.star.beans import PropertyValue
from com.sun.star.table import CellRangeAddress, CellAddress
from com.sun.star.sheet.DataPilotFieldOrientation import ROW, COLUMN, DATA, PAGE
from com.sun.star.sheet.GeneralFunction import SUM, COUNT

def pv(n, v):
    p = PropertyValue(); p.Name, p.Value = n, v; return p

def conectar(puerto=2002):
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", f"--accept=socket,host=localhost,port={puerto};urp;",
                             "-env:UserInstallation=file:///tmp/lo_pivot"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ctx = uno.getComponentContext(); res = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
    for _ in range(60):
        try: return proc, res.resolve(f"uno:socket,host=localhost,port={puerto};urp;StarOffice.ComponentContext")
        except Exception: time.sleep(1)
    raise RuntimeError("no conecto")

def pivote(doc, hoja_datos, rango, hoja_dest, celda_dest, nombre, filas, columnas, datos, paginas=()):
    hojas = doc.Sheets
    if not hojas.hasByName(hoja_dest): hojas.insertNewByName(hoja_dest, hojas.Count)
    src = hojas.getByName(hoja_datos); dst = hojas.getByName(hoja_dest)
    r = src.getCellRangeByName(rango).RangeAddress
    dps = dst.getDataPilotTables(); d = dps.createDataPilotDescriptor(); d.setSourceRange(r)
    for f in d.DataPilotFields: pass
    campos = d.DataPilotFields
    for n in filas: campos.getByName(n).Orientation = ROW
    for n in columnas: campos.getByName(n).Orientation = COLUMN
    for n in paginas: campos.getByName(n).Orientation = PAGE
    for n, fn in datos:
        c = campos.getByName(n); c.Orientation = DATA; c.Function = fn
    if len(datos) > 1:
        try: d.DataLayoutField.Orientation = COLUMN
        except Exception: pass
    dps.insertNewByName(nombre, dst.getCellRangeByName(celda_dest).CellAddress, d)

def guardar(doc, ruta):
    doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(ruta)), (pv("FilterName", "Calc MS Excel 2007 XML"),))

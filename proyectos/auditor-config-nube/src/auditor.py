"""Auditor de configuracion de nube (mini CSPM). Lee un inventario JSON SIMULADO y reporta hallazgos.
No se conecta a ninguna nube: analiza archivos de configuracion exportados."""
import json, sys
from pathlib import Path

SEV = {"CRITICA": 3, "ALTA": 2, "MEDIA": 1}
PUERTOS_ADMIN = {22, 3389, 3306, 5432, 1433}

def _abierto(cidr):
    return cidr in ("0.0.0.0/0", "::/0")

def auditar(inv):
    h = []
    def add(sev, rid, recurso, msg): h.append({"severidad": sev, "regla": rid, "recurso": recurso, "detalle": msg})
    for b in inv.get("almacenamiento", []):
        if b.get("acceso_publico"): add("CRITICA", "ALM-01", b["nombre"], "Bucket con acceso publico")
        if not b.get("cifrado"): add("ALTA", "ALM-02", b["nombre"], "Sin cifrado en reposo")
        if not b.get("versionado"): add("MEDIA", "ALM-03", b["nombre"], "Sin versionado (no se recupera de borrados)")
    for g in inv.get("grupos_seguridad", []):
        for r in g.get("reglas_entrada", []):
            if _abierto(r["origen"]):
                if r["puerto"] in PUERTOS_ADMIN: add("CRITICA", "RED-01", g["nombre"], f"Puerto {r['puerto']} abierto a Internet")
                elif r["puerto"] not in (80, 443): add("ALTA", "RED-02", g["nombre"], f"Puerto {r['puerto']} abierto a Internet")
    for u in inv.get("usuarios", []):
        if not u.get("mfa") and u.get("consola"): add("ALTA", "IAM-01", u["nombre"], "Acceso a consola sin MFA")
        if u.get("politica_admin_total"): add("ALTA", "IAM-02", u["nombre"], "Permisos de administrador total (viola minimo privilegio)")
        if u.get("clave_acceso_dias", 0) > 90: add("MEDIA", "IAM-03", u["nombre"], f"Clave de acceso sin rotar hace {u['clave_acceso_dias']} dias")
    for v in inv.get("volumenes", []):
        if not v.get("cifrado"): add("ALTA", "VOL-01", v["nombre"], "Volumen sin cifrar")
    for d in inv.get("bases_datos", []):
        if d.get("publica"): add("CRITICA", "BD-01", d["nombre"], "Base de datos accesible desde Internet")
        if d.get("respaldos_dias", 0) < 7: add("MEDIA", "BD-02", d["nombre"], "Retencion de respaldos menor a 7 dias")
    return sorted(h, key=lambda x: (-SEV[x["severidad"]], x["regla"], x["recurso"]))

def resumen(h):
    return {s: sum(1 for x in h if x["severidad"] == s) for s in SEV}

if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1] / "datos" / "inventario_ejemplo.json")
    h = auditar(json.load(open(ruta, encoding="utf-8")))
    for x in h: print(f"[{x['severidad']:<7}] {x['regla']}  {x['recurso']}: {x['detalle']}")
    print("\nResumen:", resumen(h))
    sys.exit(1 if any(x["severidad"] == "CRITICA" for x in h) else 0)   # util como paso de CI

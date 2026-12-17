# Auditor de cabeceras de seguridad HTTP (Diplomado de Ciberseguridad)
Hace **una petición GET normal** a una URL y califica sus cabeceras (HSTS, CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy), detecta valores débiles (max-age corto, `unsafe-inline`) y fugas de versión (`Server`, `X-Powered-By`). Nota de A a F.
- 6 pruebas automáticas, una contra un servidor local.
- Úsalo solo en sitios propios o con permiso. Solo revisa cabeceras: **no es un escáner de vulnerabilidades** ni sustituye una auditoría.
```
python src/cabeceras.py https://tu-sitio.com && pytest -q tests
```

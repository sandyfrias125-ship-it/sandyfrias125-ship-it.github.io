# Auditor de configuración de nube (Diplomado de Nube)
Mini CSPM: lee un **inventario JSON simulado** (almacenamiento, redes, usuarios, volúmenes, bases de datos) y reporta hallazgos por severidad con reglas como buckets públicos, SSH abierto a Internet, consola sin MFA, administrador total, volúmenes sin cifrar y respaldos cortos.
- Devuelve código de salida 1 si hay hallazgos críticos, para usarlo como paso de CI; incluye un flujo de GitHub Actions que corre las pruebas.
- Ejemplo: 3 críticos, 5 altos, 4 medios. 7 pruebas automáticas.
- Límites: **no se conecta a ninguna nube ni se desplegó nada en una cuenta real**; las reglas son un subconjunto pequeño inspirado en buenas prácticas (cifrado, mínimo privilegio, MFA, exposición de red).
```
python src/auditor.py && pytest -q tests
```

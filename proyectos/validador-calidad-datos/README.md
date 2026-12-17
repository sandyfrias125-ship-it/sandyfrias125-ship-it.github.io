# Validador de calidad de datos para CSV

Herramienta en Python (pandas) que aplica reglas declarativas a un archivo CSV y genera un reporte con
filas válidas, rechazadas y el motivo. Inspirada en la validación de datos que exige la generación de reportes regulatorios.

**Reglas:** campo obligatorio, valor único, rango numérico, valores permitidos y formato de fecha.

```bash
pip install pandas pytest
python src/validador.py datos/transacciones_ejemplo.csv   # reporte
python -m pytest -q                                       # 8 pruebas automáticas
```

Resultado con el archivo de ejemplo (datos sintéticos, 207 filas con 7 errores intencionales): 200 válidas, 7 rechazadas, cada una con su motivo
(ver `salida_ejemplo.json`).

**Limitaciones:** reglas solo por columna (no hay reglas entre columnas), carga el archivo completo en memoria y los datos son de ejemplo.

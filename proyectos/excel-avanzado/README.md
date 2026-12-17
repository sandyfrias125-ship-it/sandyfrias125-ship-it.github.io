# Excel avanzado: 3 proyectos con fórmulas, auditoría y tablas dinámicas
Todos con **datos sintéticos**. Los scripts de `fuentes/` reconstruyen cada libro.

| Libro | Qué demuestra | Verificación |
|---|---|---|
| `Modelo_Prestamos.xlsx` | Amortización francesa/alemana, abono extra, TIR real con comisión y seguro (IRR/RATE), sensibilidad tasa×plazo, comparación de 3 ofertas, nombres definidos, validación de datos, formato condicional, gráficos | 3.376 fórmulas, 0 errores. Cuota 34.902,38 e intereses 594.142,58 igualan un cálculo independiente; los 3 modos (francés, alemán, con abono extra) igualan una simulación en Python; controles internos OK |
| `Auditoria_Conciliacion_Benford.xlsx` | Conciliación libro-banco con COUNTIFS (soporta líneas repetidas), duplicados, diferencias de monto, atípicos por rango intercuartílico, fraccionamiento bajo umbral, Benford (χ²) | 24.497 fórmulas, 0 errores. Detecta exactamente las anomalías inyectadas: 40 solo libro, 25 solo banco, 12 con monto distinto, 18 duplicados; diferencia sin explicar = 0 |
| `Tablas_Dinamicas_Ventas.xlsx` | 4 **tablas dinámicas reales** sobre 6.000 ventas | Totales iguales a pandas (ventas 289.472.615; margen 134.540.715) |

## Hallazgo honesto
Benford global **no** alertó con 45 pagos fraccionados entre 3.063 (χ² 9,9 < 15,5); el dígito 4 sí mostró el mayor exceso. La alerta salió de la prueba de pagos bajo el umbral (razón 3,9). Se combinan pruebas.

## Límites
- Las tablas dinámicas se crearon con LibreOffice por programa y se guardaron como .xlsx: **no se abrieron en Microsoft Excel**; los rótulos pueden salir en inglés («Total Result»). No hay segmentadores, gráficos dinámicos ni modelo de datos.
- Sin macros (VBA), Power Query ni DAX en estos libros (ver el proyecto de ventas y CRM para el kit de Power BI).
- El modelo de préstamos usa tasa nominal/12, sin ITBIS, mora ni tasa variable; no es una oferta ni asesoría.

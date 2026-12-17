# Análisis de ventas y clientes (CRM) en Excel y Power BI

Proyecto de práctica con **datos 100 % sintéticos** (generador con semilla fija). No representa clientes ni empresas reales.

## Contenido
| Ruta | Qué es |
|---|---|
| `Analisis_Ventas_CRM.xlsx` | Libro con tablas de Excel, **fórmulas** (SUMIFS, BUSCARV, INDICE+COINCIDIR, BUSCARX, SUMPRODUCT, LARGE), Top 10, pipeline CRM y 3 gráficos |
| `datos/*.csv` | clientes (500), productos (20), ventas (6.000), oportunidades (400) |
| `fuentes/generar_datos.py` | Genera los CSV (semilla 2026) |
| `fuentes/construir_excel.py` | Construye el libro con openpyxl |
| `power_query/ventas.pq` | Código M para importar y limpiar |
| `powerbi/medidas.dax`, `powerbi/GUIA_POWER_BI.md` | Medidas DAX, modelo y diseño del informe |

## Resultados de control (verificados en pandas y en el libro recalculado, 0 errores)
Ventas 289.472.615 · Margen 134.540.715 (46,5 %) · 6.000 ventas · Hardware 98.084.505 · Servicios 79.034.940 · Soporte 70.530.065 · Software 41.823.105 · Tasa de cierre CRM 48,9 %.

## Límites (honestos)
- El libro **no contiene tablas dinámicas ni consultas de Power Query** (se crean desde la interfaz; hay guía en la hoja `Guia_tablas_dinamicas`).
- **No hay archivo .pbix**; el kit de Power BI (M, DAX, modelo) no se probó en Desktop.
- `BUSCARX` (XLOOKUP) exige Excel 2021/365; su resultado se calcula al abrir en Excel.
- Diciembre llega solo hasta el día 15.

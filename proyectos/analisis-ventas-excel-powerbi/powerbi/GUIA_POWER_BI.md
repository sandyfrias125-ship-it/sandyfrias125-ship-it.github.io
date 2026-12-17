# Guía para montar el informe en Power BI Desktop

> Estado honesto: este repositorio incluye los **datos, el código M, las medidas DAX y el diseño**, pero **no un archivo .pbix**.
> Power BI Desktop solo corre en Windows y no se pudo ejecutar aquí. Las medidas DAX y el M **no se probaron en Desktop**;
> la lógica se verificó con pandas (ver `README.md`). Quien arme el informe debe comprobar que las tarjetas den los valores de control.

## 1. Cargar datos
1. Power BI Desktop > Obtener datos > Texto/CSV: importa `ventas.csv`, `clientes.csv`, `productos.csv`, `oportunidades.csv` (carpeta `datos/`).
2. En Power Query revisa tipos (fechas = Fecha; `descuento`, `precio_lista`, `costo_unitario`, `valor_estimado` = Número decimal).
   Opcional: pega el código de `power_query/ventas.pq`.

## 2. Modelo (vista Modelo)
| Relación | Cardinalidad |
|---|---|
| Clientes[cliente_id] 1 → * Ventas[cliente_id] | uno a varios |
| Productos[producto_id] 1 → * Ventas[producto_id] | uno a varios |
| Clientes[cliente_id] 1 → * Oportunidades[cliente_id] | uno a varios |
| Calendario[Date] 1 → * Ventas[fecha] | uno a varios |

Marca Calendario como tabla de fechas. Pega `powerbi/medidas.dax` (columnas calculadas y medidas).

## 3. Valores de control (deben coincidir)
Ventas Totales **289.472.615** · Margen Bruto **134.540.715** (46,5 %) · N.º ventas **6.000** · Tasa de cierre **48,9 %** · Pipeline abierto **11.966.200**.

## 4. Diseño del informe (3 páginas)
1. **Resumen**: tarjetas (Ventas Totales, Margen %, Ticket Promedio, Clientes Activos); líneas Ventas por Mes; barras por Categoría; segmentadores de Segmento y Canal.
2. **Clientes**: Top 10 clientes (barras, filtro N superior), ventas por Segmento y por Canal, matriz Segmento × Categoría.
3. **CRM**: embudo por etapa (conteo), tarjetas Tasa de Cierre y Pipeline Abierto, tabla de oportunidades.

## 5. Publicar
Archivo > Publicar. Si lo montas, agrega una captura y el `.pbix` al repositorio; **solo entonces** puedes afirmar que sabes Power BI en tu CV.

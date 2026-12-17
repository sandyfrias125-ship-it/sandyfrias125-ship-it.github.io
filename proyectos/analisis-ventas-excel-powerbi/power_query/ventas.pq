// Power Query (lenguaje M) - Editor avanzado: Inicio > Transformar datos > Nueva consulta > Consulta en blanco > Editor avanzado
// Cambia RUTA por la carpeta donde guardaste los CSV (con barra final).
// SIN PROBAR en Power BI Desktop/Excel desde este entorno: revisa los pasos al pegarlo.

// ---- Consulta: Ventas ----
let
    RUTA = "C:\proyecto\datos\",
    Origen = Csv.Document(File.Contents(RUTA & "ventas.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Encabezados, {{"venta_id", type text}, {"fecha", type date}, {"cliente_id", type text},
        {"producto_id", type text}, {"cantidad", Int64.Type}, {"descuento", type number}}, "en-US"),
    SinDuplicados = Table.Distinct(Tipos, {"venta_id"}),
    SinVacios = Table.SelectRows(SinDuplicados, each [cantidad] <> null and [cantidad] > 0)
in
    SinVacios

// ---- Consulta: Clientes ----
// let
//     RUTA = "C:\proyecto\datos\",
//     Origen = Csv.Document(File.Contents(RUTA & "clientes.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
//     Enc = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),
//     Tipos = Table.TransformColumnTypes(Enc, {{"fecha_alta", type date}}, "en-US")
// in
//     Tipos

// ---- Consulta: Productos ----
// let
//     RUTA = "C:\proyecto\datos\",
//     Origen = Csv.Document(File.Contents(RUTA & "productos.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
//     Enc = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),
//     Tipos = Table.TransformColumnTypes(Enc, {{"precio_lista", type number}, {"costo_unitario", type number}}, "en-US")
// in
//     Tipos

// ---- Consulta: Oportunidades ----
// let
//     RUTA = "C:\proyecto\datos\",
//     Origen = Csv.Document(File.Contents(RUTA & "oportunidades.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
//     Enc = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),
//     Tipos = Table.TransformColumnTypes(Enc, {{"valor_estimado", type number}, {"fecha_creacion", type date}}, "en-US")
// in
//     Tipos

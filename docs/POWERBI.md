# Tablero en Power BI · guía paso a paso (plan 3)

> Los datos se leen desde GitHub: «Actualizar» en Power BI trae el último mes que publicó la tarea mensual (D-009).
> Todo el código de esta guía se copia y pega tal cual.

## Paso 1 · Función que carga una tabla desde GitHub

Inicio → **Transformar datos** (abre Power Query) → Nuevo origen → **Consulta en blanco** → Inicio → **Editor
avanzado**. Borra lo que haya, pega esto y acepta. Cambia el nombre de la consulta a `fnCargar`.

```powerquery
// Carga data/public/oro/<tabla>.csv desde GitHub con los tipos indicados.
// RelativePath mantiene fija la dirección base: así la actualización programada funciona también en el servicio.
(tabla as text, tipos as list) as table =>
let
    Origen = Csv.Document(
        Web.Contents(
            "https://raw.githubusercontent.com",
            [RelativePath = "RONALDCRUZ99/analisis-agroexportaciones-peru/main/data/public/oro/" & tabla & ".csv"]
        ),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    ConEncabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal; sin esto, una configuración regional peruana lee mal los números
    ConTipos = Table.TransformColumnTypes(ConEncabezados, tipos, "en-US")
in
    ConTipos
```

> ⚠️ `codigo` siempre como **texto**: si Power BI lo convierte a número, la uva «0806100000» pierde el cero.

## Paso 2 · Una consulta por tabla

Para cada tabla: Nueva consulta en blanco → Editor avanzado → pega la línea → cambia el nombre de la consulta al de la
tabla (p. ej. `d_cultivo`). La primera vez Power BI pide el tipo de acceso a `raw.githubusercontent.com`: **Anónimo**.

```powerquery
// d_cultivo
fnCargar("d_cultivo", {{"cultivo", type text}, {"grupo", type text}, {"orden", Int64.Type}})
```
```powerquery
// d_producto
fnCargar("d_producto", {{"codigo", type text}, {"descripcion", type text}, {"cultivo", type text}, {"presentacion", type text}, {"capitulo", type text}})
```
```powerquery
// h_producto_mensual  (campañas: valor FOB por mes, SUNAT G7)
fnCargar("h_producto_mensual", {{"anio", Int64.Type}, {"mes", Int64.Type}, {"codigo", type text}, {"valor_fob", type number}})
```
```powerquery
// h_producto_peso  (anual completo con peso: precio por kilo, SUNAT G9)
fnCargar("h_producto_peso", {{"anio", Int64.Type}, {"codigo", type text}, {"valor_fob", type number}, {"peso_kg", type number}})
```
```powerquery
// h_agro_mensual  (BCRP, millones de US$)
fnCargar("h_agro_mensual", {{"fecha", type date}, {"anio", Int64.Type}, {"mes", Int64.Type}, {"valor_musd", type number}})
```

Tablas para las páginas siguientes (empresas, mercados, Paita):

```powerquery
// d_empresa
fnCargar("d_empresa", {{"id_empresa", type text}, {"empresa", type text}, {"variantes", type text}, {"regla", type text}, {"es_agro", type logical}})
```
```powerquery
// d_pais
fnCargar("d_pais", {{"pais", type text}})
```
```powerquery
// h_empresa_agro
fnCargar("h_empresa_agro", {{"anio", Int64.Type}, {"id_empresa", type text}, {"rango", Int64.Type}, {"valor_fob", type number}})
```
```powerquery
// h_producto_pais
fnCargar("h_producto_pais", {{"anio", Int64.Type}, {"pais", type text}, {"codigo", type text}, {"valor_fob", type number}})
```
```powerquery
// h_producto_aduana
fnCargar("h_producto_aduana", {{"anio", Int64.Type}, {"aduana", type text}, {"codigo", type text}, {"valor_fob", type number}})
```
```powerquery
// h_aduana
fnCargar("h_aduana", {{"anio", Int64.Type}, {"aduana", type text}, {"trimestre", Int64.Type}, {"valor_fob", type number}})
```

Al terminar: clic derecho en `fnCargar` → desmarcar **Habilitar carga** (es una función, no una tabla). Inicio →
**Cerrar y aplicar**.

## Paso 3 · Tablas de calendario (DAX)

Modelado → **Nueva tabla**, una por vez:

```dax
d_anio = SELECTCOLUMNS ( GENERATESERIES ( 2005, YEAR ( TODAY () ), 1 ), "anio", [Value] )
```
```dax
d_mes =
DATATABLE (
    "mes", INTEGER, "nombre_mes", STRING,
    {
        { 1, "Ene" }, { 2, "Feb" }, { 3, "Mar" }, { 4, "Abr" }, { 5, "May" }, { 6, "Jun" },
        { 7, "Jul" }, { 8, "Ago" }, { 9, "Set" }, { 10, "Oct" }, { 11, "Nov" }, { 12, "Dic" }
    }
)
```

En `d_mes`, selecciona `nombre_mes` → Herramientas de columna → **Ordenar por columna** → `mes`.
En `d_cultivo`, selecciona `cultivo` → **Ordenar por columna** → `orden` (así el filtro muestra primero los 4 principales).

## Paso 4 · Relaciones (vista de modelo)

Arrastra cada columna sobre su par. Todas **uno a varios**, dirección de filtro **única**:

| Desde (lado «1») | Hacia (lado «varios») |
|---|---|
| d_cultivo[cultivo] | d_producto[cultivo] |
| d_producto[codigo] | h_producto_mensual[codigo], h_producto_peso[codigo], h_producto_pais[codigo], h_producto_aduana[codigo] |
| d_anio[anio] | h_producto_mensual[anio], h_producto_peso[anio], h_agro_mensual[anio], h_empresa_agro[anio], h_producto_pais[anio], h_producto_aduana[anio], h_aduana[anio] |
| d_mes[mes] | h_producto_mensual[mes], h_agro_mensual[mes] |
| d_empresa[id_empresa] | h_empresa_agro[id_empresa] |
| d_pais[pais] | h_producto_pais[pais] |

Oculta en la vista de informe las columnas de unión de las tablas de hechos (codigo, anio, mes de las tablas `h_`):
así siempre se filtra desde las dimensiones.

## Paso 5 · Medidas (DAX)

Crea una tabla vacía para agruparlas: Inicio → Especificar datos → nombre `_Medidas` → Cargar. Luego Modelado →
**Nueva medida**, una por vez:

```dax
Exportación US$ = SUM ( h_producto_peso[valor_fob] )
```
```dax
Exportación millones US$ = DIVIDE ( [Exportación US$], 1e6 )
```
```dax
Peso toneladas = DIVIDE ( SUM ( h_producto_peso[peso_kg] ), 1000 )
```
```dax
Precio US$/kg = DIVIDE ( SUM ( h_producto_peso[valor_fob] ), SUM ( h_producto_peso[peso_kg] ) )
```
```dax
Exportación año anterior =
VAR anio_actual = MAX ( d_anio[anio] )
RETURN CALCULATE ( [Exportación US$], FILTER ( ALL ( d_anio ), d_anio[anio] = anio_actual - 1 ) )
```
```dax
Variación % = DIVIDE ( [Exportación US$] - [Exportación año anterior], [Exportación año anterior] )
```
```dax
Exportación mensual US$ = SUM ( h_producto_mensual[valor_fob] )
```
```dax
Participación % = DIVIDE ( [Exportación US$], CALCULATE ( [Exportación US$], ALL ( d_cultivo ), ALL ( d_producto ) ) )
```

Formatos: `Precio US$/kg` con 2 decimales; `Variación %` y `Participación %` como porcentaje con 1 decimal.

## Paso 6 · Página 1 «Cultivos» (siguiente sesión)

- **Filtro de cultivos** (segmentación de `d_cultivo[cultivo]`, selección múltiple): marca Uva, Arándano, Palta y
  Mango y guarda el archivo así; es el estado inicial (D-008).
- Tarjetas: Exportación millones US$, Variación %, Precio US$/kg, Peso toneladas (año seleccionado).
- Líneas: Exportación por año y cultivo (2005–2025).
- Columnas: Exportación mensual por mes (`d_mes[nombre_mes]`) y cultivo → **la campaña**.
- Filtro de año (`d_anio[anio]`).

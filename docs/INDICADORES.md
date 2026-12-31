# Indicadores del tablero · fichas

> Generado por `python powerbi/generar_docs.py` desde `powerbi/fichas.py` y `powerbi/generar_medidas.py`.
> No editar a mano: cambia la ficha y vuelve a generar. La misma descripción aparece en Power BI al pasar el
> mouse sobre cada medida.

## Cómo leer una ficha

Cada medida lleva su **tipo de indicador**, su **forma**, la pregunta que responde, la fórmula en palabras y en
DAX y, sobre todo, **por qué se calcula así**. Cuando hay una lectura equivocada frecuente va como **trampa**, y
cuando un número necesita otro al lado para no engañar, como **contrapeso** (la *medida de balance* del IHI).
Es el mismo formato de los artículos [Cómo armar un buen KPI](https://rcruzh.com/articulos/como-armar-un-buen-kpi)
e [Idioma de una agroexportadora](https://rcruzh.com/articulos/idioma-de-una-agroexportadora).

### Tipos de indicador (David Parmenter)

| Tipo | Qué es | Frecuencia típica |
|---|---|---|
| **KRI** · indicador clave de resultado | El resultado acumulado de muchas acciones: dice si la estrategia funcionó | Mensual a anual |
| **RI** · indicador de resultado | Lo que lograron varios equipos juntos, sin mostrar qué aportó cada uno | Semanal a mensual |
| **PI** · indicador de desempeño | Lo que un equipo concreto debe ejecutar | Diaria a semanal |
| **KPI** · indicador clave de desempeño | Un PI que mide un factor crítico de éxito y sigue la alta dirección | Diaria o en tiempo real |

**Por qué aquí no hay PI ni KPI.** Este tablero mira el **mercado** (todo el sector exportador), no una empresa.
Ningún equipo ejecuta directamente «la exportación de uva del Perú»: es el resultado de cientos de empresas, del
clima y de los mercados. Por eso sus cifras son KRI (cómo le fue al sector) o RI (cómo le fue a un cultivo, destino
o grupo de empresas). Una agroexportadora los usa como **referencia**: si su precio por kilo de uva cae 5 % y el del
país sube 3 %, el problema es suyo; si ambos caen, es el mercado. Sus KPI (p. ej. kilos embarcados a tiempo por
semana) se miden con sus propios datos.

Además hay medidas **Cálculo** (auxiliares, no se leen solas) y **Formato** (texto, color o imagen).

| Tipo | Medidas |
|---|---|
| KRI | 10 |
| RI | 21 |
| Cálculo | 3 |
| Formato | 13 |
| **Total** | **47** |

### Forma

- **Suma**: se agrega sumando (dólares, toneladas).
- **Razón**: A ÷ B de distinta naturaleza (dólares ÷ kilos). Siempre **cociente de sumas**, nunca promedio de razones.
- **Proporción**: parte ÷ todo de la misma naturaleza (dólares de un cultivo ÷ dólares del agro).
- **Variación**: (actual − anterior) ÷ anterior, comparando el mismo periodo.
- **Posición**, **Conteo**, **Texto**.

## 1 Valor

### Exportación US$

**KRI** · Suma · formato `#,0`

**Pregunta.** ¿Cuánto vendió el Perú al exterior, en dólares, en el periodo y los cultivos elegidos?

**Fórmula.** Suma del valor FOB de las subpartidas agro del cuadro mensual G7 de SUNAT.

**Por qué así.** FOB (*free on board*) es el valor de la mercadería puesta en el puerto peruano, sin flete ni seguro internacional: es lo que recibe el exportador y la base que usa SUNAT, así que se puede comparar entre años y con cualquier publicación oficial. Se usa el G7 (mensual) y no el anuario porque trae el año en curso mes a mes, que es como se viven las campañas (D-009).

**Trampa.** Sin filtro es el total agro (KRI); con un cultivo elegido pasa a ser el resultado de ese cultivo (RI).

**Contrapeso.** Peso toneladas y Precio US$/kg: más dólares pueden venir de mejor precio y no de más fruta.

```dax
Exportación US$ =
SUM ( h_producto_mensual[valor_fob] )
```

### Exportación millones US$

**KRI** · Suma · formato `#,0.0`

**Pregunta.** Lo mismo que Exportación US$, en millones para leerlo de un vistazo.

**Fórmula.** Exportación US$ ÷ 1 000 000.

**Por qué así.** Las cifras del sector están en miles de millones; en millones con un decimal se leen y comparan mejor.

```dax
Exportación millones US$ =
DIVIDE ( [Exportación US$], 1e6 )
```

### Exportación mensual millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cómo se reparte la venta a lo largo del año? Es la curva de la campaña.

**Fórmula.** La misma Exportación millones US$, puesta en un eje de meses.

**Por qué así.** Cada cultivo tiene su ventana. En 2025 (G7): la uva vendió el 76 % entre noviembre y enero; el arándano, el 74 % entre agosto y noviembre; la palta, de marzo a setiembre; el mango, de diciembre a marzo. Un total anual esconde cuándo se juega la campaña.

```dax
Exportación mensual millones US$ =
[Exportación millones US$]
```

### Último mes del año

**Cálculo** · Posición · formato `0`

**Pregunta.** ¿Hasta qué mes hay datos del año elegido?

**Fórmula.** El mayor mes con datos en el G7 para ese año, sin importar los demás filtros.

**Por qué así.** Es la base de la comparación justa: si el año en curso llega a setiembre, el año anterior también se corta en setiembre. Usa ALL para que un cultivo sin ventas en el último mes no corte el periodo.

```dax
Último mes del año =
VAR anio = MAX ( d_anio[anio] )
RETURN
    CALCULATE ( MAX ( h_producto_mensual[mes] ), ALL ( h_producto_mensual ), h_producto_mensual[anio] = anio )
```

### Periodo

**Formato** · Texto

**Pregunta.** ¿Qué periodo se está comparando? (p. ej. «Ene–set 2026»).

**Fórmula.** Si el año está completo, «Año 2025»; si no, «Ene–<último mes> <año>».

**Por qué así.** Una cifra sin su periodo se malinterpreta: deja escrito que el año en curso no está completo.

```dax
Periodo =
VAR anio = MAX ( d_anio[anio] )
VAR mes = [Último mes del año]
RETURN
    IF ( ISBLANK ( mes ), BLANK (), IF ( mes = 12, "Año " & anio, "Ene–" & FORMAT ( DATE ( anio, mes, 1 ), "mmm" ) & " " & anio ) )
```

### Exportación año anterior

**Cálculo** · Suma · formato `#,0`

**Pregunta.** ¿Cuánto se vendió en el mismo periodo del año anterior?

**Fórmula.** Exportación US$ del año − 1, solo de enero hasta el Último mes del año elegido.

**Por qué así.** Enero–setiembre fue solo el 65,6 % del agro de 2025: comparar ene–set 2026 contra todo 2025 daría una caída falsa de un tercio. Se recorta al mismo periodo para comparar iguales con iguales.

**Trampa.** Sin el recorte, cada año en curso parece una crisis hasta diciembre.

```dax
Exportación año anterior =
VAR anio = MAX ( d_anio[anio] )
VAR mes = [Último mes del año]
RETURN
    CALCULATE ( [Exportación US$], FILTER ( ALL ( d_anio ), d_anio[anio] = anio - 1 ), FILTER ( ALL ( d_mes ), d_mes[mes] <= mes ) )
```

### Variación %

**KRI** · Variación · formato `0.0%`

**Pregunta.** ¿Cuánto creció o cayó la exportación frente al mismo periodo del año anterior?

**Fórmula.** (Exportación US$ − Exportación año anterior) ÷ Exportación año anterior.

**Por qué así.** La variación interanual del mismo periodo elimina la estacionalidad: enero siempre vende distinto que diciembre, pero enero 2026 contra enero 2025 sí es comparable. DIVIDE devuelve vacío si no hay base, en vez de un error.

**Trampa.** Es en dólares corrientes: una subida puede ser precio y no volumen (mira Precio US$/kg).

```dax
Variación % =
DIVIDE ( [Exportación US$] - [Exportación año anterior], [Exportación año anterior] )
```

### Participación %

**RI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué parte de toda la agroexportación es este cultivo o producto?

**Fórmula.** Exportación US$ del cultivo ÷ Exportación US$ de todos los cultivos (ALL quita el filtro de cultivo).

**Por qué así.** Muestra la dependencia del sector: si cuatro frutas son más de la mitad del agro, un mal año de una se siente en todo el país.

```dax
Participación % =
DIVIDE ( [Exportación US$], CALCULATE ( [Exportación US$], ALL ( d_cultivo ), ALL ( d_producto ) ) )
```

### Agro total BCRP millones US$

**KRI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto suma la agroexportación no tradicional según el Banco Central?

**Fórmula.** Suma de la serie mensual PN38830BM del BCRP (ya viene en millones).

**Por qué así.** Es la cifra oficial de referencia y llega un mes antes que algunos cuadros de SUNAT. Sirve de contraste: si la suma por subpartidas se aleja mucho del BCRP, algo falla en la clasificación.

```dax
Agro total BCRP millones US$ =
SUM ( h_agro_mensual[valor_musd] )
```

### Último mes SUNAT

**Formato** · Texto

**Pregunta.** ¿Cuál es el último mes publicado por SUNAT?

**Fórmula.** El mes más reciente del G7, sin filtros, como texto («setiembre 2026»).

**Por qué así.** Fecha de corte visible: quien lee sabe de cuándo es el dato antes de sacar conclusiones.

```dax
Último mes SUNAT =
VAR anio = CALCULATE ( MAX ( h_producto_mensual[anio] ), ALL ( h_producto_mensual ) )
VAR mes = CALCULATE ( MAX ( h_producto_mensual[mes] ), ALL ( h_producto_mensual ), h_producto_mensual[anio] = anio )
RETURN
    FORMAT ( DATE ( anio, mes, 1 ), "mmmm yyyy" )
```

## 2 Peso y precio

### Peso toneladas

**RI** · Suma · formato `#,0`

**Pregunta.** ¿Cuántas toneladas se exportaron?

**Fórmula.** Suma del peso neto (kg) del cuadro anual G9 ÷ 1 000.

**Por qué así.** Separa el volumen del precio. Solo existe para años cerrados porque SUNAT publica el peso en el cuadro anual G9; para el año en curso la tarjeta dice «al cierre del año» en lugar de inventar un número.

```dax
Peso toneladas =
DIVIDE ( SUM ( h_producto_peso[peso_kg] ), 1000 )
```

### Precio US$/kg

**RI** · Razón · formato `0.00`

**Pregunta.** ¿A cuánto se vendió en promedio cada kilo?

**Fórmula.** Σ valor FOB ÷ Σ peso neto, ambos del G9 (suma de dólares sobre suma de kilos).

**Por qué así.** Es un precio promedio ponderado: un producto que vende mucho pesa más. Se calcula como cociente de sumas y nunca como promedio de precios, por la misma razón que el caso de las jabas del artículo agro.

**Trampa.** Promediar los precios de cada subpartida le daría el mismo peso a una que vende 5 t que a otra que vende 50 000 t. Además, si cambia la mezcla (más congelado, menos fresco) el precio promedio cambia aunque ningún precio se mueva.

```dax
Precio US$/kg =
DIVIDE ( SUM ( h_producto_peso[valor_fob] ), SUM ( h_producto_peso[peso_kg] ) )
```

### Volumen texto

**Formato** · Texto

**Pregunta.** Peso toneladas para la tarjeta («<n> mil t» o «al cierre del año»).

**Fórmula.** Peso toneladas ÷ 1 000 con el sufijo «mil t»; si no hay dato, el aviso.

**Por qué así.** Una tarjeta vacía parece un error; el aviso explica por qué no hay número.

```dax
Volumen texto =
VAR t = [Peso toneladas]
RETURN
    IF ( ISBLANK ( t ), "al cierre del año", FORMAT ( t / 1000, "#,0" ) & " mil t" )
```

### Precio texto

**Formato** · Texto

**Pregunta.** Precio US$/kg para la tarjeta, o «al cierre del año».

**Fórmula.** Precio con dos decimales y «US$/kg»; si no hay dato, el aviso.

**Por qué así.** Igual que Volumen texto.

```dax
Precio texto =
VAR p = [Precio US$/kg]
RETURN
    IF ( ISBLANK ( p ), "al cierre del año", FORMAT ( p, "0.00" ) & " US$/kg" )
```

## 3 Formato

### Color variación

**Formato** · Texto

**Pregunta.** Verde si la variación es positiva o cero; rojo si es negativa.

**Fórmula.** Condición sobre Variación %.

**Por qué así.** El color se acompaña siempre de ▲/▼ y del número, para quien no distingue rojo y verde.

```dax
Color variación =
IF ( [Variación %] >= 0, "#2E7D32", "#C62828" )
```

### Variación texto

**Formato** · Texto

**Pregunta.** La variación con flecha («▲ 15,4 %»).

**Fórmula.** Flecha según el signo + valor absoluto con un decimal.

**Por qué así.** La flecha comunica la dirección sin depender del color.

```dax
Variación texto =
VAR v = [Variación %]
RETURN
    IF ( ISBLANK ( v ), BLANK (), IF ( v >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( v ), "0.0%" ) )
```

### SVG Cultivo

**Formato** · Texto

**Pregunta.** Ficha visual de cada cultivo: ícono, valor, variación, precio y participación.

**Fórmula.** Arma una imagen SVG con las medidas del cultivo y la entrega como dirección de imagen (ImageUrl).

**Por qué así.** Power BI gratuito no admite visuales de AppSource; una imagen SVG generada por DAX permite una ficha propia con los íconos del sitio. Los % y # se escapan (%25, %23) para que la dirección sea válida.

<details><summary>DAX</summary>

```dax
VAR cultivo = SELECTEDVALUE ( d_cultivo[cultivo] )
VAR icono = SWITCH ( cultivo, "Uva", "<path d='M12 6.8V3M12 4.5c1.4-1.3 3.4-1.4 5-.3'/><circle cx='8' cy='9' r='1.9'/><circle cx='12' cy='9' r='1.9'/><circle cx='16' cy='9' r='1.9'/><circle cx='10' cy='12.8' r='1.9'/><circle cx='14' cy='12.8' r='1.9'/><circle cx='12' cy='16.6' r='1.9'/>", "Arándano", "<circle cx='12' cy='13.5' r='7'/><path d='M9 8.2 10 5.6l2 1.6 2-1.6 1 2.6'/><path d='M8.6 15.2a3.6 3.6 0 0 0 2.2 1.9'/>", "Palta", "<path d='M12 3c-2.6 0-4.1 3-5 6.5C6 13.3 5 14.8 5 16.6a7 7 0 0 0 14 0c0-1.8-1-3.3-2-7.1C16.1 6 14.6 3 12 3z'/><circle cx='12' cy='15.8' r='2.8'/>", "Mango", "<path d='M5.2 17.8C3.4 13.6 5.6 7.6 10.6 5.6c4.4-1.8 8.6.4 8.9 4.6.4 5.4-4.6 10.4-9.8 10.8-2.2.2-3.7-.9-4.5-3.2z'/><path d='M16.4 6.4c.2-1.6 1.4-2.8 3.2-3 .1 1.6-1.1 2.8-3.2 3'/>", "Cacao", "<path d='M12 2.5c3.4 2.5 5 6 5 9.5s-1.6 7-5 9.5c-3.4-2.5-5-6-5-9.5s1.6-7 5-9.5z'/><path d='M12 3v18M9.6 5.6c-.9 4-.9 8.8 0 12.8M14.4 5.6c.9 4 .9 8.8 0 12.8'/>", "Café", "<path d='M7.4 4.6c4-2.6 10 .4 11.6 5.4s-1 9.6-5 10.1S4.4 18 3.5 13.5 4.4 6.5 7.4 4.6z'/><path d='M7.6 5.2c2.6 3.4 1.6 6 4.1 8.6s5.1 3 5.6 6'/>", "Banano", "<path d='M4.5 6.5c.8 7.2 6.2 11.8 13.6 10.8 1.4-.2 2.4-.9 2.9-1.9-6 .4-11-3.1-13.6-9.4z'/><path d='M4.5 6.5 4 4.5M7.4 6c1.6 4.8 5.2 8 10.3 9'/>", "Limón", "<circle cx='12' cy='12' r='8.5'/><circle cx='12' cy='12' r='5.5'/><path d='M12 6.5v11M6.5 12h11M8.1 8.1l7.8 7.8M15.9 8.1l-7.8 7.8'/>", "Mandarina", "<circle cx='12' cy='12' r='8.5'/><circle cx='12' cy='12' r='5.5'/><path d='M12 6.5v11M6.5 12h11M8.1 8.1l7.8 7.8M15.9 8.1l-7.8 7.8'/>", "Naranja", "<circle cx='12' cy='12' r='8.5'/><circle cx='12' cy='12' r='5.5'/><path d='M12 6.5v11M6.5 12h11M8.1 8.1l7.8 7.8M15.9 8.1l-7.8 7.8'/>", "Espárrago", "<path d='M12 21V9M12 9c-1.6-1.4-1.6-4.6 0-6 1.6 1.4 1.6 4.6 0 6M9.6 12.5 12 14l2.4-1.5M9.8 16.5 12 18l2.2-1.5'/><path d='M7 21h10'/>", "<path d='M12 20v-8M12 12C12 8.5 9.5 6 5.5 6c0 3.5 2.5 6 6.5 6M12 10.5c0-3 2-5.5 6-5.5 0 3-2 5.5-6 5.5'/><path d='M5 20.5h14'/>" )
VAR color = SWITCH ( cultivo, "Uva", "#6A1B9A", "Arándano", "#283593", "Palta", "#558B2F", "Mango", "#D99A00", "Cacao", "#5D4037", "Café", "#6D4C41", "Banano", "#C79100", "#2E7D32" )
VAR fob = [Exportación millones US$]
VAR variacion = [Variación %]
VAR color_var = IF ( variacion >= 0, "#2E7D32", "#C62828" )
VAR precio = IF ( ISBLANK ( [Precio US$/kg] ), "precio al cierre del año", FORMAT ( [Precio US$/kg], "0.00" ) & " US$/kg" )
VAR svg =
    "<svg xmlns='http://www.w3.org/2000/svg' width='440' height='84' viewBox='0 0 440 84'>"
        & "<rect x='1' y='1' width='438' height='82' rx='12' fill='#FFFFFF' stroke='#E8E4D8'/>"
        & "<rect x='1' y='1' width='9' height='82' rx='4' fill='" & color & "'/>"
        & "<rect x='16' y='18' width='48' height='48' rx='12' fill='" & color & "' fill-opacity='0.12'/>"
        & "<g transform='translate(22 24) scale(1.5)' fill='none' stroke='" & color & "' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>" & icono & "</g>"
        & "<text x='80' y='36' font-family='Segoe UI' font-size='18' font-weight='700' fill='#1B3A1B'>" & cultivo & "</text>"
        & "<text x='80' y='62' font-family='Segoe UI' font-size='13' fill='#5D6B4E'>" & precio & " · " & FORMAT ( [Participación %], "0.0%" ) & " del agro</text>"
        & "<text x='424' y='38' text-anchor='end' font-family='Segoe UI' font-size='22' font-weight='700' fill='" & color & "'>" & FORMAT ( fob, "#,0.0" ) & " M</text>"
        & "<text x='424' y='62' text-anchor='end' font-family='Segoe UI' font-size='13' font-weight='600' fill='" & color_var & "'>" & IF ( ISBLANK ( variacion ), "", IF ( variacion >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( variacion ), "0.0%" ) ) & "</text>"
        & "</svg>"
RETURN
    IF ( ISBLANK ( fob ), BLANK (), "data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( svg, "%", "%25" ), "#", "%23" ) )
```

</details>

## 4 Empresas

### Exportación empresa US$

**RI** · Suma · formato `#,0`

**Pregunta.** ¿Cuánto exportó cada empresa en el sector agropecuario no tradicional?

**Fórmula.** Suma del valor FOB del cuadro «principales empresas por sector» del anuario SUNAT.

**Por qué así.** SUNAT publica las 10 primeras y el RESTO, y la suma cuadra al dólar con su total (control Q01). Es la única cifra oficial por empresa; no dice qué cultivo vende cada una.

```dax
Exportación empresa US$ =
SUM ( h_empresa_agro[valor_fob] )
```

### Exportación empresa millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** Exportación empresa US$ en millones.

**Fórmula.** Exportación empresa US$ ÷ 1 000 000.

**Por qué así.** Misma escala que el resto del tablero.

```dax
Exportación empresa millones US$ =
DIVIDE ( [Exportación empresa US$], 1e6 )
```

### Top 10 millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** La venta de cada una de las 10 primeras, sin la fila RESTO.

**Fórmula.** Exportación empresa millones US$, en blanco cuando la fila es RESTO.

**Por qué así.** RESTO suma cientos de empresas; en un gráfico de barras aplastaría a las diez que se quieren comparar.

```dax
Top 10 millones US$ =
IF ( SELECTEDVALUE ( d_empresa[id_empresa] ) = "RESTO", BLANK (), [Exportación empresa millones US$] )
```

### Puesto

**RI** · Posición · formato `0`

**Pregunta.** ¿En qué lugar del ranking agro quedó la empresa ese año?

**Fórmula.** El rango que publica SUNAT (MIN para que una empresa unificada muestre su mejor puesto).

**Por qué así.** Se usa el puesto de la fuente, no uno recalculado, para que coincida con lo que cualquiera ve en SUNAT.

```dax
Puesto =
MIN ( h_empresa_agro[rango] )
```

### Participación empresa %

**RI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué parte de toda la agroexportación hizo esta empresa?

**Fórmula.** Exportación de la empresa ÷ exportación de todas las empresas (incluido RESTO).

**Por qué así.** El total incluye RESTO, así que el denominador es el sector completo y no solo el top 10.

```dax
Participación empresa % =
DIVIDE ( [Exportación empresa US$], CALCULATE ( [Exportación empresa US$], ALL ( d_empresa ) ) )
```

### Top 10 % del agro

**KRI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué tan concentrado está el sector? Parte del agro que hacen las 10 primeras.

**Fórmula.** Exportación de todas menos RESTO ÷ exportación total.

**Por qué así.** La concentración es un resultado de todo el sector: si sube, pocas empresas pesan más y el riesgo de que el país dependa de ellas también.

```dax
Top 10 % del agro =
DIVIDE (
    CALCULATE ( [Exportación empresa US$], d_empresa[id_empresa] <> "RESTO" ),
    CALCULATE ( [Exportación empresa US$], ALL ( d_empresa ) )
)
```

### Líder del año

**Formato** · Texto

**Pregunta.** ¿Qué empresa ocupó el puesto 1?

**Fórmula.** La empresa cuyo rango es 1 en el año elegido.

**Por qué así.** Respuesta directa para la tarjeta, sin obligar a buscar en la tabla.

```dax
Líder del año =
VAR lider = FILTER ( ALL ( d_empresa ), CALCULATE ( MIN ( h_empresa_agro[rango] ) ) = 1 )
RETURN
    MAXX ( lider, d_empresa[empresa] )
```

### Total agro empresas millones US$

**KRI** · Suma · formato `#,0.0`

**Pregunta.** Total del sector según el cuadro de empresas.

**Fórmula.** Exportación empresa millones US$ sin filtro de empresa.

**Por qué así.** Denominador visible: permite comprobar a mano cualquier participación.

```dax
Total agro empresas millones US$ =
CALCULATE ( [Exportación empresa millones US$], ALL ( d_empresa ) )
```

### Exportación empresa a destino millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto exportó la empresa a cada país?

**Fórmula.** Suma del cuadro «principales exportadores no tradicionales por país» ÷ 1 000 000.

**Por qué así.** Es el único cruce oficial empresa × destino. Incluye todos los sectores, por eso el tablero filtra las empresas que alguna vez estuvieron en el ranking agro (es_agro).

**Trampa.** Una empresa agro puede exportar también otros productos a ese país: es una aproximación, no solo agro.

```dax
Exportación empresa a destino millones US$ =
DIVIDE ( SUM ( h_empresa_pais[valor_fob] ), 1e6 )
```

## 5 Mercados

### Exportación a destino millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto compró cada país de los cultivos elegidos?

**Fórmula.** Suma del cuadro «principales subpartidas no tradicionales por país» ÷ 1 000 000.

**Por qué así.** Permite ver la dependencia de un mercado por cultivo (p. ej. cuánto de la palta va a Europa).

**Trampa.** SUNAT publica solo las principales subpartidas de cada país: la suma no llega al total agro. Sirve para comparar destinos entre sí, no para cuadrar con el total.

```dax
Exportación a destino millones US$ =
DIVIDE ( SUM ( h_producto_pais[valor_fob] ), 1e6 )
```

### Participación destino %

**RI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué parte de lo exportado fue a cada país?

**Fórmula.** Venta al país ÷ venta a todos los países (ALL sobre d_pais).

**Por qué así.** Mide la concentración de mercados: depender de uno solo expone a sus aranceles y a su demanda.

```dax
Participación destino % =
DIVIDE ( SUM ( h_producto_pais[valor_fob] ), CALCULATE ( SUM ( h_producto_pais[valor_fob] ), ALL ( d_pais ) ) )
```

### Países de destino

**RI** · Conteo · formato `0`

**Pregunta.** ¿A cuántos países se vendió?

**Fórmula.** Conteo de países distintos con valor mayor que cero.

**Por qué así.** La diversificación es un resultado del sector; más destinos, menos riesgo de un solo mercado.

```dax
Países de destino =
CALCULATE ( DISTINCTCOUNT ( h_producto_pais[pais] ), h_producto_pais[valor_fob] > 0 )
```

### Principal destino

**Formato** · Texto

**Pregunta.** País que más compró y su parte («<país> · <n> %»).

**Fórmula.** TOPN 1 por venta al destino, con su participación.

**Por qué así.** Responde en una línea la pregunta más frecuente sobre mercados.

```dax
Principal destino =
VAR top = TOPN ( 1, FILTER ( ALL ( d_pais ), [Exportación a destino millones US$] > 0 ), [Exportación a destino millones US$], DESC )
RETURN
    MAXX ( top, d_pais[pais] ) & " · " & FORMAT ( MAXX ( top, [Participación destino %] ), "0%" )
```

## 6 Piura (Paita)

### Paita total millones US$

**KRI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto se exportó por la aduana de Paita en el año, de todos los sectores?

**Fórmula.** Valor FOB de la aduana PAITA, fila anual (trimestre 0) ÷ 1 000 000.

**Por qué así.** Paita es el puerto de Piura y la mejor cifra oficial disponible para la región. El cuadro trae el año y los trimestres; se usa solo la fila anual para no contar dos veces.

**Trampa.** Paita no es igual a Piura: por Paita sale carga de Tumbes, Lambayeque o Cajamarca, y fruta de Piura puede salir por el Callao. Además incluye pesca y minería.

```dax
Paita total millones US$ =
DIVIDE ( CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] = 0 ), 1e6 )
```

### Paita trimestral millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cómo se reparte el año de Paita por trimestre?

**Fórmula.** Valor FOB de PAITA en las filas de trimestre 1 a 4.

**Por qué así.** Muestra la estacionalidad del puerto: en 2025 el cuarto trimestre (campaña de uva) sumó 2 059 de 5 283 M, casi el 40 %, y el primero fue el más bajo.

```dax
Paita trimestral millones US$ =
DIVIDE ( CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] > 0 ), 1e6 )
```

### Peso de Paita en el Perú %

**KRI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué parte de toda la exportación peruana sale por Paita?

**Fórmula.** Paita anual ÷ todas las aduanas, anual.

**Por qué así.** Pone a Piura en escala nacional con un dato oficial y comparable entre años.

```dax
Peso de Paita en el Perú % =
DIVIDE (
    CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] = 0 ),
    CALCULATE ( SUM ( h_aduana[valor_fob] ), ALL ( d_aduana ), h_aduana[trimestre] = 0 )
)
```

### Paita agro millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto de los principales productos agro sale por Paita?

**Fórmula.** Suma del cuadro «principales productos por aduana», aduana PAITA ÷ 1 000 000.

**Por qué así.** Acerca la cifra de Paita al agro: separa uva, mango o banano de la pesca y otros sectores.

**Trampa.** Son los principales productos de la aduana, no todos: es un piso, no el total agro de Paita.

```dax
Paita agro millones US$ =
DIVIDE ( CALCULATE ( SUM ( h_producto_aduana[valor_fob] ), d_aduana[aduana] = "PAITA" ), 1e6 )
```

## 7 Ranking por cultivo

### Ranking millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto exportó cada empresa del top 10 de un cultivo?

**Fórmula.** Valor FOB publicado por Redagrícola / Fresh Fruit Perú ÷ 1 000 000.

**Por qué así.** SUNAT no publica empresa × cultivo; esta fuente secundaria sí, con base en las declaraciones de aduanas. Se transcribe a mano y se valida contra las sumas que imprime la propia fuente.

```dax
Ranking millones US$ =
DIVIDE ( SUM ( h_ranking_cultivo[valor_fob] ), 1e6 )
```

### Ranking año anterior millones US$

**Cálculo** · Suma · formato `#,0.0`

**Pregunta.** Venta de la empresa en el cultivo el año anterior, según la misma fuente.

**Fórmula.** Valor FOB del año anterior publicado ÷ 1 000 000.

**Por qué así.** Base de la variación; viene de la misma publicación para que ambos años usen el mismo criterio.

```dax
Ranking año anterior millones US$ =
DIVIDE ( SUM ( h_ranking_cultivo[valor_fob_anterior] ), 1e6 )
```

### Ranking variación %

**RI** · Variación · formato `0.0%`

**Pregunta.** ¿Cuánto creció la empresa (o el top 10) en ese cultivo?

**Fórmula.** (Σ valor − Σ valor anterior) ÷ Σ valor anterior.

**Por qué así.** Cociente de sumas: para el top 10 da el crecimiento conjunto ponderado por tamaño, no el promedio de las variaciones (que inflaría a una empresa pequeña que duplicó ventas).

**Trampa.** Una empresa nueva en el top 10 no tiene año anterior: aporta valor pero no base.

```dax
Ranking variación % =
DIVIDE (
    SUM ( h_ranking_cultivo[valor_fob] ) - SUM ( h_ranking_cultivo[valor_fob_anterior] ),
    SUM ( h_ranking_cultivo[valor_fob_anterior] )
)
```

### Ranking toneladas

**RI** · Suma · formato `#,0`

**Pregunta.** ¿Cuántas toneladas exportó cada empresa en el cultivo?

**Fórmula.** Volumen publicado (kg) ÷ 1 000.

**Por qué así.** Junto al valor permite ver quién vende más caro y quién más volumen.

```dax
Ranking toneladas =
DIVIDE ( SUM ( h_ranking_cultivo[volumen_kg] ), 1000 )
```

### Ranking precio US$/kg

**RI** · Razón · formato `0.00`

**Pregunta.** ¿A cuánto vendió cada empresa el kilo de ese cultivo?

**Fórmula.** Σ valor ÷ Σ kilos de la misma fuente.

**Por qué así.** Mismo criterio que Precio US$/kg: cociente de sumas, nunca promedio de precios.

**Trampa.** Diferencias de precio entre empresas mezclan variedad, calibre, destino y fecha de venta.

```dax
Ranking precio US$/kg =
DIVIDE ( SUM ( h_ranking_cultivo[valor_fob] ), SUM ( h_ranking_cultivo[volumen_kg] ) )
```

### Ranking % del cultivo

**RI** · Proporción · formato `0.0%`

**Pregunta.** ¿Qué parte del cultivo exportó la empresa?

**Fórmula.** Valor de la empresa ÷ total del cultivo publicado por la MISMA fuente (calculado en el ETL).

**Por qué así.** Los totales de Redagrícola no son los de SUNAT (mango 2023: 408 frente a 255 M). Dividir entre el total de SUNAT mezclaría dos criterios y daría porcentajes falsos; por eso numerador y denominador salen de la misma publicación (D-010).

```dax
Ranking % del cultivo =
SUM ( h_ranking_cultivo[part_cultivo] )
```

### Total del cultivo millones US$

**KRI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto exportó el cultivo en total, según la fuente del ranking?

**Fórmula.** Total del cultivo publicado por Redagrícola ÷ 1 000 000.

**Por qué así.** Denominador visible del % de cada empresa, para que se pueda comprobar a mano.

```dax
Total del cultivo millones US$ =
DIVIDE ( MAX ( h_ranking_cultivo[total_cultivo_fob] ), 1e6 )
```

### Líder del cultivo

**Formato** · Texto

**Pregunta.** Empresa en el puesto 1 del cultivo y su parte («Camposol · 14 %»).

**Fórmula.** Empresa con puesto 1 y su % del cultivo; pide elegir un cultivo si hay varios.

**Por qué así.** Un líder solo tiene sentido dentro de un cultivo: sumar puestos de varios cultivos no significa nada.

```dax
Líder del cultivo =
VAR lider = CALCULATE ( MAX ( h_ranking_cultivo[empresa] ), h_ranking_cultivo[puesto] = 1 )
VAR parte = CALCULATE ( SUM ( h_ranking_cultivo[part_cultivo] ), h_ranking_cultivo[puesto] = 1 )
RETURN
    IF ( HASONEVALUE ( h_ranking_cultivo[cultivo] ), lider & " · " & FORMAT ( parte, "0%" ), "elige un cultivo" )
```

### Cambio de puesto

**Formato** · Texto

**Pregunta.** ¿Subió, bajó o entró nueva la empresa al top 10?

**Fórmula.** Puesto anterior − puesto actual: ▲ n si subió, ▼ n si bajó, «nuevo» si no estaba.

**Por qué así.** El movimiento en el ranking cuenta más que el puesto solo: muestra quién gana terreno.

```dax
Cambio de puesto =
VAR ahora = MIN ( h_ranking_cultivo[puesto] )
VAR antes = MIN ( h_ranking_cultivo[puesto_anterior] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( antes ), "nuevo",
        antes > ahora, "▲ " & ( antes - ahora ),
        antes < ahora, "▼ " & ( ahora - antes ),
        "="
    )
```

### Año del ranking

**Formato** · Texto

**Pregunta.** Años que compara el ranking («2023 vs 2022»).

**Fórmula.** Año del ranking y el anterior.

**Por qué así.** Deja claro que el ranking por cultivo no es del año en curso (la fuente es de 2024).

```dax
Año del ranking =
VAR a = MAX ( h_ranking_cultivo[anio] )
RETURN
    a & " vs " & ( a - 1 )
```

### Top fruta fresca millones US$

**RI** · Suma · formato `#,0.0`

**Pregunta.** ¿Cuánto exportaron de fruta fresca las 5 mayores empresas en 2024 y 2025?

**Fórmula.** Valor publicado por CIEN-ADEX (ya en millones).

**Por qué así.** Actualiza el ranking a 2024–2025, aunque sin abrirlo por cultivo, que la fuente no publica.

```dax
Top fruta fresca millones US$ =
SUM ( h_top_fruta_fresca[valor_musd] )
```

### Producto principal

**Formato** · Texto

**Pregunta.** ¿Qué fruta vende sobre todo cada empresa del top 5 y cuánto pesa en sus ventas?

**Fórmula.** Producto principal y su % publicado por CIEN-ADEX.

**Por qué así.** Da el cruce empresa × cultivo más reciente que existe en fuente pública, aunque sea parcial.

```dax
Producto principal =
VAR p = MAX ( h_top_fruta_fresca[producto_principal] )
VAR s = MAX ( h_top_fruta_fresca[part_producto_principal] )
RETURN
    IF ( ISBLANK ( p ), "sin detalle en la fuente", p & " · " & FORMAT ( s, "0%" ) & " de sus ventas" )
```

## 6 Piura (Paita)

### Piura región fruta fresca

**KRI** · Texto

**Pregunta.** ¿Cuánta fruta fresca exportó la región Piura y en qué puesto quedó?

**Fórmula.** Valor y puesto de Piura en la tabla regional de CIEN-ADEX (fuente secundaria, D-010).

**Por qué así.** Es el único dato público por región de origen (no por aduana). Se muestra tal cual lo publica la fuente y solo para los años que publica; los demás años dicen «sin dato público».

```dax
Piura región fruta fresca =
VAR v = CALCULATE ( SUM ( h_region_fruta[valor_musd] ), h_region_fruta[region] = "Piura" )
VAR p = CALCULATE ( MIN ( h_region_fruta[puesto] ), h_region_fruta[region] = "Piura" )
RETURN
    IF ( ISBLANK ( v ), "sin dato público ese año", FORMAT ( v, "#,0" ) & " M US$ · " & p & ".ª región" )
```

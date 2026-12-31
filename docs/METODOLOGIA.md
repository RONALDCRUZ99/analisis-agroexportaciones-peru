# Metodología · de la fuente al tablero

> Documento de entrada: cómo se consiguen, limpian, validan, modelan y muestran los datos, y por qué se decidió así.
> Detalle de cada pieza: [fichas de indicadores](INDICADORES.md) · [diccionario](DICCIONARIO.md) ·
> [calidad](CALIDAD.md) · [empresas](EMPRESAS.md) · [decisiones](DECISIONES.md) · [hallazgos](HALLAZGOS.md).

## 1. Las preguntas

El tablero responde cinco preguntas de una gerencia comercial agroexportadora (plan 0):

| # | Pregunta | Página |
|---|---|---|
| P1 | ¿Qué cultivos crecen, cuánto pesan en el agro y en qué meses se juega cada campaña? | Cultivos |
| P2 | ¿A qué países vendemos y cuánto dependemos de cada uno? | Mercados |
| P3 | ¿Qué empresas lideran el sector y qué tan concentrado está? | Empresas |
| P4 | ¿Quién lidera cada cultivo? | Ranking por cultivo |
| P5 | ¿Cuánto pesa Piura y su puerto, Paita? | Piura (Paita) |

## 2. Fuentes

Solo fuentes públicas, citadas y con fecha de corte ([D-001](DECISIONES.md)). Cada archivo descargado queda en
`data/public/fuentes.json` con su URL, tamaño, huella SHA-256 y fecha: así cualquiera comprueba que el análisis se
hizo sobre los mismos archivos (**linaje**).

| Fuente | Qué aporta | Frecuencia | Cómo se obtiene |
|---|---|---|---|
| **SUNAT · Anuario de Comercio Exterior** (ediciones 2010–2025, 10 cuadros) | Empresas por sector, productos, países destino, aduanas | Anual (años 2009–2025) | Descarga automática |
| **SUNAT · cuadro G7** «principales subpartidas» | Valor FOB **por mes** desde 2005 hasta el último mes cerrado | Mensual | Descarga automática |
| **SUNAT · cuadro G9** «según subpartida nacional» | Todas las subpartidas con **peso neto** → precio por kilo | Anual | Descarga automática |
| **BCRP · BCRPData**, serie PN38830BM | Agroexportación no tradicional mensual (millones US$), contraste oficial | Mensual | API JSON pública |
| **Redagrícola** / Fresh Fruit Perú (nov. 2024) | Top 10 de empresas en 6 frutas frescas, 2023 vs 2022 | Por edición | Transcripción manual validada |
| **CIEN-ADEX** (mar. 2025 y mar. 2026) | Top 5 de fruta fresca 2024–2025 y fruta fresca por región | Por edición | Transcripción manual validada |

**Por qué estas y no otras.**
- SUNAT es la fuente primaria: las cifras salen de las declaraciones de aduanas.
- El BCRP sirve para contrastar.
- Las fuentes secundarias cubren el único hueco que SUNAT no publica en abierto, el cruce **empresa × cultivo**
  ([D-010](DECISIONES.md)).
- Se descartaron Aduanet, porque tiene CAPTCHA ([D-008](DECISIONES.md)), y los portales gob.pe, que bloquean a
  los clientes automáticos ([D-004](DECISIONES.md)).
- Nunca se suplanta un navegador: el ETL se identifica con su propio User-Agent.

## 3. El proceso de datos (ETL)

Arquitectura en tres capas (*medallón*): **bronce** = el archivo tal cual llega; **plata** = tablas limpias;
**oro** = tablas listas para el tablero. Solo la capa oro va a git; bronce y plata se regeneran.

```mermaid
flowchart LR
  subgraph Fuentes
    A[SUNAT anuarios<br/>10 cuadros × 16 ediciones]
    B[SUNAT G7 / G9]
    C[BCRP API]
    D[Redagrícola · CIEN-ADEX<br/>PDF]
  end
  A -->|etl.extraer| R[(bronce<br/>data/raw)]
  B -->|etl.mensual| R
  C -->|etl.bcrp| O
  D -->|transcripción a mano| S[data/secundarias]
  R -->|etl.leer| P[(plata<br/>data/interim)]
  P -->|etl.empresas<br/>etl.productos| P
  P -->|etl.oro| O[(oro<br/>data/public/oro)]
  S -->|etl.secundarias| O
  P -->|etl.calidad| Q[CALIDAD.md]
  O -->|raw.githubusercontent.com| PBI[Power BI]
  O -->|compilación| WEB[Tablero web]
```

| Paso | Módulo | Qué hace | Por qué así |
|---|---|---|---|
| 1 | `etl.extraer` | Lee el índice de cada anuario, encuentra los cuadros **por su título** y los descarga con una pausa de 1 s | La numeración de los cuadros cambia entre ediciones; el título no. Si la huella coincide, no vuelve a bajar |
| 2 | `etl.mensual` | Descarga G7 y G9, rellena la subpartida a 10 dígitos y deja solo el agro | Excel convierte «0806100000» en número y se pierde el 0. Los títulos dicen «miles de US$» y «toneladas», pero las celdas vienen en US$ y kg; se comprobó contra el anuario (arándano 2025 = 2 438 M) |
| 3 | `etl.bcrp` | Trae la serie mensual del BCRP | Contraste independiente del total agro |
| 4 | `etl.leer` | Convierte cada cuadro en una tabla larga: edición, cuadro, grupo, rango, elemento, año, valor | Los cuadros comparten un patrón (cabecera con dos años, filas Total y RESTO, notas). El lector se guía por ese patrón y no por posiciones fijas, porque las columnas se corren |
| 5 | `etl.empresas` | Une las variantes de una misma empresa ([D-006](DECISIONES.md)) | SUNAT publica la razón social, no el RUC. Detalle abajo |
| 6 | `etl.productos` | Clasifica cada subpartida en **cultivo** y **presentación** ([D-007](DECISIONES.md)) | Detalle abajo |
| 7 | `etl.oro` | Arma el modelo en estrella; cada año sale de **su propia edición** | Cada edición repite el año anterior: tomarlo dos veces lo duplicaría |
| 8 | `etl.secundarias` | Valida la transcripción de las fuentes secundarias y enlaza las empresas al padrón | Detalle abajo |
| 9 | `etl.calidad` | Corre las reglas Q01–Q04 y escribe [CALIDAD.md](CALIDAD.md) | Si algo no cuadra, no se publica |

### 3.1 Unificación de empresas (D-006)

La misma empresa aparece como «CAMPOSOL S.A.», «CAMPOSOL S A» o con una tilde mal codificada. Además, si cambia de
razón social, su historia se parte: Virú aparecía con US$ 0 en 2024. Para unirlas hay dos reglas **objetivas**,
sin juicio humano:

- **R1 · mismo nombre normalizado.** Se pasa a mayúsculas y se quitan tildes, puntuación y forma societaria
  (S.A.C., S.R.L.…).
- **R2 · puente entre ediciones.** Cada edición repite el año anterior. Si un nombre viejo desaparece y uno nuevo
  aparece con **exactamente el mismo valor al centavo**, es la misma empresa.

Los nombres solo parecidos, sin puente, no se unen. Las personas naturales van a un único código `PN`, sin nombre
(Ley 29733). Resultado: 99,85 % de consistencia entre ediciones (Q04).

### 3.2 De subpartida a cultivo (D-007)

Una subpartida dice «mango congelado», pero la pregunta es por el **mango**. Por eso cada código de 10 dígitos se
clasifica con los prefijos del Sistema Armonizado, y **gana el prefijo más largo que coincide**. Así el mango
fresco, el congelado y la conserva suman al mismo cultivo.

Lo que no está en la tabla cae en «Otros agro (cap. XX)», para que nada se pierda. El alcance agro son los
capítulos 01–24, sin pesca ni sus derivados. Validación: esta definición cubre entre el 96,2 % y el 99,9 % del
total agropecuario no tradicional que publica SUNAT (2010–2025).

### 3.3 Fuentes secundarias (D-010)

Las tablas de los PDF se copian a mano en `data/secundarias/`, con fuente y página. Una copia a mano se equivoca,
así que el ETL comprueba:

1. Los puestos van de 1 a 10, sin huecos.
2. El orden sigue el valor.
3. Cada top 10 suma lo que la fuente imprime como «Suma Top 10». La tolerancia es de 10 unidades, porque la fuente
   redondea cada fila y un dígito mal copiado movería la suma en decenas o más.
4. El top 10 no supera el total del cultivo.

Las pruebas (`tests/test_secundarias.py`) confirman que un dígito cambiado o dos puestos invertidos se detectan.

Una errata de la propia fuente (el volumen del top 10 de uva, impreso sin su primer dígito) queda documentada y no
se «corrige». Las empresas se enlazan al padrón SUNAT con la misma normalización de R1: se enlazaron 42 de 50.

### 3.4 Reglas de calidad

| Regla | Qué comprueba | Resultado |
|---|---|---|
| Q01 · Cuadre | En cada cuadro, edición, grupo y año, la suma de las filas (con RESTO) es igual al Total de SUNAT | 10 472 grupos con total publicado: 0 fuera de tolerancia |
| Q02 · Revisión | Un año da lo mismo en su edición y en la siguiente | 0,0 % de revisión |
| Q03 · Cobertura | Las 16 ediciones traen sus 9 cuadros (más aduanas por trimestre) y 2 años cada una | Completa |
| Q04 · Empresas | Tras unificar, una empresa vale lo mismo en ambas ediciones | 99,85 % |

Además corren 20 pruebas de `pytest` (`tests/test_etl.py` y `tests/test_secundarias.py`).

### 3.5 Automatización

GitHub Actions corre el ETL completo **el día 20 de cada mes**: extraer, transformar, calidad y pruebas
(`.github/workflows/mensual.yml`, [D-009](DECISIONES.md)). Solo publica si todo pasa y hay datos nuevos. Power BI lee
los CSV desde GitHub, así que basta pulsar **Actualizar**; el tablero web se vuelve a compilar solo con cada commit.

Las fuentes secundarias no se descargan solas: se transcriben cuando sale una edición nueva.

## 4. El modelo de datos

**Modelo en estrella:** al centro, las tablas de hechos (cifras); alrededor, las dimensiones (catálogos), por las
que se filtra. Cada filtro baja de una dimensión a sus hechos (relación uno a muchos, en un solo sentido).

```mermaid
erDiagram
  d_cultivo ||--o{ d_producto : cultivo
  d_producto ||--o{ h_producto_mensual : codigo
  d_producto ||--o{ h_producto_peso : codigo
  d_producto ||--o{ h_producto_pais : codigo
  d_producto ||--o{ h_producto_aduana : codigo
  d_pais ||--o{ h_producto_pais : pais
  d_pais ||--o{ h_empresa_pais : pais
  d_empresa ||--o{ h_empresa_agro : id_empresa
  d_empresa ||--o{ h_empresa_pais : id_empresa
  d_aduana ||--o{ h_aduana : aduana
  d_aduana ||--o{ h_producto_aduana : aduana
  d_anio ||--o{ h_producto_mensual : anio
  d_mes ||--o{ h_producto_mensual : mes
  d_anio ||--o{ h_region_fruta : anio
```

`d_anio` también filtra `h_producto_peso`, `h_agro_mensual`, `h_empresa_*`, `h_producto_pais`, `h_producto_aduana` y
`h_aduana`, y `d_mes` filtra `h_agro_mensual`. En total hay 22 relaciones, en `relationships.tmdl`.

**Por qué en estrella.**
- Un solo filtro de año y uno de cultivo gobiernan todas las páginas.
- Las medidas DAX quedan cortas, sin `LOOKUPVALUE` ni relaciones en ambos sentidos.
- Cada tabla de hechos guarda su **grano** original (mes, año, año × país…) sin mezclarlo con otros.

Las tablas del ranking secundario (`h_ranking_cultivo`, `h_top_fruta_fresca`) **no se relacionan** con `d_cultivo`
ni con `d_anio`, a propósito: sus totales no son los de SUNAT, y un filtro compartido invitaría a sumarlos con cifras
oficiales. Tienen su propio filtro en su página.

## 5. Las medidas

Las 47 medidas DAX se generan con `powerbi/generar_medidas.py`. Cada una tiene una ficha en `powerbi/fichas.py`
con su tipo (KRI, RI, Cálculo, Formato), su forma, la pregunta que responde y **por qué se calcula así**. Las
fichas completas, con su DAX, están en [INDICADORES.md](INDICADORES.md).

Tres reglas atraviesan todas las medidas:

1. **Mismo periodo.** En el año en curso se compara enero–último mes contra el mismo tramo del año anterior.
   Enero–setiembre fue el 65,6 % del agro de 2025: comparar contra el año completo inventaría una caída de un
   tercio.
2. **Cociente de sumas, nunca promedio de razones.** El precio por kilo es Σ US$ ÷ Σ kg. Promediar precios le daría
   el mismo peso a una subpartida de 5 t que a una de 50 000 t (es el caso de las jabas del artículo *Idioma de una
   agroexportadora*).
3. **Numerador y denominador de la misma fuente.** El % de una empresa en un cultivo usa el total de Redagrícola, no
   el de SUNAT (mango 2023: 408 frente a 255 M).

## 6. El diseño del tablero

| Decisión | Por qué |
|---|---|
| Lienzo 1920 × 1080; cabecera verde con ícono, título y una nota de alcance | Cada página dice de dónde salen sus datos y qué no cubre |
| Filtros a la izquierda (año y cultivos) y tarjetas arriba | Lectura en Z: contexto, resumen y luego detalle |
| Filtro de cultivos con **uva, arándano, palta y mango** por defecto ([D-008](DECISIONES.md)) | Son los cuatro principales de la fruta fresca; los demás se agregan |
| Paleta tierra y verde (tema `AgroPeru.json`), un color fijo por cultivo (uva morado, arándano azul, palta verde, mango ámbar) | El mismo cultivo tiene el mismo color en todas las páginas |
| Verde y rojo para la variación, **siempre con ▲/▼ y el número** | No depende de distinguir colores |
| Íconos propios (`powerbi/iconos.py`): retícula de 24, línea de 1,5, un solo color | El mismo trazo de los artículos de rcruzh.com; sin emojis |
| Sin cuadros de notas: la nota va en el subtítulo y su lugar lo ocupa un gráfico | Más información en el mismo espacio |
| Barras ordenadas por valor, líneas para series en el tiempo y tabla para el detalle | Cada gráfico responde una sola pregunta |
| Sin visuales de AppSource; la ficha de cultivo es un SVG generado en DAX | Funciona en Power BI Desktop gratuito |

El informe (PBIR) y el modelo (TMDL) se escriben con `powerbi/generar_informe.py` y `generar_medidas.py`, y se
validan contra los esquemas JSON oficiales de Microsoft: es **código revisable en git**, no clics.

## 7. Límites (lo que el tablero NO dice)

- **Empresa × cultivo**: solo hay ranking para 6 frutas frescas en 2023 (Redagrícola) y un top 5 de fruta fresca en
  2024–2025 (CIEN-ADEX). Para los demás cultivos y años, el dato no es público.
- **Región de origen**: el anuario trae aduanas, no regiones. Paita no es Piura: por ese puerto sale carga de otras
  regiones, y fruta de Piura puede salir por el Callao. El dato regional es el de CIEN-ADEX. No se deduce la región
  de ninguna empresa.
- **Precio y volumen del año en curso**: el peso sale del cuadro anual G9, así que llega al cerrar el año.
- **Destinos**: SUNAT publica solo las principales subpartidas por país, así que la suma no llega al total.
- **Dólares corrientes**: los valores no se ajustan por inflación.

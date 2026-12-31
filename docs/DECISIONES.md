# Decisiones

Registro de decisiones del proyecto: contexto, opción elegida y por qué. Una decisión cambiada no se borra: se
agrega otra que la corrige.

## D-001 · Solo fuentes públicas oficiales (2026-12-30)

- **Pedido del usuario:** «necesitamos fuentes públicas».
- **Decisión:** SUNAT (anuario y estadísticas de exportación), BCRP (BCRPData), MIDAGRI, UN Comtrade y NOAA.
  Rankings comerciales (Agrodata, Partida10, Zabarburu) solo como contraste, nunca como fuente.
- **Consecuencia:** el cruce empresa × producto no es público y queda como limitación declarada.

## D-002 · Tablero en Power BI (2026-12-30)

- **Decisión del usuario:** Power BI como producto principal: es el estándar del sector y complementa el tablero
  web del proyecto del dengue en el portafolio.
- **Publicación:** el `.pbix` en el repositorio, con capturas y un PDF; el modelo lee la capa oro (CSV/Parquet).

## D-003 · Alcance: Perú con foco en Piura (2026-12-30)

- **Decisión del usuario:** todo el Perú, con vistas dedicadas a Piura (mango, uva, banano orgánico, limón).

## D-004 · Descarga automática solo donde el servidor lo permite (2026-12-30)

- sunat.gob.pe y estadisticas.bcrp.gob.pe responden a un cliente identificado (User-Agent del proyecto): descarga
  automática. gob.pe y datosabiertos.gob.pe rechazan clientes automáticos (HTTP 418): descarga manual, sin
  suplantar un navegador (mismo criterio que el proyecto del dengue).

## D-005 · Personas naturales exportadoras (2026-12-30)

- Las empresas son información pública. Si una persona natural (RUC 10) aparece como exportadora, se agrega como
  «persona natural» sin nombre (Ley 29733).

## D-006 · Unificación de empresas por reglas objetivas (2026-12-30)

- **Contexto:** SUNAT publica razón social, no RUC; los cambios de nombre parten la historia de una empresa
  (Virú aparecía con US$ 0 en 2024).
- **Decisión:** dos reglas automáticas y verificables: R1 mismo nombre normalizado; R2 puente entre ediciones
  (mismo valor al centavo en el año repetido, con reemplazo real del nombre). Nombres solo parecidos no se unen.
- **Personas naturales:** SUNAT ya publica «Ley 29733 Protección de datos personales» en lugar del nombre: código
  `PN`, fuera de los rankings.
- **Verificación:** 99,85 % de consistencia entre ediciones (Q04). Detalle en [EMPRESAS.md](EMPRESAS.md).

## D-007 · Productos por cultivo y presentación (2026-12-30)

- **Decisión:** cada subpartida se clasifica por prefijo del Sistema Armonizado (el más largo gana) en un
  **cultivo** (uva, arándano, palta, mango…) y una **presentación** (fresco, congelado, conserva…). Así el mango
  fresco, congelado y en conserva suman al cultivo «Mango». Lo no listado cae en «Otros agro (cap. XX)».
- **Alcance agro:** capítulos 01–24 sin pesca ni derivados (03, 1604, 1605, 2301) ni algas. Validación: cubre
  entre el 96,2 % y el 99,9 % del total agropecuario no tradicional que publica SUNAT (2010–2025).

## D-008 · Filtro por cultivo con cuatro principales por defecto (2026-12-30)

- **Decisión del usuario:** el tablero filtra por cultivo; por defecto muestra **uva, arándano, palta y mango**
  (los cuatro principales de la fruta fresca); el resto son secundarios y se agregan con selección múltiple.
- **Implementación:** la dimensión de cultivos lleva `grupo` (Principal / Secundario / Otros agro) y `orden`, para
  que el filtro de Power BI se ordene y arranque con los principales.
- **Descartado:** consultar Aduanet (cruce empresa × producto); la consulta histórica tiene CAPTCHA y se prefirió
  no depender de descargas manuales. El ranking de empresas se muestra por sector y por país destino.

## D-009 · Actualización mensual (2026-12-30)

- **Pedido del usuario:** que los datos se actualicen mes a mes, porque las campañas van mes a mes.
- **Fuentes mensuales:** SUNAT cuadro **G7** (principales subpartidas, valor FOB por mes, 2005 al último mes cerrado)
  y BCRP (serie mensual). Anuales: SUNAT **G9** (todas las subpartidas con peso neto → precio por kilo) y el anuario
  (empresas, países, aduanas), que se refrescan solos cuando SUNAT publica el año.
- **Automatización:** GitHub Actions el día 20 de cada mes (`.github/workflows/mensual.yml`): extrae, transforma,
  corre calidad y pruebas y publica solo si todo pasa y hay datos nuevos.
- **Power BI:** lee los CSV desde GitHub (raw.githubusercontent.com); «Actualizar» trae el último mes publicado.
- **Formato:** en G7/G9 la subpartida viene como número entero (se rellena a 10 dígitos) y los títulos dicen «miles de
  US$» y «toneladas», pero las celdas están en US$ y kilos (validado contra el anuario: arándano 2025 = 2 438 M).

## D-010 · Ranking de empresas por cultivo desde fuentes secundarias (2026-12-31)

- **Problema:** de los 34 cuadros del anuario SUNAT 2025, ninguno cruza empresa × producto ni empresa × aduana; el
  dato completo está en Aduanet, con CAPTCHA (descartado en D-008).
- **Decisión del usuario (opción A):** usar fuentes **secundarias públicas** que publican ese ranking con base en las
  declaraciones de aduanas, citadas fila por fila:
  - **Redagrícola**, Panorama Agrícola nov. 2024 (datos de Fresh Fruit Perú): top 10 por especie de fruta fresca,
    **2023 vs 2022**, valor y volumen: arándano, uva, palta, mango, mandarina, banano.
  - **CIEN-ADEX**, notas de inteligencia comercial mar. 2025 y mar. 2026 (SUNAT + ADEX Data Trade): top 5 de fruta
    fresca de **2024 y 2025** con su producto principal, y fruta fresca por **región** (Piura 3.ª).
- **Transcripción:** a mano en `data/secundarias/`; `etl/secundarias.py` la valida (puestos sin huecos, orden por
  valor, cada top 10 suma lo que la fuente imprime, con tolerancia de 10 por redondeo) y enlaza 42 de 50 empresas al
  padrón SUNAT. Errata de la fuente documentada: volumen del top 10 de uva impreso sin el primer dígito.
- **Límites:** los totales por especie de Redagrícola no son los de SUNAT (2023: uva 1 793 vs 1 765 M; arándano
  1 744 vs 1 669 M; palta 1 093 vs 964 M; **mango 408 vs 255 M**). Por eso el % de cada empresa se calcula sobre el
  total de la **misma fuente**, y el tablero no mezcla estas cifras con las de SUNAT. No se deduce la región de las
  empresas: el dato de Piura es el que la fuente publica por región, no por empresa.
- **Actualización:** manual cuando salga una nueva edición (no hay descarga automática de estas fuentes).

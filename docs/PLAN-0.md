# Plan 0 · Preguntas y fuentes

> Proyecto de analítica con datos públicos del comercio exterior agrario del Perú, con foco en Piura.
> Mismo método y estándares que [Dengue en el Perú](https://github.com/RONALDCRUZ99/analisis-dengue-peru):
> CRISP-DM, capas medallón, calidad documentada, decisiones escritas, cero datos inventados.
>
> Estado: ✅ cerrado · 2026-12-30

## Preguntas

| # | Pregunta | Para quién | Fuente principal |
|---|---|---|---|
| P1 | ¿Qué productos explican el crecimiento de la agroexportación y cómo cambió la canasta? | Gerencia, estudiantes, prensa | SUNAT anuario (c. 23), BCRP |
| P2 | ¿A qué mercados vendemos y qué tan concentrados estamos? | Comercial | SUNAT anuario (c. 24, 27, 28) |
| P3 | ¿Qué empresas lideran la agroexportación, en total y por país destino? ¿Cuánto concentran? | Comercial, competencia | SUNAT anuario (c. 18, 25, 30) |
| P4 | ¿Cuál es la ventana comercial de cada fruta frente a Chile, México o Sudáfrica? | Planificación de campaña | UN Comtrade (por confirmar) |
| P5 | ¿Cómo evolucionan el precio FOB por kilo y la producción regional? ¿Afecta el Niño costero 2026 al mango y la uva de Piura? | Productores | SUNAT/MIDAGRI, SIEA, NOAA |

## Fuentes verificadas (2026-12-30)

| Fuente | Qué trae | Acceso | Estado |
|---|---|---|---|
| [SUNAT · Anuario Estadístico de Comercio Exterior](https://www.sunat.gob.pe/estad-comExt/modelo_web/anuario25.html) | 34 cuadros en Excel por año (dos años por edición): sectores, 500 productos no tradicionales, subpartidas por país, **empresas por sector (c. 18), exportadores por país destino (c. 25), 500 empresas exportadoras (c. 30)**. Valor FOB en US$ | **Automático** (sunat.gob.pe responde a clientes identificados; sin robots.txt) | ✅ Descargados c. 17, 18, 19, 23, 24, 25, 30 de 2025 |
| [SUNAT · Estadísticas de exportación (G1–G14)](https://www.sunat.gob.pe/estadisticasestudios/exportaciones.html) | Cuadros mensuales: por sector, subpartida, país, tipo y actividad del exportador | Automático | ✅ Enlaces verificados |
| [BCRP · BCRPData (API)](https://estadisticas.bcrp.gob.pe/estadisticas/series/mensuales/resultados/PN38830BM/html) | Agroexportaciones no tradicionales mensuales (desde 2012) y anuales | **Automático (JSON)** | ✅ Probado: llega hasta el último mes |
| MIDAGRI · anuario «Comercio exterior agrario» | Subpartida, valor, peso y país (2025 en Excel) | Manual: gob.pe rechaza clientes automáticos (HTTP 418) | ⚠️ Por revisar en navegador |
| MIDAGRI · SIEA | Producción, siembra, cosecha y rendimiento por región | Por revisar | ❓ |
| UN Comtrade (API) | Importaciones de EE. UU. y la UE por país de origen (competencia) | Clave gratuita, 500 consultas/día | ❓ Falta confirmar datos mensuales |
| NOAA Niño 1+2 | Anomalía del mar (ya procesada en el proyecto del dengue) | Automático | ✅ Reutilizable |

### Descartadas

| Fuente | Motivo |
|---|---|
| Boletín de comercio exterior agrario en datosabiertos.gob.pe | Congelado en 2017 |
| SUNAT «PDB Exportadores» | Es una revista anual, no una base de datos |
| Agrodata, Partida10, Zabarburu | Rankings comerciales sobre datos de SUNAT: solo para contrastar, no como fuente |

## Lo que los datos públicos permiten y lo que no

- ✅ Ranking de empresas agroexportadoras por año (c. 18) y por país destino (c. 25), con historia desde 2013.
- ✅ Productos y mercados por subpartida, con valor FOB.
- ❌ **Empresa × producto** (quién lidera el mango o la uva): SUNAT no lo publica en estos cuadros. Se declara
  como limitación; no se obtiene de sitios comerciales.
- ⚠️ Peso (kilos) por subpartida: los cuadros del anuario traen solo valor FOB; el precio por kilo necesita otra
  fuente (MIDAGRI o SUNAT mensual). Por confirmar.

## Privacidad y ética

- Las empresas exportadoras son información pública de SUNAT. Si aparece una **persona natural** (RUC 10) como
  exportadora, se muestra agregada, sin nombre (Ley 29733).
- Descargas automáticas solo de servidores que lo permiten, con un User-Agent que identifica al proyecto; nunca
  se suplanta un navegador. Lo bloqueado (gob.pe, datosabiertos.gob.pe) se descarga a mano.
- Sin información interna de ninguna empresa: solo fuentes públicas.

## Decisiones (confirmadas por el usuario)

| # | Decisión | Elegido |
|---|---|---|
| 1 | Tablero | **Power BI** como producto principal ([D-002](DECISIONES.md)) |
| 2 | Alcance | Todo el Perú, con foco en Piura ([D-003](DECISIONES.md)) |
| 3 | Repositorio | Público: `RONALDCRUZ99/analisis-agroexportaciones-peru` |
| 4 | Actualización | Anual (anuario SUNAT) + mensual (BCRP y cuadros G de SUNAT) |

Cobertura confirmada: anuarios SUNAT 2010–2025 (cada uno con dos años → serie 2009–2025), los 34 cuadros en todas
las ediciones.

## Siguiente

Plan 1 · ETL: descarga reproducible de los anuarios SUNAT 2013–2025 y de BCRP; limpieza de los cuadros (cabeceras
de varias filas, valores en US$ aunque el título diga millones), modelo dimensional (producto, país, empresa, año).

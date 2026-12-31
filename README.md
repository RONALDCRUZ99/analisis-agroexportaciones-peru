# Agroexportaciones del Perú

Analítica con datos públicos del comercio exterior agrario del Perú, con foco en Piura: qué productos crecen, a
qué mercados vendemos, qué empresas lideran y cómo se mueven precios y campañas.

**Tablero en línea:** https://analisis-agroexportaciones-peru-mgy.vercel.app · **Caso:** https://www.rcruzh.com/proyectos/agroexportaciones-peru

**Estado:** ✅ [Plan 0](docs/PLAN-0.md) preguntas y fuentes · ✅ [Plan 1](docs/PLAN-1.md) ETL · ✅ [Plan 2](docs/PLAN-2.md) análisis → [hallazgos](docs/HALLAZGOS.md) · 🔄 [Plan 3](docs/PLAN-3.md) Power BI (5 páginas; ranking por cultivo con fuentes secundarias, D-010) ([guía](docs/POWERBI.md)) · 🔄 [Plan 4](docs/PLAN-4.md) publicación web y documentación · decisiones en [docs/DECISIONES.md](docs/DECISIONES.md)

## Documentación

- [Tablero web](web/README.md): las 5 páginas del Power BI en un sitio estático, con prueba de paridad de cifras

- [Metodología](docs/METODOLOGIA.md): de la fuente al tablero (fuentes, ETL, calidad, modelo, diseño y límites)
- [Fichas de indicadores](docs/INDICADORES.md): las 47 medidas con su tipo (KRI, RI…), fórmula y por qué se calculan así

## Fuentes

- SUNAT, Anuario Estadístico de Comercio Exterior (cuadros por sector, producto, país y empresa)
- SUNAT, estadísticas mensuales de exportación
- Banco Central de Reserva del Perú, BCRPData
- Fuentes secundarias para el ranking de empresas por cultivo: Redagrícola (Fresh Fruit Perú) y CIEN-ADEX ([D-010](docs/DECISIONES.md))
- Datos listos para Power BI: [diccionario](docs/DICCIONARIO.md) · [calidad](docs/CALIDAD.md) · [empresas](docs/EMPRESAS.md)

## Principios

- Solo fuentes públicas, citadas, con fecha de corte. Cero datos inventados.
- Proceso reproducible (ETL en Python), calidad y decisiones documentadas en `docs/`.
- Descargas automáticas solo donde el servidor lo permite, identificándose como este proyecto.

Proyecto comunitario independiente. Código bajo licencia MIT; los datos conservan la licencia de su fuente.

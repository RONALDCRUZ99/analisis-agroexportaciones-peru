# Agroexportaciones del Perú

Analítica con datos públicos del comercio exterior agrario del Perú, con foco en Piura: qué productos crecen, a
qué mercados vendemos, qué empresas lideran y cómo se mueven precios y campañas.

**Estado:** ✅ [Plan 0](docs/PLAN-0.md) preguntas y fuentes · ✅ [Plan 1](docs/PLAN-1.md) ETL · ✅ [Plan 2](docs/PLAN-2.md) análisis → [hallazgos](docs/HALLAZGOS.md) · 🔄 [Plan 3](docs/PLAN-3.md) Power BI ([guía](docs/POWERBI.md)) · decisiones en [docs/DECISIONES.md](docs/DECISIONES.md)

## Fuentes

- SUNAT, Anuario Estadístico de Comercio Exterior (cuadros por sector, producto, país y empresa)
- SUNAT, estadísticas mensuales de exportación
- Banco Central de Reserva del Perú, BCRPData
- Datos listos para Power BI: [diccionario](docs/DICCIONARIO.md) · [calidad](docs/CALIDAD.md) · [empresas](docs/EMPRESAS.md)

## Principios

- Solo fuentes públicas, citadas, con fecha de corte. Cero datos inventados.
- Proceso reproducible (ETL en Python), calidad y decisiones documentadas en `docs/`.
- Descargas automáticas solo donde el servidor lo permite, identificándose como este proyecto.

Proyecto comunitario independiente. Código bajo licencia MIT; los datos conservan la licencia de su fuente.

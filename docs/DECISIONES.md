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

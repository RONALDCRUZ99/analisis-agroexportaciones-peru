# Plan 1 · ETL

> Objetivo: tablas limpias y reproducibles (capa oro) para el modelo de Power BI, desde fuentes públicas.
> Estado: ✅ cerrado · 2026-12-30

## Pasos

| # | Paso | Estado |
|---|---|---|
| 1.1 | Entorno (`.venv`, `requirements.txt`, ruff, pytest) | ✅ |
| 1.2 | Extracción de anuarios SUNAT 2010–2025: 8 cuadros por edición, elegidos por título, con manifiesto SHA-256 (`python -m etl.extraer`) | ✅ 128 archivos |
| 1.3 | Lectura de los cuadros a tablas largas (`python -m etl.leer`): 122 650 filas; calidad en [CALIDAD.md](CALIDAD.md) (`python -m etl.calidad`) | ✅ |
| 1.4 | Resolución de empresas por reglas objetivas (`python -m etl.empresas`): 2 643 nombres → 2 477 empresas; detalle en [EMPRESAS.md](EMPRESAS.md) | ✅ |
| 1.5 | Productos por cultivo y presentación (`python -m etl.productos`, D-007): 381 subpartidas; cobertura 96–99,9 % del total agro SUNAT | ✅ |
| 1.6 | Serie mensual BCRP 2012–2026 (`python -m etl.bcrp`) | ✅ 178 meses |
| 1.7 | Reglas de calidad: cuadre con totales (9 904 grupos ✅), revisiones entre ediciones (0 %), cobertura | ✅ |
| 1.8 | Capa oro en estrella (`python -m etl.oro`) + [DICCIONARIO.md](DICCIONARIO.md); filtro de cultivos (D-008) | ✅ |

## Hallazgos de la extracción

- Las 16 ediciones (2010–2025) tienen los 8 cuadros en `.xlsx` con la misma estructura.
- Cada edición trae dos años: la serie cubre 2009–2025; el año repetido entre ediciones sirve para verificar
  revisiones de SUNAT.
- El ranking agropecuario (cuadro «Principales empresas por sectores») lista las primeras empresas de cada sector.

## Cómo correrlo

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt
python -m etl.extraer     # anuarios SUNAT 2010–2025 (descarga con manifiesto SHA-256)
python -m etl.leer        # cuadros → tablas largas (data/interim)
python -m etl.empresas    # resolución de empresas (D-006)
python -m etl.productos   # cultivos y presentaciones (D-007, D-008)
python -m etl.bcrp        # serie mensual BCRP
python -m etl.oro         # capa oro para Power BI
python -m etl.calidad     # reglas Q01–Q04 → docs/CALIDAD.md
python -m pytest -q
```

## Lo aprendido

- **Leer por patrón, no por posición:** las columnas se corren entre cuadros; la fila de años es el ancla.
- **El cuadre con los totales prueba el lector:** 9 904 grupos cuadran al centavo.
- **Los datos traen su propia prueba de identidad:** el año repetido entre ediciones revela los renombres de
  empresas (mismo valor al centavo), sin depender del parecido de los nombres.
- **SUNAT ya protege a las personas naturales:** no hay que adivinar quién es persona natural.

Siguiente: **plan 2 · análisis** (hallazgos por cultivo, mercado y empresa) y **plan 3 · tablero en Power BI**.

# Plan 4 · Publicación y documentación

> Objetivo: que el tablero se vea en la web sin una cuenta de Power BI y que todo el método quede documentado.
> «Publicar en la web» de Power BI exige iniciar sesión en el servicio con una cuenta de trabajo o estudiante, y la
> opción de incrustar tiene costo; el proyecto no usa ninguna de las dos. Estado: 🔄 en curso · 2026-12-31

| # | Paso | Estado |
|---|---|---|
| 4.1 | Fichas de las 47 medidas (`powerbi/fichas.py`): tipo KRI/RI (Parmenter), forma, pregunta, fórmula, por qué, trampa y contrapeso → [INDICADORES.md](INDICADORES.md), descripción en Power BI y `data/public/indicadores.json` | ✅ |
| 4.2 | [METODOLOGIA.md](METODOLOGIA.md): fuentes, ETL, calidad, modelo, medidas, diseño y límites | ✅ |
| 4.3 | Tablero web estático (Next.js, [`web/`](../web/README.md)) con las 5 páginas del Power BI + fichas + metodología, leyendo la capa oro | ✅ |
| 4.4 | Prueba de paridad (`web/scripts/paridad.ts`): 132 comprobaciones contra un cálculo independiente sobre los CSV y las cifras de control; corre en cada compilación | ✅ |
| 4.4b | Despliegue en Vercel: https://analisis-agroexportaciones-peru-mgy.vercel.app | ✅ |
| 4.5 | Versión en GitHub con el `.pbix`, el PDF exportado y las capturas (tras la revisión 3.11) | |
| 4.6 | Caso en el portafolio: https://www.rcruzh.com/proyectos/agroexportaciones-peru (enlaza los artículos de KPI y de la agroexportadora) | ✅ |

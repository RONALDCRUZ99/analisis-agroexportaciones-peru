# Plan 3 · Tablero en Power BI

> Objetivo: tablero de agroexportaciones con filtro de cultivos (4 principales por defecto, D-008) que se actualiza
> desde GitHub cada mes (D-009). Guía paso a paso: [POWERBI.md](POWERBI.md).
> Estado: 🔄 en curso · 2026-12-31

| # | Paso | Estado |
|---|---|---|
| 3.1 | Conexión a GitHub: función `fnCargar` + una consulta por tabla (tipos explícitos, `codigo` como texto) | ✅ |
| 3.2 | Calendario (`d_anio`, `d_mes`) y orden del filtro de cultivos | ✅ |
| 3.3 | Relaciones del modelo en estrella | ✅ |
| 3.4 | Medidas (`powerbi/generar_medidas.py`): valor del G7 mensual con el año en curso, variación del mismo periodo, precio y volumen de años cerrados | ✅ |
| 3.5 | Página «Cultivos»: filtro, tarjetas, evolución anual, campaña mensual, fichas SVG | ✅ |
| 3.6 | Página «Mercados» (destinos por cultivo) | ✅ |
| 3.7 | Página «Empresas» (ranking agro y concentración) | ✅ |
| 3.8 | Página «Ranking por cultivo» (fuente secundaria, D-010) | ✅ |
| 3.9 | Página «Piura» (aduana de Paita + fruta fresca de la región) | ✅ |
| 3.10 | Íconos propios en el estilo de rcruzh.com (`powerbi/iconos.py`), sin emojis | ✅ |
| 3.11 | Revisión del usuario en Power BI Desktop | 🔄 |
| 3.12 | Publicar: `.pbix`, capturas y PDF en el repositorio | |

El informe se genera con `powerbi/generar_informe.py` (cerrar Power BI antes de correrlo).

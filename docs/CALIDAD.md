# Calidad de los datos

> Generado por `python -m etl.calidad` · 2026-12-31 · resultado: **aprobado**

## Q01 · Cuadre con los totales de SUNAT ✅

En cada cuadro, edición, grupo (sector o país) y año, la suma de las filas, incluida «RESTO», debe ser igual al
«Total» que publica SUNAT (tolerancia: US$ 1). Es la prueba de que el lector no pierde ni duplica filas.

| Cuadro | Grupos | Con total publicado | No cuadran | Diferencia máxima (US$) |
|---|---|---|---|---|
| empresas_500 | 32 | 32 | 0 | 0.0001 |
| empresas_sector | 416 | 416 | 0 | 0.0 |
| exportadores_nt_pais | 2,804 | 2,804 | 0 | 0.0 |
| paises | 32 | 32 | 0 | 0.0001 |
| productos_aduana | 602 | 602 | 0 | 0.0 |
| productos_nt | 32 | 32 | 0 | 0.0 |
| productos_sector | 416 | 416 | 0 | 0.0 |
| sectores | 160 | 128 | 0 | 0.0 |
| subpartidas_nt_pais | 6,010 | 6,010 | 0 | 0.0 |

«Sin total publicado» en `sectores`: el grupo «no tradicionales» tiene su subtotal con otro nombre (no es un error).

## Q02 · Revisiones entre ediciones ✅

Cada edición trae el año anterior. El total exportado de un año es el mismo en su edición y en la siguiente:
SUNAT no corrige las cifras totales. Lo que sí cambia son los **nombres de empresas** (ver plan 1.4).

| Año | Edición del año (US$) | Edición siguiente (US$) | Revisión % |
|---|---|---|---|
| 2010 | 35,816,815,279 | 35,816,815,279 | 0.0 |
| 2011 | 46,360,515,981 | 46,360,515,981 | 0.0 |
| 2012 | 46,377,508,492 | 46,377,508,492 | 0.0 |
| 2013 | 42,605,412,145 | 42,605,412,145 | 0.0 |
| 2014 | 38,650,626,118 | 38,650,626,118 | 0.0 |
| 2015 | 33,665,339,559 | 33,665,339,559 | 0.0 |
| 2016 | 36,321,324,455 | 36,321,324,455 | 0.0 |
| 2017 | 44,376,431,925 | 44,376,431,925 | 0.0 |
| 2018 | 48,020,379,340 | 48,020,379,340 | 0.0 |
| 2019 | 46,472,820,198 | 46,472,820,198 | 0.0 |
| 2020 | 41,782,767,014 | 41,782,767,014 | 0.0 |
| 2021 | 60,882,080,062 | 60,882,080,062 | 0.0 |
| 2022 | 63,483,634,316 | 63,483,634,316 | 0.0 |
| 2023 | 64,288,654,932 | 64,288,654,932 | 0.0 |
| 2024 | 74,372,036,069 | 74,372,036,069 | 0.0 |

## Q03 · Cobertura ✅

16 ediciones con 9 cuadros (+ aduanas por trimestre) y 2 años cada una: completa.

## Q04 · Empresas entre ediciones (informativa)

Con los nombres unificados ([EMPRESAS.md](EMPRESAS.md)), 6,042 pares empresa-año
aparecen en dos ediciones; 9 no coinciden. Causas revisadas: razones sociales
idénticas con RUC distintos que se suman (p. ej. dos «AGRICOLA SAN JOSE S.A.») y el corte del top 500, que deja fuera a
una de ellas en una edición; y un posible puente falso entre dos cooperativas cafetaleras (en revisión).

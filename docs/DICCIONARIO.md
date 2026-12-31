# Diccionario de datos · capa oro

> Carpeta `data/public/oro/` (CSV, UTF-8, coma). Modelo en estrella para Power BI. Valores FOB en **US$**
> (no en millones), salvo `h_agro_mensual`. Corte: anuarios SUNAT 2010–2025 (años 2009–2025) y BCRP a oct-2026.

## Dimensiones

| Tabla | Columna | Descripción |
|---|---|---|
| **d_cultivo** | cultivo | Uva, Arándano, Palta, Mango, Cacao… ([D-007](DECISIONES.md)) |
| | grupo | `Principal` (los 4 del filtro por defecto), `Secundario` u `Otros agro` ([D-008](DECISIONES.md)) |
| | orden | Orden del filtro: principales primero; secundarios por valor del último año |
| **d_producto** | codigo | Subpartida nacional (10 dígitos, texto: conserva los ceros a la izquierda) |
| | descripcion | Descripción arancelaria (la más reciente) |
| | cultivo | Cultivo al que pertenece → `d_cultivo` |
| | presentacion | Fresco, Congelado, Conserva y preparado, Jugo, Grano… |
| | capitulo | Capítulo del arancel (2 dígitos) |
| **d_empresa** | id_empresa | Código propio (E00001…); `PN` = personas naturales protegidas por SUNAT; `RESTO` en `h_empresa_agro` |
| | empresa | Razón social más reciente ([D-006](DECISIONES.md), [EMPRESAS.md](EMPRESAS.md)) |
| | variantes | Otros nombres con que SUNAT la publicó |
| | regla | R1 (mismo nombre normalizado) / R2 (puente entre ediciones) |
| | es_agro | Aparece alguna vez en el ranking agropecuario |
| **d_pais** | pais | País de destino, en mayúsculas y sin tildes |

## Hechos

| Tabla | Grano | Columnas | Fuente y notas |
|---|---|---|---|
| **h_producto** | año × subpartida | anio, codigo, valor_fob | SUNAT cuadro «500 principales productos no tradicionales», solo agro. Cubre 96–99,9 % del total agro |
| **h_producto_pais** | año × país × subpartida | anio, pais, codigo, valor_fob | SUNAT «principales subpartidas no tradicionales por país»: solo las primeras de cada país (no suma el total) |
| **h_empresa_agro** | año × empresa | anio, id_empresa, rango, valor_fob | SUNAT «principales empresas por sector», sector agropecuario no tradicional: las 10 primeras + `RESTO` (suma el total agro) |
| **h_empresa_pais** | año × país × empresa | anio, pais, id_empresa, valor_fob | SUNAT «principales exportadores no tradicionales por país»: todos los sectores; filtrar con `d_empresa.es_agro` |
| **h_agro_mensual** | mes | fecha, anio, mes, valor_musd | BCRP, serie PN38830BM, agroexportaciones no tradicionales en **millones** de US$ |

## Relaciones para Power BI

```
d_cultivo (cultivo) 1 ── * d_producto (cultivo) 1 ── * h_producto / h_producto_pais (codigo)
d_empresa (id_empresa) 1 ── * h_empresa_agro / h_empresa_pais (id_empresa)
d_pais (pais) 1 ── * h_producto_pais / h_empresa_pais (pais)
```

## Lo que estos datos NO tienen

- Empresa × producto (qué empresa exporta qué cultivo): no está en los cuadros públicos ([D-008](DECISIONES.md)).
- Peso (kilos) y precio por kilo: el anuario publica solo valor FOB.
- Personas naturales: SUNAT oculta su nombre (Ley 29733); van a `PN`, fuera de los rankings.

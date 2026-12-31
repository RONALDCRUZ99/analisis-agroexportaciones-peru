# Diccionario de datos · capa oro

> Carpeta `data/public/oro/` (CSV, UTF-8, coma). Modelo en estrella para Power BI. Valores FOB en **US$**
> (no en millones), salvo `h_agro_mensual`. Se actualiza solo el día 20 de cada mes ([D-009](DECISIONES.md)).
> Corte actual: SUNAT mensual a set-2026, anuarios 2010–2025 (años 2009–2025), BCRP a oct-2026.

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
| **h_producto_mensual** | año × mes × subpartida | anio, mes, codigo, valor_fob | SUNAT cuadro G7 (principales subpartidas por mes), 2005 → último mes cerrado: **campañas por cultivo** |
| **h_producto_peso** | año × subpartida | anio, codigo, valor_fob, peso_kg | SUNAT cuadro G9 (todas las subpartidas), 2005–2025: **precio por kilo** = valor_fob / peso_kg |
| **h_agro_mensual** | mes | fecha, anio, mes, valor_musd | BCRP, serie PN38830BM, agroexportaciones no tradicionales en **millones** de US$ |
| **h_aduana** | año × aduana × trimestre | anio, aduana, trimestre, valor_fob | SUNAT, exportaciones por aduana (trimestre 0 = año) |
| **h_producto_aduana** | año × aduana × subpartida | anio, aduana, codigo, valor_fob | SUNAT, principales productos por aduana (foco Piura: PAITA) |
| **h_ranking_cultivo** | año × cultivo × empresa | fuente_id, anio, cultivo, puesto, puesto_anterior, empresa, id_empresa, valor_fob(_anterior), volumen_kg(_anterior), part_cultivo, total_cultivo_fob | **Fuente secundaria** ([D-010](DECISIONES.md)): Redagrícola / Fresh Fruit Perú, top 10 de 6 frutas frescas, 2023 vs 2022. `part_cultivo` = sobre el total de la misma fuente |
| **h_top_fruta_fresca** | año × empresa | fuente_id, anio, puesto, empresa, empresa_fuente, id_empresa, valor_musd, producto_principal, part_producto_principal | **Fuente secundaria**: CIEN-ADEX, top 5 de fruta fresca 2024 y 2025. La fuente escribe distinto a la misma empresa cada año: `empresa` es el nombre unificado (normalización D-006, el del año más reciente) y `empresa_fuente` el original |
| **h_region_fruta** | año × región | fuente_id, anio, puesto, region, valor_musd, volumen_mil_t, precision | **Fuente secundaria**: CIEN-ADEX, fruta fresca por región (top 3; 2025 redondeado a mil millones con 1 decimal) |
| **d_fuente_secundaria** | fuente | fuente_id, titulo, editor, fecha_publicacion, url, paginas, base_de_datos | Cita completa de cada fuente secundaria |

## Relaciones para Power BI

```
d_cultivo (cultivo) 1 ── * d_producto (cultivo) 1 ── * h_producto / h_producto_pais / h_producto_mensual /
                                                     h_producto_peso / h_producto_aduana (codigo)
d_empresa (id_empresa) 1 ── * h_empresa_agro / h_empresa_pais (id_empresa)
d_pais (pais) 1 ── * h_producto_pais / h_empresa_pais (pais)
```

## Lo que estos datos NO tienen

- Empresa × producto (qué empresa exporta qué cultivo): no está en los cuadros públicos de SUNAT ([D-008](DECISIONES.md));
  se cubre en parte con fuentes secundarias ([D-010](DECISIONES.md)), solo para 6 frutas frescas y años puntuales.
- Personas naturales: SUNAT oculta su nombre (Ley 29733); van a `PN`, fuera de los rankings.

## Conexión desde Power BI (se actualiza sola)

Cada tabla se lee desde GitHub con **Obtener datos → Web**:

```
https://raw.githubusercontent.com/RONALDCRUZ99/analisis-agroexportaciones-peru/main/data/public/oro/<tabla>.csv
```

Al pulsar **Actualizar**, Power BI trae el último mes publicado por la tarea mensual.

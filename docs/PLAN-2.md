# Plan 2 · Análisis

> Objetivo: responder P1–P3 (y el foco Piura) con la capa oro, y dejar definidos los indicadores del tablero.
> Estado: ✅ cerrado · 2026-12-30

| # | Paso | Estado |
|---|---|---|
| 2.0 | Foco Piura: cuadros por aduana (anual por producto y trimestral) → `h_producto_aduana`, `h_aduana` | ✅ |
| 2.1 | Canasta por cultivo y concentración en los 4 principales (P1) | ✅ H1 |
| 2.2 | Concentración de empresas y líderes por año (P3) | ✅ H2 |
| 2.3 | Destinos de los 4 principales (P2) | ✅ H3 |
| 2.4 | Estacionalidad mensual y año en curso (BCRP) | ✅ H4 |
| 2.5 | Paita: productos, crecimiento y trimestres | ✅ H5 |
| 2.6 | [HALLAZGOS.md](HALLAZGOS.md) con gráficos y limitaciones | ✅ |

## Cómo correrlo

```bash
pip install -r requirements-analisis.txt
python -m analisis.hallazgos   # docs/figuras/31–35
```

## Indicadores para el tablero (plan 3)

| Indicador | Cálculo | Tabla |
|---|---|---|
| Exportación por cultivo | suma de `valor_fob` | h_producto + d_producto + d_cultivo |
| Crecimiento | año vs año anterior y vs 2015 | h_producto |
| Peso de los 4 principales | principales / total | h_producto + d_cultivo |
| Concentración de empresas | top 10 / total (incluye RESTO) | h_empresa_agro |
| Destinos | % por país dentro de cada cultivo | h_producto_pais |
| Estacionalidad | % del año por mes | h_agro_mensual |
| Paita | por producto y trimestre | h_producto_aduana, h_aduana |

## Lo aprendido

- **Verificar cada cifra contra su periodo:** «+17 %» era enero–octubre, no el año completo; quedó corregido.
- **Una aduana no es una región:** Paita mezcla fruta de Piura con café de otras regiones; se dice explícitamente.
- **La cobertura se mide, no se supone:** destinos cubren el 98 % de uva, arándano y palta, pero el 60 % del mango.

Siguiente: **plan 3 · tablero en Power BI**.

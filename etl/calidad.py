"""Plan 1 · Reglas de calidad sobre la capa plata del anuario (data/interim).

- Q01 Cuadre: en cada cuadro, edición, grupo y año, la suma de las filas (incluido «RESTO») = el «Total» de SUNAT.
- Q02 Revisión: el total de un año es el mismo en su edición y en la siguiente (SUNAT no corrigió cifras).
- Q03 Cobertura: las 16 ediciones tienen los 8 cuadros y dos años cada una.

Escribe data/public/calidad.json y docs/CALIDAD.md. Uso: python -m etl.calidad
"""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

import duckdb

from etl.config import CUADROS, INTERIM, PUBLIC, RAIZ, SUNAT_ANIOS

TOLERANCIA_USD = 1.0


def evaluar() -> dict:
    con = duckdb.connect()
    con.execute(f"CREATE VIEW a AS SELECT * FROM '{(INTERIM / 'anuario.parquet').as_posix()}'")
    con.execute(f"CREATE VIEW t AS SELECT * FROM '{(INTERIM / 'totales.parquet').as_posix()}'")
    cuadre = con.execute(f"""
        WITH s AS (SELECT edicion, cuadro, coalesce(grupo, 'TOTAL') g, anio, sum(valor_fob) suma FROM a GROUP BY ALL),
             tt AS (SELECT edicion, cuadro, nombre g, anio, max(valor_fob) total FROM t GROUP BY ALL)
        SELECT s.cuadro, count(*), count(tt.total), count(*) FILTER (abs(s.suma - tt.total) > {TOLERANCIA_USD}),
               coalesce(max(abs(s.suma - tt.total)), 0)
        FROM s LEFT JOIN tt USING (edicion, cuadro, g, anio) GROUP BY 1 ORDER BY 1""").fetchall()
    revision = con.execute("""
        WITH x AS (SELECT edicion, anio, valor_fob FROM t WHERE nombre = 'TOTAL' AND cuadro = 'empresas_500')
        SELECT a.anio, a.valor_fob, b.valor_fob FROM x a
        JOIN x b ON a.anio = b.anio AND a.edicion = a.anio AND b.edicion = a.anio + 1 ORDER BY 1""").fetchall()
    cobertura = con.execute(
        "SELECT edicion, count(DISTINCT cuadro), count(DISTINCT anio) FROM a GROUP BY 1 ORDER BY 1").fetchall()

    reglas = {
        "Q01_cuadre": {
            "descripcion": "Suma de filas (incl. RESTO) = Total de SUNAT, por cuadro, edición, grupo y año",
            "detalle": [{"cuadro": c, "grupos": n, "con_total": ct, "no_cuadran": nc, "max_dif_usd": round(m, 4)}
                        for c, n, ct, nc, m in cuadre],
            "aprobada": all(nc == 0 for _, _, _, nc, _ in cuadre),
        },
        "Q02_revision": {
            "descripcion": "Total del año igual en su edición y en la siguiente",
            "detalle": [{"anio": an, "edicion_mismo_anio": round(v1), "edicion_siguiente": round(v2),
                         "revision_pct": round(100 * (v2 - v1) / v1, 4)} for an, v1, v2 in revision],
            "aprobada": all(abs(v2 - v1) <= TOLERANCIA_USD for _, v1, v2 in revision),
        },
        "Q03_cobertura": {
            "descripcion": f"{len(SUNAT_ANIOS)} ediciones con {len(CUADROS)} cuadros y 2 años cada una",
            "detalle": [{"edicion": e, "cuadros": nc, "anios": na} for e, nc, na in cobertura],
            "aprobada": len(cobertura) == len(SUNAT_ANIOS) and all(nc == len(CUADROS) and na == 2 for _, nc, na in cobertura),
        },
    }
    return {"generado": datetime.now(UTC).isoformat(timespec="seconds"), "reglas": reglas,
            "aprobado": all(r["aprobada"] for r in reglas.values())}


def informe(res: dict) -> str:
    r = res["reglas"]
    filas = "\n".join(f"| {d['cuadro']} | {d['grupos']:,} | {d['con_total']:,} | {d['no_cuadran']} | {d['max_dif_usd']} |"
                      for d in r["Q01_cuadre"]["detalle"])
    rev = "\n".join(f"| {d['anio']} | {d['edicion_mismo_anio']:,} | {d['edicion_siguiente']:,} | {d['revision_pct']} |"
                    for d in r["Q02_revision"]["detalle"])
    return f"""# Calidad de los datos

> Generado por `python -m etl.calidad` · {res['generado'][:10]} · resultado: **{'aprobado' if res['aprobado'] else 'con fallas'}**

## Q01 · Cuadre con los totales de SUNAT {'✅' if r['Q01_cuadre']['aprobada'] else '❌'}

En cada cuadro, edición, grupo (sector o país) y año, la suma de las filas, incluida «RESTO», debe ser igual al
«Total» que publica SUNAT (tolerancia: US$ {TOLERANCIA_USD:.0f}). Es la prueba de que el lector no pierde ni duplica filas.

| Cuadro | Grupos | Con total publicado | No cuadran | Diferencia máxima (US$) |
|---|---|---|---|---|
{filas}

«Sin total publicado» en `sectores`: el grupo «no tradicionales» tiene su subtotal con otro nombre (no es un error).

## Q02 · Revisiones entre ediciones {'✅' if r['Q02_revision']['aprobada'] else '❌'}

Cada edición trae el año anterior. El total exportado de un año es el mismo en su edición y en la siguiente:
SUNAT no corrige las cifras totales. Lo que sí cambia son los **nombres de empresas** (ver plan 1.4).

| Año | Edición del año (US$) | Edición siguiente (US$) | Revisión % |
|---|---|---|---|
{rev}

## Q03 · Cobertura {'✅' if r['Q03_cobertura']['aprobada'] else '❌'}

{r['Q03_cobertura']['descripcion']}: {'completa' if r['Q03_cobertura']['aprobada'] else 'incompleta'}.
"""


if __name__ == "__main__":
    res = evaluar()
    (PUBLIC / "calidad.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (RAIZ / "docs" / "CALIDAD.md").write_text(informe(res), encoding="utf-8")
    for k, v in res["reglas"].items():
        print(f"{'✓' if v['aprobada'] else '✗'} {k}: {v['descripcion']}")
    sys.exit(0 if res["aprobado"] else 1)

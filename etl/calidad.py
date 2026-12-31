"""Plan 1 · Reglas de calidad sobre la capa plata del anuario (data/interim).

- Q01 Cuadre: en cada cuadro, edición, grupo y año, la suma de las filas (incluido «RESTO») = el «Total» de SUNAT.
- Q02 Revisión: el total de un año es el mismo en su edición y en la siguiente (SUNAT no corrigió cifras).
- Q03 Cobertura: las 16 ediciones tienen los 8 cuadros y dos años cada una.
- Q04 Empresas (informativa): con los nombres unificados (etl.empresas), el valor de una empresa en un año repetido
  es el mismo en ambas ediciones. Las diferencias esperables vienen de razones sociales idénticas con RUC distintos
  y del corte del top 500.

Escribe data/public/calidad.json y docs/CALIDAD.md. Uso: python -m etl.calidad
"""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

import duckdb

from etl.config import CUADROS, INTERIM, PUBLIC, RAIZ, SUNAT_ANIOS

LARGOS = len(CUADROS) - 1  # «aduanas» (por trimestre) va en su propia tabla, aduanas_trimestral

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

    consistencia = (0, 0, [])
    mapa = INTERIM / "empresas_mapa.csv"
    if mapa.exists():
        con.execute(f"CREATE VIEW m AS SELECT * FROM read_csv('{mapa.as_posix()}')")
        consulta = """
            WITH v AS (SELECT m.id_empresa, x.edicion, x.anio, sum(x.valor_fob) val,
                              string_agg(DISTINCT x.nombre, ' | ' ORDER BY x.nombre) n
                       FROM a x JOIN m USING (nombre) WHERE x.cuadro = 'empresas_500' AND m.id_empresa <> 'PN' GROUP BY ALL)
            SELECT x.anio, x.n, x.val, y.val FROM v x JOIN v y ON x.id_empresa = y.id_empresa AND x.anio = y.anio
                   AND x.edicion = x.anio AND y.edicion = x.anio + 1 AND x.val > 0 AND y.val > 0"""
        pares = con.execute(consulta).fetchall()
        dif = sorted((an, n, v1, v2) for an, n, v1, v2 in pares if abs(v1 - v2) > TOLERANCIA_USD)  # orden fijo
        consistencia = (len(pares), len(dif), dif)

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
            "descripcion": f"{len(SUNAT_ANIOS)} ediciones con {LARGOS} cuadros (+ aduanas por trimestre) y 2 años cada una",
            "detalle": [{"edicion": e, "cuadros": nc, "anios": na} for e, nc, na in cobertura],
            "aprobada": len(cobertura) == len(SUNAT_ANIOS) and all(nc == LARGOS and na == 2 for _, nc, na in cobertura),
        },
        "Q04_empresas": {
            "descripcion": "Valor de cada empresa igual en un año repetido entre ediciones (informativa)",
            "detalle": {"pares": consistencia[0], "distintos": consistencia[1],
                        "casos": [{"anio": an, "empresa": n, "edicion_anio": round(v1), "edicion_siguiente": round(v2)}
                                  for an, n, v1, v2 in consistencia[2]]},
            "aprobada": True,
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

## Q04 · Empresas entre ediciones (informativa)

Con los nombres unificados ([EMPRESAS.md](EMPRESAS.md)), {r['Q04_empresas']['detalle']['pares']:,} pares empresa-año
aparecen en dos ediciones; {r['Q04_empresas']['detalle']['distintos']} no coinciden. Causas revisadas: razones sociales
idénticas con RUC distintos que se suman (p. ej. dos «AGRICOLA SAN JOSE S.A.») y el corte del top 500, que deja fuera a
una de ellas en una edición; y un posible puente falso entre dos cooperativas cafetaleras (en revisión).
"""


if __name__ == "__main__":
    res = evaluar()
    anterior = PUBLIC / "calidad.json"
    if anterior.exists():
        previo = json.loads(anterior.read_text(encoding="utf-8"))
        if previo.get("reglas") == res["reglas"]:
            res["generado"] = previo["generado"]  # mismos resultados: no generar un cambio solo por la fecha
    (PUBLIC / "calidad.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (RAIZ / "docs" / "CALIDAD.md").write_text(informe(res), encoding="utf-8")
    for k, v in res["reglas"].items():
        print(f"{'✓' if v['aprobada'] else '✗'} {k}: {v['descripcion']}")
    sys.exit(0 if res["aprobado"] else 1)

"""Plan 3 · Ranking de empresas por cultivo desde fuentes SECUNDARIAS (D-010).

SUNAT no publica en datos abiertos qué empresa exporta qué cultivo ni por qué aduana. Ese ranking sí lo publican, con
base en las declaraciones de aduanas, Redagrícola (datos de Fresh Fruit Perú) y CIEN-ADEX (SUNAT + ADEX Data Trade).
Sus tablas se transcriben a mano en `data/secundarias/` (con fuente, página y fecha) y este módulo:

1. valida la transcripción: puestos 1..10 sin huecos, orden por valor y que cada top 10 sume lo que la fuente
   publica como «Suma Top 10» (salvo erratas de la fuente, listadas abajo con su explicación);
2. enlaza cada empresa con su código del padrón SUNAT del anuario (`id_empresa`, misma normalización que D-006);
3. escribe la capa oro: h_ranking_cultivo, h_top_fruta_fresca, h_region_fruta y d_fuente_secundaria.

Uso: python -m etl.secundarias
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict

from etl.config import PUBLIC, RAIZ
from etl.empresas import normalizar

ORIGEN = RAIZ / "data" / "secundarias"
ORO = PUBLIC / "oro"

# La fuente redondea cada fila: su «Suma Top 10» puede diferir en 1–2 unidades de la suma de filas. Un error de
# transcripción (un dígito cambiado) movería la suma en decenas o más, así que se tolera hasta 10.
TOLERANCIA = 10

# Erratas de la propia fuente (la suma impresa no cuadra con sus filas). Se documentan y no se «corrigen».
ERRATAS = {
    ("RA-2024-11", "Uva", "top10_volumen_kg"):
        "La fuente imprime 46.749.147 kg; sus 10 filas suman 346.749.147 kg (falta el primer dígito).",
}


def _leer(nombre: str) -> list[dict]:
    with open(ORIGEN / nombre, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _num(texto: str) -> float | None:
    return float(texto) if texto not in ("", None) else None


def validar(ranking: list[dict], totales: list[dict]) -> list[str]:
    """Devuelve la lista de errores (vacía = transcripción consistente)."""
    errores: list[str] = []
    grupos: dict[tuple, list[dict]] = defaultdict(list)
    for r in ranking:
        grupos[(r["fuente_id"], r["anio"], r["cultivo"])].append(r)
    sumas = {(t["fuente_id"], t["anio"], t["cultivo"]): t for t in totales}
    for clave, filas in grupos.items():
        filas.sort(key=lambda r: int(r["puesto"]))
        if [int(r["puesto"]) for r in filas] != list(range(1, len(filas) + 1)):
            errores.append(f"{clave}: puestos con huecos")
        valores = [float(r["valor_fob"]) for r in filas]
        if valores != sorted(valores, reverse=True):
            errores.append(f"{clave}: los puestos no siguen el orden por valor")
        t = sumas.get(clave)
        if not t:
            errores.append(f"{clave}: falta la fila de totales")
            continue
        for campo, columna in [("top10_valor_fob", "valor_fob"), ("top10_valor_fob_anterior", "valor_fob_anterior"),
                               ("top10_volumen_kg", "volumen_kg"), ("top10_volumen_kg_anterior", "volumen_kg_anterior")]:
            suma = sum(_num(r[columna]) or 0 for r in filas)
            publicado = float(t[campo])
            if abs(suma - publicado) > TOLERANCIA and (clave[0], clave[2], campo) not in ERRATAS:
                errores.append(f"{clave}: {campo} publicado {publicado:,.0f} ≠ suma de filas {suma:,.0f}")
            if float(t[campo.replace("top10", "total")]) < suma:
                errores.append(f"{clave}: el top 10 supera al total del cultivo ({campo})")
    return errores


def construir() -> dict[str, int]:
    ranking, totales = _leer("ranking_cultivo.csv"), _leer("totales_cultivo.csv")
    errores = validar(ranking, totales)
    if errores:
        raise SystemExit("Transcripción inconsistente:\n  " + "\n  ".join(errores))

    with open(PUBLIC / "empresas.csv", encoding="utf-8", newline="") as f:
        padron = {normalizar(e["empresa"]): e["id_empresa"] for e in csv.DictReader(f)}
    total = {(t["fuente_id"], t["anio"], t["cultivo"]): t for t in totales}

    filas = []
    for r in ranking:
        t = total[(r["fuente_id"], r["anio"], r["cultivo"])]
        v, va, kg = _num(r["valor_fob"]), _num(r["valor_fob_anterior"]), _num(r["volumen_kg"])
        filas.append({
            "fuente_id": r["fuente_id"], "anio": r["anio"], "cultivo": r["cultivo"], "puesto": r["puesto"],
            "puesto_anterior": r["puesto_anterior"], "empresa": r["empresa"],
            "id_empresa": padron.get(normalizar(r["empresa"]), ""),
            "valor_fob": f"{v:.0f}", "valor_fob_anterior": "" if va is None else f"{va:.0f}",
            "volumen_kg": f"{kg:.0f}", "volumen_kg_anterior": r["volumen_kg_anterior"],
            "part_cultivo": f"{v / float(t['total_valor_fob']):.6f}",
            "total_cultivo_fob": t["total_valor_fob"],
        })

    # La fuente escribe distinto a la misma empresa cada año («Camposol S.A.C» / «Camposol S.A.»): se unifica con la
    # normalización de D-006 y se muestra con el nombre del año más reciente; el original queda en empresa_fuente.
    top = _leer("top_fruta_fresca.csv")
    reciente: dict[str, str] = {}
    for r in sorted(top, key=lambda r: int(r["anio"])):
        reciente[normalizar(r["empresa"])] = r["empresa"]
    top_fruta = [{
        "fuente_id": r["fuente_id"], "anio": r["anio"], "puesto": r["puesto"],
        "empresa": reciente[normalizar(r["empresa"])], "empresa_fuente": r["empresa"],
        "id_empresa": padron.get(normalizar(r["empresa"]), ""), "valor_musd": r["valor_musd"],
        "producto_principal": r["producto_principal"], "part_producto_principal": r["part_producto_principal"],
    } for r in top]

    salidas = {
        "h_ranking_cultivo": filas,
        "h_top_fruta_fresca": top_fruta,
        "h_region_fruta": _leer("region_fruta_fresca.csv"),
        "d_fuente_secundaria": _leer("fuentes.csv"),
    }
    for nombre, datos in salidas.items():
        with open(ORO / f"{nombre}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(datos[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(datos)
    return {n: len(d) for n, d in salidas.items()} | {
        "empresas enlazadas al padrón SUNAT": sum(1 for x in filas if x["id_empresa"])}


if __name__ == "__main__":
    for tabla, n in construir().items():
        print(f"✓ {tabla}: {n}")
    for (fuente, cultivo, campo), motivo in ERRATAS.items():
        print(f"ℹ errata de la fuente {fuente} · {cultivo} · {campo}: {motivo}")
    sys.exit(0)

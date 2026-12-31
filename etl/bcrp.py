"""Plan 1 · paso 1.6 · Serie mensual del BCRP: agroexportaciones no tradicionales (valores FOB, millones US$).

Fuente: BCRPData (API JSON pública), serie PN38830BM, desde enero de 2012. Da el pulso mensual (estacionalidad,
año en curso) que el anuario anual de SUNAT no tiene.

Salida: data/public/oro/h_agro_mensual.csv (fecha, anio, mes, valor_musd).
Uso: python -m etl.bcrp
"""
from __future__ import annotations

import csv
import sys
from datetime import date

import requests

from etl.config import BCRP_API, PUBLIC, USER_AGENT

SERIE = "PN38830BM"
MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6, "Jul": 7, "Ago": 8, "Set": 9, "Sep": 9,
         "Oct": 10, "Nov": 11, "Dic": 12}


def descargar(desde: str = "2012-1") -> list[tuple]:
    hasta = f"{date.today().year}-12"
    r = requests.get(BCRP_API.format(serie=SERIE, desde=desde, hasta=hasta), headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    filas = []
    for p in r.json()["periods"]:
        mes_txt, anio = p["name"].split(".")
        valor = p["values"][0]
        if valor in ("n.d.", "", None):
            continue
        mes = MESES[mes_txt]
        filas.append((date(int(anio), mes, 1).isoformat(), int(anio), mes, round(float(valor), 3)))
    return filas


if __name__ == "__main__":
    filas = descargar()
    destino = PUBLIC / "oro" / "h_agro_mensual.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fecha", "anio", "mes", "valor_musd"])
        w.writerows(filas)
    print(f"✓ {SERIE}: {len(filas)} meses, {filas[0][0]} a {filas[-1][0]} (último: {filas[-1][3]} millones US$)")
    sys.exit(0)

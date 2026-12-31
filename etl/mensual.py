"""Actualización mensual (D-009): cuadros de exportación de SUNAT que se publican cada mes.

- G7 · «Exportación definitiva, principales subpartidas nacionales»: valor FOB **por mes**, una hoja por año desde
  2005 hasta el año en curso (llega al último mes cerrado). → campañas por cultivo, mes a mes.
- G9 · «Exportación definitiva según subpartida nacional»: **todas** las subpartidas por año, con sector oficial y
  **peso neto** → precio por kilo. El año en curso aparece cuando cierra.

Notas de formato: la subpartida viene como número (se pierde el 0 inicial: se rellena a 10 dígitos); los títulos dicen
«miles de US$» y «toneladas», pero las celdas vienen en US$ y en kilos (arándano 2025: 2 438 M US$ y 373 M kg).
El servidor tarda ~2,5 min en entregar el G9 (6,9 MB) y a veces corta la descarga: se valida que el archivo abra.

Salidas (data/public/oro): h_producto_mensual (anio, mes, codigo, valor_fob) y h_producto_peso (anio, codigo,
valor_fob, peso_kg) — solo agro.
Uso: python -m etl.mensual [--sin-descarga]
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
import zipfile
from datetime import UTC, datetime

import openpyxl
import requests

from etl.config import PUBLIC, RAW, USER_AGENT
from etl.productos import es_agro

URL = "https://www.sunat.gob.pe/estadisticasestudios/nota_tributaria/cdro_{cuadro}.xlsx"
CARPETA = RAW / "sunat_mensual"
ORO = PUBLIC / "oro"
MESES = ["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO", "SETIEMBRE", "OCTUBRE", "NOVIEMBRE",
         "DICIEMBRE"]
INTENTOS = 3


def descargar(cuadro: str) -> dict:
    """Descarga y comprueba que el Excel abra (el servidor a veces entrega el archivo cortado)."""
    destino = CARPETA / f"cdro_{cuadro}.xlsx"
    CARPETA.mkdir(parents=True, exist_ok=True)
    for intento in range(1, INTENTOS + 1):
        try:
            r = requests.get(URL.format(cuadro=cuadro), headers={"User-Agent": USER_AGENT}, timeout=600)
            r.raise_for_status()
            esperado = int(r.headers.get("Content-Length", len(r.content)))
            if len(r.content) == esperado:
                destino.write_bytes(r.content)
                zipfile.ZipFile(destino).testzip()
                return {"url": URL.format(cuadro=cuadro), "bytes": len(r.content),
                        "sha256": hashlib.sha256(r.content).hexdigest(),
                        "descargado": datetime.now(UTC).isoformat(timespec="seconds")}
        except (requests.RequestException, zipfile.BadZipFile):
            pass
        time.sleep(20 * intento)
    raise RuntimeError(f"No se pudo descargar completo el cuadro {cuadro}")


def _codigo(c) -> str | None:
    # Los códigos vienen como enteros; los valores FOB, con decimales (si no, un valor grande parecería un código).
    if isinstance(c, int) and not isinstance(c, bool) and c >= 1e7:
        return str(c).zfill(10)
    if isinstance(c, str) and c.strip().isdigit() and len(c.strip()) >= 8:
        return c.strip().zfill(10)
    return None


def leer_g7() -> list[tuple]:
    """(anio, mes, codigo, valor_fob) de todas las hojas."""
    libro = openpyxl.load_workbook(CARPETA / "cdro_G7.xlsx", read_only=True, data_only=True)
    salida = []
    for hoja in libro.worksheets:
        anio = int(hoja.title)
        filas = [f for f in hoja.iter_rows(values_only=True) if any(c is not None for c in f)]
        i = next(k for k, f in enumerate(filas) if any(isinstance(c, str) and c.strip().upper() == "ENERO" for c in f))
        columnas = {j: MESES.index(c.strip().upper()) + 1 for j, c in enumerate(filas[i])
                    if isinstance(c, str) and c.strip().upper() in MESES}
        for f in filas[i + 1:]:
            codigo = next((x for x in (_codigo(c) for c in f[:min(columnas)]) if x), None)
            if not codigo:
                continue
            for j, mes in columnas.items():
                v = f[j] if j < len(f) else None
                if isinstance(v, int | float):
                    salida.append((anio, mes, codigo, float(v)))
    return salida


def leer_g9() -> list[tuple]:
    """(anio, codigo, descripcion, tipo, sector, valor_fob, peso_kg) de todas las hojas."""
    libro = openpyxl.load_workbook(CARPETA / "cdro_G9.xlsx", read_only=True, data_only=True)
    salida = []
    for hoja in libro.worksheets:
        anio = int(hoja.title)
        for f in hoja.iter_rows(values_only=True):
            celdas = [c for c in f if c is not None]
            k = next((i for i, c in enumerate(celdas[:3]) if _codigo(c)), None)
            # tras el código: descripción, tipo, sector, valor FOB, peso neto, peso bruto
            if k is None or len(celdas) < k + 7:
                continue
            desc, tipo, sector, valor, peso = celdas[k + 1:k + 6]
            if isinstance(valor, int | float) and isinstance(peso, int | float):
                salida.append((anio, _codigo(celdas[k]), str(desc).strip(), str(tipo).strip(), str(sector).strip(),
                               float(valor), float(peso)))
    return salida


def construir(descarga: bool = True) -> dict:
    manifiesto = PUBLIC / "fuentes.json"
    m = json.loads(manifiesto.read_text(encoding="utf-8"))
    if descarga:
        cambios = 0
        for cuadro in ("G7", "G9"):
            clave = f"sunat_mensual/cdro_{cuadro}.xlsx"
            nuevo = descargar(cuadro)
            if m["archivos"].get(clave, {}).get("sha256") != nuevo["sha256"]:
                m["archivos"][clave] = {"fuente": f"SUNAT, cuadro {cuadro}", **nuevo}
                cambios += 1
        if cambios:
            m["actualizado"] = datetime.now(UTC).isoformat(timespec="seconds")
        manifiesto.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    g7 = [f for f in leer_g7() if es_agro(f[2])]
    g9 = [f for f in leer_g9() if es_agro(f[1])]
    ORO.mkdir(parents=True, exist_ok=True)
    with (ORO / "h_producto_mensual.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["anio", "mes", "codigo", "valor_fob"])
        w.writerows(sorted(g7))
    with (ORO / "h_producto_peso.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["anio", "codigo", "valor_fob", "peso_kg"])
        w.writerows(sorted((a, c, v, p) for a, c, _, _, _, v, p in g9))
    with (PUBLIC / "g9_catalogo.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["codigo", "descripcion", "tipo", "sector"])
        ultimos = {}
        for _, c, d, t, s, _, _ in sorted(g9):
            ultimos[c] = (c, d, t, s)
        w.writerows(sorted(ultimos.values()))
    ultimo = max((a, ms) for a, ms, _, _ in g7)
    anios = sorted({f[0] for f in g9})
    return {"mensual": len(g7), "peso": len(g9), "ultimo_mes": ultimo, "anios_peso": (anios[0], anios[-1])}


if __name__ == "__main__":
    r = construir(descarga="--sin-descarga" not in sys.argv)
    print(f"✓ h_producto_mensual: {r['mensual']:,} filas, último mes {r['ultimo_mes'][1]:02d}/{r['ultimo_mes'][0]}")
    print(f"✓ h_producto_peso: {r['peso']:,} filas, años {r['anios_peso'][0]}–{r['anios_peso'][1]}")
    sys.exit(0)

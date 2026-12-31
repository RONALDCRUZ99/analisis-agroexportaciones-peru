"""Plan 1 · paso 1.3 · Lectura de los cuadros del anuario SUNAT a tablas largas (capa plata).

Todos los cuadros comparten un patrón: una fila de cabecera con los dos años (p. ej. 2024 | 2025) que marca las
columnas de valor; a la izquierda, un grupo opcional (sector o país), un rango y el elemento (empresa, país, o
subpartida + descripción); filas «Total …» (subtotales), «RESTO» (lo que no entra en el ranking), encabezados de
sección («PRODUCTOS TRADICIONALES») y notas al pie («Fuente: …»). El lector se apoya en ese patrón y no en
posiciones fijas, porque las columnas se corren entre cuadros.

Salidas (data/interim, fuera de git):
- anuario.parquet   edicion, cuadro, seccion, grupo, rango, codigo, nombre, es_resto, anio, valor_fob
- totales.parquet   edicion, cuadro, seccion, nombre, anio, valor_fob

Valores en US$ (los títulos dicen «millones», pero las celdas vienen en dólares).

Uso: python -m etl.leer
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import duckdb
import openpyxl

from etl.config import CUADROS, INTERIM, RAW

SUBPARTIDA = re.compile(r"^\d{10}$")
PIE = re.compile(r"^\s*(-\s*Cobertura|Fuente|Elaboraci|Nota)", re.I)


def _anio(c) -> bool:
    return isinstance(c, int) and 1990 <= c <= 2100


def cabecera(filas: list[tuple]) -> tuple[int, int, int, int]:
    """(índice de la fila, columna del primer año, año 1, año 2)."""
    for i, f in enumerate(filas):
        for j in range(len(f) - 1):
            if _anio(f[j]) and _anio(f[j + 1]) and f[j + 1] == f[j] + 1:
                return i, j, f[j], f[j + 1]
    raise ValueError("no se encontró la fila de años")


def _num(c) -> float | None:
    return float(c) if isinstance(c, int | float) else None


def leer_cuadro(ruta: Path, edicion: int, cuadro: str) -> tuple[list[tuple], list[tuple]]:
    hoja = openpyxl.load_workbook(ruta, read_only=True, data_only=True).worksheets[0]
    filas = [f for f in hoja.iter_rows(values_only=True) if any(c is not None for c in f)]
    i0, v, a1, a2 = cabecera(filas)
    datos, totales = [], []
    seccion, grupo = None, None
    for f in filas[i0 + 1:]:
        izq = list(f[:v])
        val = (_num(f[v]) if len(f) > v else None, _num(f[v + 1]) if len(f) > v + 1 else None)
        textos = [c.strip() for c in izq if isinstance(c, str) and c.strip()]
        if textos and PIE.match(textos[0]):
            break
        if val == (None, None):
            if textos:
                seccion = textos[0]
            continue
        if textos and (textos[0] == "TOTAL" or textos[0].startswith("Total ")):
            nombre = "TOTAL" if textos[0] == "TOTAL" else textos[0][len("Total "):].strip()
            for anio, valor in zip((a1, a2), val, strict=True):
                totales.append((edicion, cuadro, seccion, nombre, anio, valor))
            continue
        # Fila de dato: el rango es el último entero de la izquierda; lo de antes es el grupo, lo de después el elemento.
        pos_ints = [k for k, c in enumerate(izq) if isinstance(c, int)]
        corte = pos_ints[-1] if pos_ints else None
        rango = izq[corte] if corte is not None else None
        antes = [c.strip() for c in izq[: corte if corte is not None else 0] if isinstance(c, str) and c.strip()]
        despues = [c.strip() for c in izq[(corte + 1) if corte is not None else 0:] if isinstance(c, str) and c.strip()]
        if corte is not None and antes:
            grupo = antes[-1]
        codigo = next((t for t in despues if SUBPARTIDA.match(t)), None)
        nombre = re.sub(r"\s+", " ", " ".join(t for t in despues if t != codigo)).strip()
        es_resto = nombre.upper() == "RESTO"
        for anio, valor in zip((a1, a2), val, strict=True):
            datos.append((edicion, cuadro, seccion, grupo, rango, codigo, nombre, es_resto, anio, valor))
    return datos, totales


def leer_trimestral(ruta: Path, edicion: int) -> list[tuple]:
    """Cuadro «Exportaciones FOB por aduanas»: por trimestre. Cabecera «Periodo 2024 | Periodo 2025» y debajo
    «I Trim … IV Trim | TOTAL». Devuelve (edicion, aduana, anio, trimestre 1–4 o 0 = total, valor_fob)."""
    hoja = openpyxl.load_workbook(ruta, read_only=True, data_only=True).worksheets[0]
    filas = [f for f in hoja.iter_rows(values_only=True) if any(c is not None for c in f)]
    i = next(k for k, f in enumerate(filas) if any(isinstance(c, str) and c.strip().startswith("Periodo") for c in f))
    anios = {j: int(re.search(r"\d{4}", c).group()) for j, c in enumerate(filas[i]) if isinstance(c, str) and "Periodo" in c}
    columnas = {}
    for j, c in enumerate(filas[i + 1]):
        if isinstance(c, str) and c.strip():
            anio = anios[max(k for k in anios if k <= j)]
            trimestre = 0 if c.strip().upper() == "TOTAL" else ["I", "II", "III", "IV"].index(c.split()[0]) + 1
            columnas[j] = (anio, trimestre)
    salida, vistos = [], set()
    for f in filas[i + 2:]:
        textos = [c.strip() for c in f[: min(columnas)] if isinstance(c, str) and c.strip()]
        if not textos or PIE.match(textos[0]):
            break
        aduana = textos[-1]
        if aduana in vistos:  # SUNAT repite algunas filas (p. ej. PAITA aparece dos veces)
            continue
        vistos.add(aduana)
        for j, (anio, trimestre) in columnas.items():
            if j < len(f) and _num(f[j]) is not None:
                salida.append((edicion, aduana, anio, trimestre, _num(f[j])))
    return salida


def leer_todo() -> tuple[int, int]:
    datos, totales, trimestral = [], [], []
    for carpeta in sorted((RAW / "sunat_anuario").iterdir()):
        edicion = int(carpeta.name)
        ruta_t = carpeta / "aduanas.xlsx"
        if ruta_t.exists():
            trimestral += leer_trimestral(ruta_t, edicion)
        for clave in CUADROS:
            ruta = carpeta / f"{clave}.xlsx"
            if clave != "aduanas" and ruta.exists():
                d, t = leer_cuadro(ruta, edicion, clave)
                datos += d
                totales += t
    INTERIM.mkdir(parents=True, exist_ok=True)
    # Carga masiva: CSV temporal + COPY (insertar fila por fila en DuckDB es muy lento).
    esquemas = {
        "anuario": ("edicion INT, cuadro VARCHAR, seccion VARCHAR, grupo VARCHAR, rango INT, codigo VARCHAR, "
                    "nombre VARCHAR, es_resto BOOLEAN, anio INT, valor_fob DOUBLE", datos),
        "totales": ("edicion INT, cuadro VARCHAR, seccion VARCHAR, nombre VARCHAR, anio INT, valor_fob DOUBLE", totales),
        "aduanas_trimestral": ("edicion INT, aduana VARCHAR, anio INT, trimestre INT, valor_fob DOUBLE", trimestral),
    }
    con = duckdb.connect()
    for tabla, (esquema, filas) in esquemas.items():
        tmp = INTERIM / f"_{tabla}.csv"
        with tmp.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(filas)
        columnas = ", ".join(f"'{c.split()[0]}': '{c.split()[1]}'" for c in esquema.split(", "))
        opciones = "header=false, delim=',', quote='\"', escape='\"'"
        con.execute(f"CREATE TABLE {tabla} AS SELECT * FROM read_csv('{tmp.as_posix()}', {opciones}, columns={{{columnas}}})")
        con.execute(f"COPY {tabla} TO '{(INTERIM / (tabla + '.parquet')).as_posix()}' (FORMAT parquet, COMPRESSION zstd)")
        tmp.unlink()
    return len(datos), len(totales)


if __name__ == "__main__":
    n, t = leer_todo()
    print(f"✓ anuario.parquet: {n:,} filas · totales.parquet: {t:,} filas")
    sys.exit(0)

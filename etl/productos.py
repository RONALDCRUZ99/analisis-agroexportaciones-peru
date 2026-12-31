"""Plan 1 · paso 1.5 · Productos: subpartida nacional → cultivo y presentación (D-007).

Una subpartida (10 dígitos del Arancel) dice «mango congelado»; el análisis necesita «mango» (cultivo) y
«congelado» (presentación). La clasificación usa los prefijos del Sistema Armonizado: el más largo que coincide
gana. Lo que no está en la tabla cae en «Otros agro» con su capítulo, para que nada se pierda.

Alcance agro (aproximación al sector agropecuario de SUNAT): capítulos 01–24 del arancel, sin pesca ni sus
derivados (cap. 03, 1604, 1605, 2301) ni algas (1212.2).

Salidas: data/public/productos.csv (codigo, descripcion, cultivo, presentacion, capitulo) y
data/public/cultivos.csv (cultivo, grupo Principal/Secundario/Otros agro, orden) para el filtro del tablero (D-008).
Uso: python -m etl.productos
"""
from __future__ import annotations

import csv
import sys

import duckdb

from etl.config import INTERIM, PUBLIC

# prefijo → cultivo (el prefijo más largo que coincide gana)
CULTIVOS = {
    "080610": "Uva", "080620": "Uva",
    "081040": "Arándano",
    "080440": "Palta",
    "080450": "Mango", "08119091": "Mango", "20089930": "Mango",
    "070920": "Espárrago", "200560": "Espárrago", "07108010": "Espárrago",
    "0803": "Banano",
    "080521": "Mandarina", "080522": "Mandarina", "080529": "Mandarina", "08052": "Mandarina",
    "080550": "Limón", "081400": "Limón", "080510": "Naranja",
    "1801": "Cacao", "1802": "Cacao", "1803": "Cacao", "1804": "Cacao", "1805": "Cacao", "1806": "Cacao",
    "0901": "Café", "2101": "Café",
    "20059910": "Alcachofa", "070991": "Alcachofa",
    "100850": "Quinua", "110620": "Maca",
    "070310": "Cebolla", "070320": "Ajo",
    "090421": "Páprika y pimiento", "090422": "Páprika y pimiento", "20059920": "Páprika y pimiento",
    "20059931": "Páprika y pimiento",
    "091011": "Jengibre",
    "20098920": "Maracuyá", "081060": "Maracuyá",
    "081010": "Fresa", "081110": "Fresa",
    "080122": "Castaña", "200570": "Aceituna", "0711": "Aceituna",
    "070810": "Arveja", "1005": "Maíz", "140490": "Tara", "130239": "Tara",
    "1511": "Palma aceitera", "1207": "Palma aceitera",
    "0807": "Papaya y melón", "080810": "Manzana", "080930": "Durazno", "0810909": "Granada y otras frutas",
    "0402": "Lácteos", "0401": "Lácteos", "0406": "Lácteos",
    "2309": "Alimento balanceado", "2207": "Alcohol etílico", "1701": "Azúcar",
    "1905": "Galletas y panadería", "1902": "Pastas",
}

# prefijo → presentación
PRESENTACIONES = {
    "07": "Fresco", "08": "Fresco", "0710": "Congelado", "0811": "Congelado", "0712": "Seco", "0813": "Seco",
    "080620": "Seco", "0901": "Grano", "1801": "Grano", "1005": "Grano", "1008": "Grano",
    "09": "Especias y secos", "12": "Semillas y otros", "14": "Semillas y otros", "13": "Semillas y otros",
    "20": "Conserva y preparado", "2009": "Jugo", "15": "Aceite", "18": "Cacao procesado", "19": "Alimento procesado",
    "21": "Alimento procesado", "22": "Bebida", "23": "Alimento balanceado", "04": "Lácteo", "17": "Azúcar",
    "11": "Harina", "10": "Grano",
}

EXCLUIR = ("03", "1604", "1605", "2301", "12122")

# D-008: el filtro del tablero arranca con estos cuatro; el resto son secundarios (selección múltiple).
PRINCIPALES = ["Uva", "Arándano", "Palta", "Mango"]


def _mejor(codigo: str, tabla: dict[str, str]) -> str | None:
    candidatos = [p for p in tabla if codigo.startswith(p)]
    return tabla[max(candidatos, key=len)] if candidatos else None


def es_agro(codigo: str) -> bool:
    return "01" <= codigo[:2] <= "24" and not codigo.startswith(EXCLUIR)


def clasificar(codigo: str) -> tuple[str, str]:
    cultivo = _mejor(codigo, CULTIVOS) or f"Otros agro (cap. {codigo[:2]})"
    return cultivo, _mejor(codigo, PRESENTACIONES) or "Otro"


def generar() -> list[tuple]:
    con = duckdb.connect()
    filas = dict(con.execute(f"""
        SELECT codigo, arg_max(nombre, edicion) FROM '{(INTERIM / 'anuario.parquet').as_posix()}'
        WHERE codigo IS NOT NULL GROUP BY 1""").fetchall())
    catalogo = PUBLIC / "g9_catalogo.csv"  # todas las subpartidas (cuadro G9, etl.mensual): completa el catálogo
    if catalogo.exists():
        with catalogo.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                filas.setdefault(r["codigo"], r["descripcion"])
    filas = sorted(filas.items())
    salida = [(c, d, *clasificar(c), c[:2]) for c, d in filas if es_agro(c)]
    PUBLIC.mkdir(parents=True, exist_ok=True)
    cultivos = sorted({x[2] for x in salida}, key=lambda c: (c.startswith("Otros"), c))
    with (PUBLIC / "cultivos.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cultivo", "grupo", "orden"])
        orden = PRINCIPALES + [c for c in cultivos if c not in PRINCIPALES]
        for i, c in enumerate(orden, 1):
            w.writerow([c, "Principal" if c in PRINCIPALES else "Otros agro" if c.startswith("Otros") else "Secundario", i])
    with (PUBLIC / "productos.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["codigo", "descripcion", "cultivo", "presentacion", "capitulo"])
        w.writerows(salida)
    return salida


if __name__ == "__main__":
    s = generar()
    otros = sum(1 for x in s if x[2].startswith("Otros"))
    print(f"✓ {len(s)} subpartidas agro clasificadas · {len({x[2] for x in s})} cultivos · {otros} en «Otros agro»")
    sys.exit(0)

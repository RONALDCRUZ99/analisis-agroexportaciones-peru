"""Plan 1 · paso 1.4 · Resolución de empresas (D-006).

SUNAT publica la razón social, no el RUC. La misma empresa aparece escrita de varias formas («CAMPOSOL S.A.»,
«CAMPOSOL S A», «OLAM AGRO PER┌» por una tilde mal codificada) y, si cambia de nombre, parece otra.

Dos reglas objetivas, sin juicio humano:

R1 · Mismo nombre normalizado: mayúsculas, sin tildes ni puntuación, sin forma societaria (S.A.C., S.A., S.R.L.,
     «SOCIEDAD ANONIMA CERRADA», «EN LIQUIDACION», BIC…) y CIA = COMPAÑIA.
R2 · Puente entre ediciones: cada edición repite el año anterior, y SUNAT reemplaza el nombre viejo por el nuevo
     con EXACTAMENTE el mismo valor (al centavo). Se acepta el par solo si hay reemplazo real: el nombre viejo ya no
     está en la edición siguiente y el nuevo no estaba en la anterior (evita coincidencias de valor entre empresas
     distintas, p. ej. Coimolache y Virú en 2019–2021). Ej.: «SOCIEDAD AGRICOLA VIRU S.A.» (2016, ed. 2016) =
     «VIRU S.A.» (2016, ed. 2017) = US$ 154 352 …

Personas naturales: SUNAT ya publica «Ley 29733 Protección de datos personales» en lugar del nombre. Son
personas distintas: nunca se unen entre sí ni con empresas; van a un único código «PN» fuera de los rankings (D-005).

Nombres parecidos SIN puente (p. ej. «CARTAVIO» y «CARTAVIO RUM COMPANY») no se unen: pueden ser empresas distintas.

Salidas:
- data/public/empresas.csv          id_empresa, empresa (nombre más reciente), variantes, regla
- data/interim/empresas_mapa.csv    nombre publicado → id_empresa

Uso: python -m etl.empresas
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from collections import defaultdict

import duckdb

from etl.config import INTERIM, PUBLIC

CUADROS_EMPRESA = ("empresas_sector", "empresas_500", "exportadores_nt_pais")
PERSONA_NATURAL = "Ley 29733"  # texto con que SUNAT reemplaza el nombre de una persona natural
ID_PN = "PN"
VALOR_MINIMO_PUENTE = 100_000  # US$: debajo de esto una coincidencia de valor es menos informativa

FORMAS = [
    "SOCIEDAD ANONIMA DE BENEFICIO E INTERES COLECTIVO", "SOCIEDAD COMERCIAL DE RESPONSABILIDAD LIMITADA",
    "EMPRESA INDIVIDUAL DE RESPONSABILIDAD LIMITADA", "SOCIEDAD DE RESPONSABILIDAD LIMITADA", "SOCIEDAD ANONIMA CERRADA",
    "SOCIEDAD ANONIMA ABIERTA", "SOCIEDAD ANONIMA", "EN LIQUIDACION EN MARCHA", "EN LIQUIDACION", "SUCURSAL DEL PERU",
    "S A C", "S A A", "S R L", "E I R L", "S A", "SAC", "SAA", "SRL", "EIRL", "SA", "BIC",
]
PATRON_FORMAS = re.compile(r"\b(" + "|".join(re.escape(f) for f in sorted(FORMAS, key=len, reverse=True)) + r")\b")
ARREGLOS = {"┌": "U", "░": " ", "ñ": "Ñ"}  # caracteres mal codificados en ediciones antiguas


def normalizar(nombre: str) -> str:
    for malo, bueno in ARREGLOS.items():
        nombre = nombre.replace(malo, bueno)
    t = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().upper()
    t = re.sub(r"[^A-Z0-9& ]+", " ", t)
    t = re.sub(r"\bCIA\b", "COMPANIA", re.sub(r"\s+", " ", t))
    # «RAZON - SIGLA»: SUNAT a veces agrega la sigla tras un guion; se compara solo la razón social
    t = PATRON_FORMAS.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


class Grupos:
    """Unión de conjuntos (union-find) para encadenar equivalencias A=B, B=C ⇒ A=C."""

    def __init__(self):
        self.padre: dict[str, str] = {}

    def raiz(self, x: str) -> str:
        self.padre.setdefault(x, x)
        while self.padre[x] != x:
            self.padre[x] = self.padre[self.padre[x]]
            x = self.padre[x]
        return x

    def unir(self, a: str, b: str) -> None:
        self.padre[self.raiz(a)] = self.raiz(b)


def resolver() -> dict:
    con = duckdb.connect()
    con.execute(f"""CREATE TABLE e AS SELECT * FROM '{(INTERIM / 'anuario.parquet').as_posix()}'
                    WHERE cuadro IN {CUADROS_EMPRESA} AND NOT es_resto""")
    todos = [n for (n,) in con.execute("SELECT DISTINCT nombre FROM e").fetchall()]
    protegidos = [n for n in todos if PERSONA_NATURAL in n]
    nombres = sorted(n for n in todos if PERSONA_NATURAL not in n)  # orden fijo: mismos códigos en cada ejecución
    grupos = Grupos()
    regla: dict[str, set] = defaultdict(set)

    por_clave = defaultdict(list)
    for n in nombres:
        por_clave[normalizar(n)].append(n)
    for variantes in por_clave.values():
        for v in variantes[1:]:
            grupos.unir(v, variantes[0])
            regla[v].add("R1")
            regla[variantes[0]].add("R1")

    puentes = con.execute(f"""
        WITH presentes AS (SELECT DISTINCT edicion, nombre FROM e)
        SELECT DISTINCT x.nombre, y.nombre, x.anio, x.valor_fob
        FROM e x JOIN e y ON x.cuadro = y.cuadro AND coalesce(x.grupo, '') = coalesce(y.grupo, '') AND x.anio = y.anio
             AND x.edicion = x.anio AND y.edicion = x.anio + 1 AND abs(x.valor_fob - y.valor_fob) < 0.01
             AND x.nombre <> y.nombre AND x.valor_fob >= {VALOR_MINIMO_PUENTE}
             AND x.nombre NOT LIKE '%{PERSONA_NATURAL}%' AND y.nombre NOT LIKE '%{PERSONA_NATURAL}%'
        WHERE NOT EXISTS (SELECT 1 FROM presentes p WHERE p.edicion = y.edicion AND p.nombre = x.nombre)
          AND NOT EXISTS (SELECT 1 FROM presentes p WHERE p.edicion = x.edicion AND p.nombre = y.nombre)""").fetchall()
    for viejo, nuevo, _, _ in puentes:
        grupos.unir(viejo, nuevo)
        regla[viejo].add("R2")
        regla[nuevo].add("R2")

    # Nombre canónico: el más reciente (mayor edición; a igualdad, mayor valor).
    consulta = "SELECT nombre, max(edicion), max(valor_fob) FROM e GROUP BY 1"
    reciente = {n: (ed, v) for n, ed, v in con.execute(consulta).fetchall()}
    miembros = defaultdict(list)
    for n in nombres:
        miembros[grupos.raiz(n)].append(n)
    filas, mapa = [], []
    def clave_canonico(n: str) -> tuple:
        return (*reciente[n], n)

    grupos_ordenados = sorted(miembros.values(), key=lambda vs: min(vs))
    for i, variantes in enumerate(grupos_ordenados):
        canonico = max(variantes, key=clave_canonico)
        id_empresa = f"E{i + 1:05d}"
        reglas = sorted(set().union(*(regla[v] for v in variantes))) if len(variantes) > 1 else []
        filas.append((id_empresa, canonico, " | ".join(sorted(v for v in variantes if v != canonico)), "+".join(reglas)))
        mapa += [(v, id_empresa) for v in variantes]

    PUBLIC.mkdir(parents=True, exist_ok=True)
    with (PUBLIC / "empresas.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id_empresa", "empresa", "variantes", "regla"])
        w.writerows(sorted(filas))
        w.writerow([ID_PN, "Persona natural (nombre protegido por SUNAT, Ley 29733)", "", "D-005"])
    with (INTERIM / "empresas_mapa.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["nombre", "id_empresa"])
        w.writerows(sorted(mapa) + sorted((n, ID_PN) for n in protegidos))
    return {"nombres": len(nombres), "empresas": len(filas), "puentes": puentes,
            "unidas": [f for f in filas if f[2]]}


if __name__ == "__main__":
    r = resolver()
    print(f"✓ {r['nombres']:,} nombres publicados → {r['empresas']:,} empresas "
          f"({len(r['unidas'])} con más de un nombre; {len(r['puentes'])} puentes entre ediciones)")
    sys.exit(0)

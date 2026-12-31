"""Plan 1 · paso 1.8 · Capa oro: modelo en estrella para Power BI (data/public/oro, en git).

Dimensiones (catálogos, una fila por elemento):
  d_cultivo   cultivo, grupo (Principal/Secundario/Otros agro), orden        ← filtro del tablero (D-008)
  d_producto  codigo, descripcion, cultivo, presentacion, capitulo
  d_empresa   id_empresa, empresa, variantes, regla, es_agro                  ← resolución D-006
  d_pais      pais
  d_aduana    aduana, es_paita                                              ← foco Piura
Hechos (valores FOB en US$, un año por fila):
  h_producto        anio, codigo, valor_fob                 (500 productos no tradicionales; agro)
  h_producto_pais   anio, pais, codigo, valor_fob           (principales subpartidas por país destino; agro)
  h_empresa_agro    anio, id_empresa, rango, valor_fob      (ranking del sector agropecuario, + «RESTO»)
  h_empresa_pais    anio, pais, id_empresa, valor_fob       (principales exportadores no tradicionales por país)
  h_agro_mensual    fecha, anio, mes, valor_musd            (BCRP, etl.bcrp)
  h_aduana          anio, aduana, trimestre, valor_fob      (todas las exportaciones por aduana; trimestre 0 = año)
  h_producto_aduana anio, aduana, codigo, valor_fob         (principales productos por aduana; agro) ← foco Piura (Paita)

Cada año se toma de su propia edición (la edición 2010 aporta además 2009). Uso: python -m etl.oro
"""
from __future__ import annotations

import sys
import unicodedata

import duckdb

from etl.config import INTERIM, PUBLIC, RAIZ

ORO = PUBLIC / "oro"


def _pais(nombre: str) -> str:
    return unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().upper().strip()


def construir() -> dict[str, int]:
    ORO.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"""CREATE VIEW anuario AS SELECT * FROM '{(INTERIM / 'anuario.parquet').as_posix()}'
                    WHERE edicion = anio OR (edicion = 2010 AND anio = 2009)""")
    con.execute(f"CREATE TABLE d_producto AS SELECT * FROM read_csv('{(PUBLIC / 'productos.csv').as_posix()}', "
                "types={'codigo': 'VARCHAR', 'capitulo': 'VARCHAR'})")
    con.execute(f"CREATE TABLE mapa AS SELECT * FROM read_csv('{(INTERIM / 'empresas_mapa.csv').as_posix()}')")
    paises = [p for (p,) in con.execute(
        "SELECT DISTINCT grupo FROM anuario WHERE cuadro IN ('subpartidas_nt_pais', 'exportadores_nt_pais')").fetchall() if p]
    con.execute("CREATE TABLE mapa_pais (grupo VARCHAR, pais VARCHAR)")
    con.executemany("INSERT INTO mapa_pais VALUES (?, ?)", [(p, _pais(p)) for p in paises])

    con.execute("""CREATE TABLE h_producto AS
        SELECT a.anio, a.codigo, sum(a.valor_fob) valor_fob FROM anuario a JOIN d_producto p USING (codigo)
        WHERE a.cuadro = 'productos_nt' GROUP BY ALL""")
    con.execute("""CREATE TABLE h_producto_pais AS
        SELECT a.anio, m.pais, a.codigo, sum(a.valor_fob) valor_fob FROM anuario a
        JOIN d_producto p USING (codigo) JOIN mapa_pais m USING (grupo)
        WHERE a.cuadro = 'subpartidas_nt_pais' GROUP BY ALL""")
    con.execute("""CREATE TABLE h_empresa_agro AS
        SELECT a.anio, coalesce(m.id_empresa, 'RESTO') id_empresa, min(a.rango) rango, sum(a.valor_fob) valor_fob
        FROM anuario a LEFT JOIN mapa m USING (nombre)
        WHERE a.cuadro = 'empresas_sector' AND a.grupo = 'AGROPECUARIO' AND a.seccion ILIKE '%NO TRADICIONALES%'
        GROUP BY ALL""")
    con.execute("""CREATE TABLE h_empresa_pais AS
        SELECT a.anio, mp.pais, m.id_empresa, sum(a.valor_fob) valor_fob FROM anuario a
        JOIN mapa m USING (nombre) JOIN mapa_pais mp USING (grupo)
        WHERE a.cuadro = 'exportadores_nt_pais' AND NOT a.es_resto AND m.id_empresa <> 'PN' GROUP BY ALL""")

    con.execute(f"""CREATE TABLE h_aduana AS SELECT anio, aduana, trimestre, valor_fob
        FROM '{(INTERIM / 'aduanas_trimestral.parquet').as_posix()}' WHERE edicion = anio OR (edicion = 2010 AND anio = 2009)""")
    con.execute("""CREATE TABLE h_producto_aduana AS
        SELECT a.anio, a.grupo aduana, a.codigo, max(a.valor_fob) valor_fob FROM anuario a JOIN d_producto p USING (codigo)
        WHERE a.cuadro = 'productos_aduana' GROUP BY ALL""")

    # Dimensiones finales
    con.execute(f"""CREATE TABLE d_empresa AS
        SELECT e.*, e.id_empresa IN (SELECT id_empresa FROM h_empresa_agro) es_agro
        FROM read_csv('{(PUBLIC / 'empresas.csv').as_posix()}') e""")
    # Fila para el «RESTO» del ranking agro (las empresas fuera del top 10), para que Power BI no lo deje en blanco
    con.execute("""INSERT INTO d_empresa SELECT 'RESTO', 'Resto de empresas (fuera del top 10)', '', '', true
                   WHERE NOT EXISTS (SELECT 1 FROM d_empresa WHERE id_empresa = 'RESTO')""")
    con.execute("CREATE TABLE d_pais AS SELECT DISTINCT pais FROM mapa_pais ORDER BY 1")
    con.execute("""CREATE TABLE d_aduana AS
        SELECT DISTINCT aduana, aduana = 'PAITA' es_paita
        FROM (SELECT aduana FROM h_aduana UNION SELECT aduana FROM h_producto_aduana) ORDER BY 1""")
    # Orden del filtro: los 4 principales primero; luego secundarios por valor del último año (mayor primero).
    con.execute(f"""CREATE TABLE d_cultivo AS
        WITH v AS (SELECT p.cultivo, sum(h.valor_fob) FILTER (h.anio = (SELECT max(anio) FROM h_producto)) ultimo
                   FROM h_producto h JOIN d_producto p USING (codigo) GROUP BY 1),
             c AS (SELECT * FROM read_csv('{(PUBLIC / 'cultivos.csv').as_posix()}'))
        SELECT c.cultivo, c.grupo,
               row_number() OVER (ORDER BY CASE c.grupo WHEN 'Principal' THEN 0 WHEN 'Secundario' THEN 1 ELSE 2 END,
                                  CASE WHEN c.grupo = 'Principal' THEN c.orden END, v.ultimo DESC NULLS LAST) orden
        FROM c LEFT JOIN v USING (cultivo) ORDER BY orden""")

    tablas = ["d_cultivo", "d_producto", "d_empresa", "d_pais", "d_aduana", "h_producto", "h_producto_pais", "h_empresa_agro",
              "h_empresa_pais", "h_aduana", "h_producto_aduana"]
    filas = {}
    for t in tablas:
        orden = "ORDER BY ALL" if t.startswith("h_") else ""
        con.execute(f"COPY (SELECT * FROM {t} {orden}) TO '{(ORO / (t + '.csv')).as_posix()}' (HEADER, DELIMITER ',')")
        filas[t] = con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    _ = RAIZ
    return filas


if __name__ == "__main__":
    for tabla, n in construir().items():
        print(f"✓ oro/{tabla}.csv: {n:,} filas")
    sys.exit(0)

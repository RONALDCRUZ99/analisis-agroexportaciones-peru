"""Plan 2 · Análisis: indicadores y gráficos de los hallazgos (lee solo la capa oro).

Gráficos en docs/figuras/ con la paleta de referencia validada (azul, naranja, aqua, amarillo en ese orden para
series; un solo eje por gráfico). Los números que cita docs/HALLAZGOS.md salen de aquí.

Uso: python -m analisis.hallazgos
"""
from __future__ import annotations

import sys

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

from etl.config import PUBLIC, RAIZ  # noqa: E402

ORO = PUBLIC / "oro"
FIG = RAIZ / "docs" / "figuras"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TINTA, TINTA2, REJILLA = "#191919", "#666666", "#e7e7e7"
PRINCIPALES = ["Uva", "Arándano", "Palta", "Mango"]


def _estilo(ax, titulo: str, sub: str = "") -> None:
    ax.set_title(titulo, loc="left", fontsize=12, color=TINTA, fontweight="bold", pad=18 if sub else 8)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=TINTA2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(colors=TINTA2, labelsize=9, length=0)
    ax.grid(axis="y", color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)


def _etiquetas_finales(ax, finales: list[tuple[str, float, float, str]]) -> None:
    """Etiqueta al final de cada línea, separando las que quedarían encimadas (mínimo 4 % del rango)."""
    if not finales:
        return
    bajo, alto = ax.get_ylim()
    hueco = 0.045 * (alto - bajo)
    ordenadas = sorted(finales, key=lambda f: f[2])
    ys = []
    for _, _, y, _ in ordenadas:
        ys.append(max(y, ys[-1] + hueco) if ys else y)
    for (texto, x, _, color), y in zip(ordenadas, ys, strict=True):
        ax.text(x + 0.3, y, texto, color=TINTA, fontsize=9, va="center")
        _ = color


def _anios(ax) -> None:
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))


def _millones(x, _):
    return f"{x / 1e6:,.0f}".replace(",", " ")


def _fuente(fig, texto: str) -> None:
    fig.text(0.01, 0.01, texto, fontsize=8, color=TINTA2)


def conectar() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    texto = {"codigo": "VARCHAR"}
    for t in ("d_producto", "d_cultivo", "d_empresa", "h_producto", "h_producto_pais", "h_empresa_agro", "h_agro_mensual",
              "h_aduana", "h_producto_aduana"):
        tipos = f", types={texto}" if t in ("d_producto", "h_producto", "h_producto_pais", "h_producto_aduana") else ""
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_csv('{(ORO / (t + '.csv')).as_posix()}'{tipos})")
    return con


def fig_cultivos(con) -> None:
    filas = con.execute("""SELECT p.cultivo, h.anio, sum(h.valor_fob) FROM h_producto h JOIN d_producto p USING (codigo)
        WHERE p.cultivo IN ('Uva','Arándano','Palta','Mango') GROUP BY 1, 2 ORDER BY 2""").fetchall()
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=130)
    finales = []
    for i, c in enumerate(PRINCIPALES):
        xs = [a for cc, a, _ in filas if cc == c]
        ys = [v for cc, _, v in filas if cc == c]
        ax.plot(xs, ys, color=SERIES[i], linewidth=2.2)
        finales.append((f"{c}  {ys[-1] / 1e6:,.0f}".replace(",", " "), xs[-1], ys[-1], SERIES[i]))
    ax.yaxis.set_major_formatter(FuncFormatter(_millones))
    ax.set_xlim(2009, 2028)
    _anios(ax)
    _etiquetas_finales(ax, finales)
    _estilo(ax, "Los cuatro cultivos principales, 2009–2025", "Exportación no tradicional, millones de US$ FOB")
    _fuente(fig, "Fuente: SUNAT, Anuario Estadístico de Comercio Exterior (cuadro 500 productos no tradicionales).")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / "31_cultivos.png")
    plt.close(fig)


def fig_concentracion(con) -> None:
    top4 = con.execute("""SELECT anio, 100 * sum(valor_fob) FILTER (cu.grupo = 'Principal') / sum(valor_fob)
        FROM h_producto h JOIN d_producto p USING (codigo) JOIN d_cultivo cu USING (cultivo) GROUP BY 1 ORDER BY 1""").fetchall()
    top10 = con.execute("""SELECT anio, 100 * sum(valor_fob) FILTER (id_empresa <> 'RESTO') / sum(valor_fob)
        FROM h_empresa_agro GROUP BY 1 ORDER BY 1""").fetchall()
    fig, ejes = plt.subplots(1, 2, figsize=(10, 4), dpi=130)
    for ax, datos, titulo, color in ((ejes[0], top4, "Peso de uva, arándano, palta y mango", SERIES[0]),
                                    (ejes[1], top10, "Peso de las 10 mayores empresas agro", SERIES[1])):
        xs, ys = [a for a, _ in datos], [v for _, v in datos]
        ax.plot(xs, ys, color=color, linewidth=2.2)
        for a, v in (datos[0], datos[-1]):
            ax.annotate(f"{v:.0f} %", (a, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color=TINTA)
        ax.set_ylim(0, 60)
        _anios(ax)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f} %"))
        _estilo(ax, titulo, "% del total agro no tradicional")
    _fuente(fig, "Fuente: SUNAT, anuarios 2010–2025. Cálculo propio.")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "32_concentracion.png")
    plt.close(fig)


def fig_destinos(con) -> None:
    filas = con.execute("""WITH x AS (SELECT p.cultivo, pais, sum(valor_fob) v
            FROM h_producto_pais h JOIN d_producto p USING (codigo)
            WHERE anio = 2025 AND p.cultivo IN ('Uva','Arándano','Palta','Mango') GROUP BY 1, 2),
        y AS (SELECT *, 100 * v / sum(v) OVER (PARTITION BY cultivo) s,
                     row_number() OVER (PARTITION BY cultivo ORDER BY v DESC) r FROM x)
        SELECT cultivo, pais, s FROM y WHERE r <= 4 ORDER BY cultivo, r""").fetchall()
    fig, ejes = plt.subplots(1, 4, figsize=(12, 3.4), dpi=130, sharex=True)
    for ax, c, color in zip(ejes, PRINCIPALES, SERIES, strict=False):
        d = [(p.title(), s) for cc, p, s in filas if cc == c][::-1]
        ax.barh([p for p, _ in d], [s for _, s in d], color=color, height=0.6)
        for i, (_, s) in enumerate(d):
            ax.text(s + 1, i, f"{s:.0f} %", va="center", fontsize=8.5, color=TINTA)
        ax.set_xlim(0, 70)
        _estilo(ax, c)
        ax.grid(False)
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
    fig.suptitle("Principales destinos en 2025 (% del valor exportado)", x=0.01, ha="left", fontsize=12,
                 fontweight="bold", color=TINTA)
    _fuente(fig, "Fuente: SUNAT, principales subpartidas no tradicionales por país destino. Mango: solo cubre el 60 % del valor.")
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(FIG / "33_destinos.png")
    plt.close(fig)


def fig_estacionalidad(con) -> None:
    filas = con.execute("""WITH a AS (SELECT anio, mes, valor_musd / sum(valor_musd) OVER (PARTITION BY anio) s
        FROM h_agro_mensual WHERE anio BETWEEN 2015 AND 2025) SELECT mes, 100 * avg(s) FROM a GROUP BY 1 ORDER BY 1""").fetchall()
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Dic"]
    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=130)
    ax.bar(meses, [v for _, v in filas], color=SERIES[0], width=0.65)
    for i, (_, v) in enumerate(filas):
        ax.text(i, v + 0.2, f"{v:.1f}".replace(".", ","), ha="center", fontsize=8.5, color=TINTA)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f} %"))
    _estilo(ax, "La campaña agroexportadora: octubre a enero", "% promedio del año exportado en cada mes, 2015–2025")
    _fuente(fig, "Fuente: BCRP, serie PN38830BM (agroexportaciones no tradicionales).")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "34_estacionalidad.png")
    plt.close(fig)


def fig_paita(con) -> None:
    filas = con.execute("""SELECT p.cultivo, h.anio, sum(h.valor_fob) FROM h_producto_aduana h JOIN d_producto p USING (codigo)
        WHERE aduana = 'PAITA' AND p.cultivo IN ('Café','Uva','Mango','Banano','Palta') GROUP BY 1, 2 ORDER BY 2""").fetchall()
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=130)
    finales = []
    for i, c in enumerate(["Café", "Uva", "Mango", "Banano", "Palta"]):
        xs = [a for cc, a, _ in filas if cc == c]
        ys = [v for cc, _, v in filas if cc == c]
        if xs:
            ax.plot(xs, ys, color=SERIES[i], linewidth=2.2, marker="o" if len(xs) < 5 else None, markersize=5)
            finales.append((f"{c}  {ys[-1] / 1e6:,.0f}".replace(",", " "), xs[-1], ys[-1], SERIES[i]))
    ax.yaxis.set_major_formatter(FuncFormatter(_millones))
    ax.set_xlim(2009, 2028)
    _anios(ax)
    _etiquetas_finales(ax, finales)
    _estilo(ax, "Exportado por la aduana de Paita (foco Piura)",
            "Millones de US$ FOB · solo años en que el producto entra en el top de Paita")
    _fuente(fig, "Fuente: SUNAT, principales productos exportados por aduana. Por Paita sale también café de otras regiones.")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / "35_paita.png")
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    c = conectar()
    for f in (fig_cultivos, fig_concentracion, fig_destinos, fig_estacionalidad, fig_paita):
        f(c)
        print(f"✓ {f.__name__}")
    sys.exit(0)

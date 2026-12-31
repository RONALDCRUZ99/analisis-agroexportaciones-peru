"""Genera docs/INDICADORES.md y data/public/indicadores.json desde las fichas (fichas.py) y el DAX (generar_medidas.py).

Así la documentación, la descripción en Power BI y el tablero web dicen siempre lo mismo.
Uso: python powerbi/generar_docs.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from fichas import FICHAS, TIPOS
from generar_medidas import COLORES, MEDIDAS
from iconos import DE_CULTIVO, GLIFOS

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "docs" / "INDICADORES.md"
JSON = RAIZ / "data" / "public" / "indicadores.json"
ICONOS = RAIZ / "data" / "public" / "iconos.json"  # mismos trazos para el tablero web


def registros() -> list[dict]:
    salida = []
    for nombre, dax, formato, carpeta, imagen in MEDIDAS:
        salida.append({"nombre": nombre, "carpeta": carpeta, "formato": formato, "dax": dax.strip("\n"),
                       "es_imagen": imagen, **FICHAS[nombre]})
    return salida


def markdown(filas: list[dict]) -> str:
    cuenta = Counter(f["tipo"] for f in filas)
    s = ["# Indicadores del tablero · fichas", "",
         "> Generado por `python powerbi/generar_docs.py` desde `powerbi/fichas.py` y `powerbi/generar_medidas.py`.",
         "> No editar a mano: cambia la ficha y vuelve a generar. La misma descripción aparece en Power BI al pasar el",
         "> mouse sobre cada medida.", "",
         "## Cómo leer una ficha", "",
         "Cada medida lleva su **tipo de indicador**, su **forma**, la pregunta que responde, la fórmula en palabras y en",
         "DAX y, sobre todo, **por qué se calcula así**. Cuando hay una lectura equivocada frecuente va como **trampa**, y",
         "cuando un número necesita otro al lado para no engañar, como **contrapeso** (la *medida de balance* del IHI).",
         "Es el mismo formato de los artículos [Cómo armar un buen KPI](https://rcruzh.com/articulos/como-armar-un-buen-kpi)",
         "e [Idioma de una agroexportadora](https://rcruzh.com/articulos/idioma-de-una-agroexportadora).", "",
         "### Tipos de indicador (David Parmenter)", "",
         "| Tipo | Qué es | Frecuencia típica |", "|---|---|---|",
         "| **KRI** · indicador clave de resultado | El resultado acumulado de muchas acciones: dice si la estrategia funcionó | Mensual a anual |",
         "| **RI** · indicador de resultado | Lo que lograron varios equipos juntos, sin mostrar qué aportó cada uno | Semanal a mensual |",
         "| **PI** · indicador de desempeño | Lo que un equipo concreto debe ejecutar | Diaria a semanal |",
         "| **KPI** · indicador clave de desempeño | Un PI que mide un factor crítico de éxito y sigue la alta dirección | Diaria o en tiempo real |",
         "",
         "**Por qué aquí no hay PI ni KPI.** Este tablero mira el **mercado** (todo el sector exportador), no una empresa.",
         "Ningún equipo ejecuta directamente «la exportación de uva del Perú»: es el resultado de cientos de empresas, del",
         "clima y de los mercados. Por eso sus cifras son KRI (cómo le fue al sector) o RI (cómo le fue a un cultivo, destino",
         "o grupo de empresas). Una agroexportadora los usa como **referencia**: si su precio por kilo de uva cae 5 % y el del",
         "país sube 3 %, el problema es suyo; si ambos caen, es el mercado. Sus KPI (p. ej. kilos embarcados a tiempo por",
         "semana) se miden con sus propios datos.", "",
         "Además hay medidas **Cálculo** (auxiliares, no se leen solas) y **Formato** (texto, color o imagen).", "",
         "| Tipo | Medidas |", "|---|---|"]
    s += [f"| {t} | {cuenta.get(t, 0)} |" for t in TIPOS] + [f"| **Total** | **{len(filas)}** |", ""]
    s += ["### Forma", "",
          "- **Suma**: se agrega sumando (dólares, toneladas).",
          "- **Razón**: A ÷ B de distinta naturaleza (dólares ÷ kilos). Siempre **cociente de sumas**, nunca promedio de razones.",
          "- **Proporción**: parte ÷ todo de la misma naturaleza (dólares de un cultivo ÷ dólares del agro).",
          "- **Variación**: (actual − anterior) ÷ anterior, comparando el mismo periodo.",
          "- **Posición**, **Conteo**, **Texto**.", ""]

    carpeta = None
    for f in filas:
        if f["carpeta"] != carpeta:
            carpeta = f["carpeta"]
            s += [f"## {carpeta}", ""]
        s += [f"### {f['nombre']}", "",
              f"**{f['tipo']}** · {f['forma']}" + (f" · formato `{f['formato']}`" if f["formato"] else ""), "",
              f"**Pregunta.** {f['pregunta']}", "",
              f"**Fórmula.** {f['como']}", "",
              f"**Por qué así.** {f['porque']}", ""]
        if f.get("trampa"):
            s += [f"**Trampa.** {f['trampa']}", ""]
        if f.get("contrapeso"):
            s += [f"**Contrapeso.** {f['contrapeso']}", ""]
        if f["es_imagen"] or f["dax"].count("\n") > 12:
            s += ["<details><summary>DAX</summary>", "", "```dax", f["dax"], "```", "", "</details>", ""]
        else:
            s += ["```dax", f"{f['nombre']} =", f["dax"], "```", ""]
    return "\n".join(s)


if __name__ == "__main__":
    filas = registros()
    MD.write_text(markdown(filas), encoding="utf-8")
    JSON.write_text(json.dumps({"tipos": TIPOS, "medidas": filas}, ensure_ascii=False, indent=1), encoding="utf-8")
    ICONOS.write_text(json.dumps({"glifos": GLIFOS, "de_cultivo": DE_CULTIVO, "colores_powerbi": COLORES},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"✓ {len(filas)} fichas → {MD.relative_to(RAIZ)} y {JSON.relative_to(RAIZ)}")

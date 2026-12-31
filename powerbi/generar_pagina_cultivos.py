"""Genera la página «Cultivos» del informe Power BI (formato PBIR, solo visuales nativos).

Escribe AGRO.Report/definition/pages/<pagina>/visuals/*/visual.json y las interacciones de la página.
Cerrar Power BI Desktop antes de correrlo (no relee archivos con el proyecto abierto).

Uso: python powerbi/generar_pagina_cultivos.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

PAGINA = Path(__file__).parent / "AGRO.Report" / "definition" / "pages" / "2c8d1c2b05022d1d5921"
ESQUEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json"
PRINCIPALES = ["Uva", "Arándano", "Palta", "Mango"]  # D-008
VERDE, VERDE_OSCURO, TINTA, TINTA2 = "#2E7D32", "#1B5E20", "#1B3A1B", "#5D6B4E"


def lit(valor: str) -> dict:
    return {"expr": {"Literal": {"Value": valor}}}


def texto(valor: str) -> dict:
    return lit("'" + valor.replace("'", "''") + "'")


def color(hex_: str) -> dict:
    return {"solid": {"color": texto(hex_)}}


def col(tabla: str, columna: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": columna}}


def med(nombre: str, tabla: str = "_Medidas") -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": nombre}}


def proy(campo: dict, nombre_visible: str | None = None) -> dict:
    clave = "Column" if "Column" in campo else "Measure"
    tabla = campo[clave]["Expression"]["SourceRef"]["Entity"]
    prop = campo[clave]["Property"]
    p = {"field": campo, "queryRef": f"{tabla}.{prop}", "nativeQueryRef": prop}
    if nombre_visible:
        p["displayName"] = nombre_visible
    return p


def contenedor(titulo: str | None, fondo: str = "#FFFFFF", borde_color: str | None = None) -> dict:
    obj = {
        "background": [{"properties": {"show": lit("true"), "color": color(fondo), "transparency": lit("0D")}}],
        "dropShadow": [{"properties": {"show": lit("true")}}],
    }
    if titulo:
        obj["title"] = [{"properties": {"show": lit("true"), "text": texto(titulo), "fontColor": color(TINTA),
                                         "fontSize": lit("13D"), "bold": lit("true")}}]
    else:
        obj["title"] = [{"properties": {"show": lit("false")}}]
    if borde_color:
        obj["border"] = [{"properties": {"show": lit("true"), "color": color(borde_color), "radius": lit("12D")}}]
    return obj


def visual(nombre: str, x: int, y: int, w: int, h: int, z: int, cuerpo: dict) -> tuple[str, dict]:
    return nombre, {"$schema": ESQUEMA, "name": nombre,
                    "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": cuerpo}


def filtro_in(tabla: str, columna: str, valores: list[str]) -> dict:
    return {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": tabla, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": columna}}],
                           "Values": [[{"Literal": {"Value": v}}] for v in valores]}}}]}}


def tarjeta(nombre, x, y, titulo, medida, color_valor, z, medida_color=None):
    etiqueta = {"fontSize": lit("30D"), "color": color(color_valor)}
    if medida_color:
        etiqueta["color"] = {"solid": {"color": {"expr": med(medida_color)}}}
    return visual(nombre, x, y, 388, 120, z, {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proy(med(medida))]}}},
        "objects": {"labels": [{"properties": etiqueta}], "categoryLabels": [{"properties": {"show": lit("false")}}]},
        "visualContainerObjects": contenedor(titulo, borde_color=color_valor),
    })


def construir() -> list[tuple[str, dict]]:
    v = []
    # Cabecera
    v.append(visual("cabecera", 20, 16, 1460, 96, 1, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "🌱  Agroexportaciones del Perú",
                           "textStyle": {"fontWeight": "bold", "fontSize": "26pt", "color": "#FFFFFF"}}]},
            {"textRuns": [{"value": "Foco Piura · fuentes públicas: SUNAT y BCRP · se actualiza cada mes",
                           "textStyle": {"fontSize": "12pt", "color": "#E8F5E9"}}]},
        ]}}]},
        "visualContainerObjects": contenedor(None, fondo=VERDE),
    }))
    v.append(visual("corte", 1500, 16, 400, 96, 2, {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proy(med("Último mes SUNAT"))]}}},
        "objects": {"labels": [{"properties": {"fontSize": lit("18D"), "color": color(VERDE_OSCURO)}}],
                    "categoryLabels": [{"properties": {"show": lit("false")}}]},
        "visualContainerObjects": contenedor("📅 Datos SUNAT hasta", borde_color=VERDE),
    }))
    # Filtros
    v.append(visual("filtroAnio", 20, 128, 260, 120, 3, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_anio", "anio"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Dropdown")}}],
                    "selection": [{"properties": {"singleSelect": lit("true")}}],
                    "general": [{"properties": {"filter": filtro_in("d_anio", "anio", ["2025L"])}}]},
        "visualContainerObjects": contenedor("📆 Año"),
    }))
    v.append(visual("filtroCultivo", 20, 264, 260, 796, 4, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_cultivo", "cultivo"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Basic")}}],
                    "selection": [{"properties": {"singleSelect": lit("false"), "selectAllCheckboxEnabled": lit("true")}}],
                    "general": [{"properties": {
                        "filter": filtro_in("d_cultivo", "cultivo", [f"'{c}'" for c in PRINCIPALES])}}]},
        "visualContainerObjects": contenedor("🌿 Cultivos"),
    }))
    # Indicadores
    v.append(tarjeta("kpiExportacion", 300, 128, "💵 Exportación (millones US$ FOB)", "Exportación millones US$",
                     VERDE_OSCURO, 5))
    v.append(tarjeta("kpiVariacion", 704, 128, "📈 Variación vs año anterior", "Variación texto", VERDE, 6,
                     medida_color="Color variación"))
    v.append(tarjeta("kpiVolumen", 1108, 128, "⚖️ Volumen (toneladas)", "Peso toneladas", "#6D4C41", 7))
    v.append(tarjeta("kpiPrecio", 1512, 128, "🏷️ Precio promedio (US$/kg)", "Precio US$/kg", "#B07D00", 8))
    # Evolución anual (no la corta el filtro de año: ver interacciones)
    v.append(visual("lineaAnual", 300, 264, 800, 390, 9, {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [proy(col("d_anio", "anio"), "Año")]},
            "Y": {"projections": [proy(med("Exportación millones US$"))]},
            "Series": {"projections": [proy(col("d_cultivo", "cultivo"))]}},
            "sortDefinition": {"sort": [{"field": col("d_anio", "anio"), "direction": "Ascending"}]}},
        "objects": {"lineStyles": [{"properties": {"strokeWidth": lit("3L")}}],
                    "legend": [{"properties": {"show": lit("true"), "position": texto("Top")}}]},
        "visualContainerObjects": contenedor("📊 Evolución anual por cultivo (millones US$)"),
    }))
    # Campaña mes a mes del año elegido
    v.append(visual("campanaMensual", 1116, 264, 784, 390, 10, {
        "visualType": "clusteredColumnChart",
        "query": {"queryState": {
            "Category": {"projections": [proy(col("d_mes", "nombre_mes"), "Mes")]},
            "Y": {"projections": [proy(med("Exportación mensual millones US$"))]},
            "Series": {"projections": [proy(col("d_cultivo", "cultivo"))]}},
            "sortDefinition": {"sort": [{"field": col("d_mes", "nombre_mes"), "direction": "Ascending"}]}},
        "objects": {"legend": [{"properties": {"show": lit("true"), "position": texto("Top")}}]},
        "visualContainerObjects": contenedor("🗓️ Campaña mes a mes del año elegido (millones US$)"),
    }))
    # Fichas por cultivo (imágenes SVG de la medida «SVG Cultivo»)
    v.append(visual("fichasCultivo", 300, 670, 620, 390, 11, {
        "visualType": "tableEx",
        "query": {"queryState": {"Values": {"projections": [
            proy(col("d_cultivo", "cultivo"), "Cultivo"), proy(med("SVG Cultivo"), "Ficha")]}},
            "sortDefinition": {"sort": [{"field": col("d_cultivo", "cultivo"), "direction": "Ascending"}]}},
        "objects": {"grid": [{"properties": {"imageHeight": lit("84D"), "gridHorizontal": lit("false"),
                                             "rowPadding": lit("4D")}}]},
        "visualContainerObjects": contenedor("🧺 Fichas del año elegido"),
    }))
    # Precio por kilo por cultivo
    v.append(visual("precioCultivo", 936, 670, 964, 390, 12, {
        "visualType": "clusteredBarChart",
        "query": {"queryState": {
            "Category": {"projections": [proy(col("d_cultivo", "cultivo"), "Cultivo")]},
            "Y": {"projections": [proy(med("Precio US$/kg"))]}},
            "sortDefinition": {"sort": [{"field": med("Precio US$/kg"), "direction": "Descending"}]}},
        "objects": {"labels": [{"properties": {"show": lit("true")}}],
                    "dataPoint": [{"properties": {"fill": color("#7CB342")}}]},
        "visualContainerObjects": contenedor("🏷️ Precio promedio por kilo (US$/kg) del año elegido"),
    }))
    return v


if __name__ == "__main__":
    carpeta = PAGINA / "visuals"
    if carpeta.exists():
        shutil.rmtree(carpeta)
    for nombre, cuerpo in construir():
        destino = carpeta / nombre / "visual.json"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(cuerpo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pagina = json.loads((PAGINA / "page.json").read_text(encoding="utf-8"))
    pagina["displayName"] = "Cultivos"
    pagina["visualInteractions"] = [{"source": "filtroAnio", "target": "lineaAnual", "type": "NoFilter"}]
    (PAGINA / "page.json").write_text(json.dumps(pagina, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {len(list(carpeta.iterdir()))} visuales en la página «Cultivos»")

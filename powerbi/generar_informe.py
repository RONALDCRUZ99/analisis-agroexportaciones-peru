"""Genera las páginas del informe Power BI (formato PBIR, solo visuales nativos).

Páginas: Cultivos · Mercados · Empresas · Piura (Paita). Cada una con cabecera, filtros y tarjetas en el estilo
agro (tema AgroPeru). Cerrar Power BI Desktop antes de correrlo (no relee archivos con el proyecto abierto).

Uso: python powerbi/generar_informe.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

PAGINAS = Path(__file__).parent / "AGRO.Report" / "definition" / "pages"
ESQUEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json"
ESQUEMA_PAGINA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.2.0/schema.json"
PRINCIPALES = ["Uva", "Arándano", "Palta", "Mango"]  # D-008
VERDE, VERDE_OSCURO, TINTA, TIERRA, ORO = "#2E7D32", "#1B5E20", "#1B3A1B", "#6D4C41", "#B07D00"
ANIO_EN_CURSO, ULTIMO_CERRADO = 2026, 2025


# --- Expresiones PBIR -------------------------------------------------------------------------------------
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
    tabla, prop = campo[clave]["Expression"]["SourceRef"]["Entity"], campo[clave]["Property"]
    p = {"field": campo, "queryRef": f"{tabla}.{prop}", "nativeQueryRef": prop}
    if nombre_visible:
        p["displayName"] = nombre_visible
    return p


def filtro_in(tabla: str, columna: str, valores: list[str]) -> dict:
    return {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": tabla, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": columna}}],
                           "Values": [[{"Literal": {"Value": v}}] for v in valores]}}}]}}


def contenedor(titulo: str | None, fondo: str = "#FFFFFF", borde: str | None = None) -> dict:
    obj = {"background": [{"properties": {"show": lit("true"), "color": color(fondo), "transparency": lit("0D")}}],
           "dropShadow": [{"properties": {"show": lit("true")}}]}
    obj["title"] = ([{"properties": {"show": lit("true"), "text": texto(titulo), "fontColor": color(TINTA),
                                     "fontSize": lit("13D"), "bold": lit("true")}}] if titulo
                    else [{"properties": {"show": lit("false")}}])
    if borde:
        obj["border"] = [{"properties": {"show": lit("true"), "color": color(borde), "radius": lit("12D")}}]
    return obj


# --- Visuales -----------------------------------------------------------------------------------------------
def visual(nombre, x, y, w, h, z, cuerpo) -> tuple[str, dict]:
    return nombre, {"$schema": ESQUEMA_VISUAL, "name": nombre,
                    "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": cuerpo}


def cabecera(titulo: str, subtitulo: str, z: int = 1):
    return visual("cabecera", 20, 16, 1460, 96, z, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": titulo, "textStyle": {"fontWeight": "bold", "fontSize": "26pt", "color": "#FFFFFF"}}]},
            {"textRuns": [{"value": subtitulo, "textStyle": {"fontSize": "12pt", "color": "#E8F5E9"}}]}]}}]},
        "visualContainerObjects": contenedor(None, fondo=VERDE)})


def nota(nombre, x, y, w, h, z, mensaje: str):
    return visual(nombre, x, y, w, h, z, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": mensaje, "textStyle": {"fontSize": "10pt", "color": "#5D6B4E"}}]}]}}]},
        "visualContainerObjects": contenedor(None, fondo="#FFFDF5", borde="#E8E4D8")})


def tarjeta(nombre, x, y, w, titulo, medida, color_valor, z, medida_color=None, h=120, tam="28D"):
    etiqueta = {"fontSize": lit(tam), "color": color(color_valor)}
    if medida_color:
        etiqueta["color"] = {"solid": {"color": {"expr": med(medida_color)}}}
    return visual(nombre, x, y, w, h, z, {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proy(med(medida))]}}},
        "objects": {"labels": [{"properties": etiqueta}], "categoryLabels": [{"properties": {"show": lit("false")}}]},
        "visualContainerObjects": contenedor(titulo, borde=color_valor)})


def filtro_anio(x, y, w, h, z, defecto: int, titulo="📆 Año"):
    return visual("filtroAnio", x, y, w, h, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_anio", "anio"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Dropdown")}}],
                    "selection": [{"properties": {"singleSelect": lit("true")}}],
                    "general": [{"properties": {"filter": filtro_in("d_anio", "anio", [f"{defecto}L"])}}]},
        "visualContainerObjects": contenedor(titulo)})


def filtro_cultivo(x, y, w, h, z):
    return visual("filtroCultivo", x, y, w, h, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_cultivo", "cultivo"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Basic")}}],
                    "selection": [{"properties": {"singleSelect": lit("false"), "selectAllCheckboxEnabled": lit("true")}}],
                    "general": [{"properties": {
                        "filter": filtro_in("d_cultivo", "cultivo", [f"'{c}'" for c in PRINCIPALES])}}]},
        "syncGroup": {"groupName": "cultivo", "fieldChanges": True, "filterChanges": True},
        "visualContainerObjects": contenedor("🌿 Cultivos")})


def grafico(nombre, x, y, w, h, z, tipo, titulo, categoria, valor, serie=None, orden=None, desc=False, etiquetas=False,
            relleno=None):
    estado = {"Category": {"projections": [categoria]}, "Y": {"projections": [valor]}}
    if serie:
        estado["Series"] = {"projections": [serie]}
    query = {"queryState": estado}
    if orden:
        query["sortDefinition"] = {"sort": [{"field": orden, "direction": "Descending" if desc else "Ascending"}]}
    objetos = {"legend": [{"properties": {"show": lit("true" if serie else "false"), "position": texto("Top")}}]}
    if etiquetas:
        objetos["labels"] = [{"properties": {"show": lit("true")}}]
    if relleno:
        objetos["dataPoint"] = [{"properties": {"fill": color(relleno)}}]
    if tipo == "lineChart":
        objetos["lineStyles"] = [{"properties": {"strokeWidth": lit("3L")}}]
    return visual(nombre, x, y, w, h, z, {"visualType": tipo, "query": query, "objects": objetos,
                                          "visualContainerObjects": contenedor(titulo)})


# --- Páginas ------------------------------------------------------------------------------------------------
def pagina_cultivos():
    v = [cabecera("🌱  Agroexportaciones del Perú", "Foco Piura · fuentes públicas: SUNAT y BCRP · se actualiza cada mes"),
         tarjeta("corte", 1500, 16, 400, "📅 Datos SUNAT hasta", "Último mes SUNAT", VERDE_OSCURO, 2, h=96, tam="18D"),
         filtro_anio(20, 128, 260, 120, 3, ANIO_EN_CURSO),
         filtro_cultivo(20, 264, 260, 796, 4),
         tarjeta("kpiPeriodo", 300, 128, 300, "🗓️ Periodo", "Periodo", TIERRA, 5, tam="20D"),
         tarjeta("kpiExportacion", 616, 128, 316, "💵 Exportación (millones US$)", "Exportación millones US$", VERDE_OSCURO, 6),
         tarjeta("kpiVariacion", 948, 128, 316, "📈 Variación (mismo periodo)", "Variación texto", VERDE, 7,
                 medida_color="Color variación"),
         tarjeta("kpiVolumen", 1280, 128, 300, "⚖️ Volumen", "Volumen texto", TIERRA, 8, tam="20D"),
         tarjeta("kpiPrecio", 1596, 128, 304, "🏷️ Precio promedio", "Precio texto", ORO, 9, tam="20D"),
         grafico("lineaAnual", 300, 264, 800, 390, 10, "lineChart", "📊 Evolución anual por cultivo (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Exportación millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_anio", "anio")),
         grafico("campanaMensual", 1116, 264, 784, 390, 11, "clusteredColumnChart",
                 "🗓️ Campaña mes a mes del año elegido (millones US$)",
                 proy(col("d_mes", "nombre_mes"), "Mes"), proy(med("Exportación mensual millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_mes", "nombre_mes")),
         visual("fichasCultivo", 300, 670, 620, 390, 12, {
             "visualType": "tableEx",
             "query": {"queryState": {"Values": {"projections": [proy(col("d_cultivo", "cultivo"), "Cultivo"),
                                                                 proy(med("SVG Cultivo"), "Ficha")]}},
                       "sortDefinition": {"sort": [{"field": col("d_cultivo", "cultivo"), "direction": "Ascending"}]}},
             "objects": {"grid": [{"properties": {"imageHeight": lit("84D"), "gridHorizontal": lit("false")}}]},
             "visualContainerObjects": contenedor("🧺 Fichas del periodo elegido")}),
         grafico("precioCultivo", 936, 670, 964, 390, 13, "clusteredBarChart",
                 "🏷️ Precio por kilo (US$/kg) · años cerrados",
                 proy(col("d_cultivo", "cultivo"), "Cultivo"), proy(med("Precio US$/kg")),
                 orden=med("Precio US$/kg"), desc=True, etiquetas=True, relleno="#7CB342")]
    return "2c8d1c2b05022d1d5921", "Cultivos", v, [("filtroAnio", "lineaAnual")]


def pagina_mercados():
    v = [cabecera("🌍  Mercados de destino", "¿A dónde va la fruta del Perú? · SUNAT, principales subpartidas por país"),
         tarjeta("corte", 1500, 16, 400, "📅 Datos anuales hasta", "Último mes SUNAT", VERDE_OSCURO, 2, h=96, tam="18D"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         filtro_cultivo(20, 264, 260, 796, 4),
         tarjeta("kpiDestinos", 300, 128, 520, "🚢 Exportado a los destinos (millones US$)",
                 "Exportación a destino millones US$", VERDE_OSCURO, 5),
         tarjeta("kpiPaises", 836, 128, 520, "🌐 Países de destino", "Países de destino", "#00838F", 6),
         tarjeta("kpiPrincipal", 1372, 128, 528, "🏆 Principal destino", "Principal destino", ORO, 7, tam="20D"),
         grafico("rankingPaises", 300, 264, 800, 796, 8, "clusteredBarChart", "🌎 Destinos (millones US$)",
                 proy(col("d_pais", "pais"), "País"), proy(med("Exportación a destino millones US$")),
                 orden=med("Exportación a destino millones US$"), desc=True, etiquetas=True, relleno="#00838F"),
         visual("matrizDestinos", 1116, 264, 784, 600, 9, {
             "visualType": "pivotTable",
             "query": {"queryState": {"Rows": {"projections": [proy(col("d_pais", "pais"), "País")]},
                                      "Columns": {"projections": [proy(col("d_cultivo", "cultivo"))]},
                                      "Values": {"projections": [proy(med("Exportación a destino millones US$"))]}},
                       "sortDefinition": {"sort": [{"field": med("Exportación a destino millones US$"),
                                                    "direction": "Descending"}]}},
             "visualContainerObjects": contenedor("🧮 Destino × cultivo (millones US$)")}),
         nota("notaMercados", 1116, 880, 784, 180, 10,
              "ℹ️ SUNAT publica las principales subpartidas de cada país: cubren el 98 % del valor de uva, arándano y "
              "palta, pero solo el 60 % del mango (fresco, congelado y conserva se reparten). Datos anuales: el año en "
              "curso aparece cuando SUNAT publica el anuario.")]
    return "mercados", "Mercados", v, []


def pagina_empresas():
    v = [cabecera("🏢  Empresas agroexportadoras", "Ranking del sector agropecuario no tradicional · SUNAT, anuario"),
         tarjeta("corte", 1500, 16, 400, "📅 Datos anuales hasta", "Último mes SUNAT", VERDE_OSCURO, 2, h=96, tam="18D"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         tarjeta("kpiLider", 300, 128, 700, "🥇 Líder del año", "Líder del año", ORO, 4, tam="20D"),
         tarjeta("kpiTop10", 1016, 128, 430, "🎯 Peso de las 10 mayores", "Top 10 % del agro", VERDE, 5),
         tarjeta("kpiTotal", 1462, 128, 438, "💵 Agro no tradicional (millones US$)", "Total agro empresas millones US$",
                 VERDE_OSCURO, 6),
         grafico("rankingEmpresas", 20, 264, 980, 520, 7, "clusteredBarChart", "🏆 Las 10 mayores del año (millones US$)",
                 proy(col("d_empresa", "empresa"), "Empresa"), proy(med("Top 10 millones US$")),
                 orden=med("Top 10 millones US$"), desc=True, etiquetas=True, relleno=VERDE),
         grafico("concentracion", 1016, 264, 884, 520, 8, "lineChart",
                 "📉 Peso de las 10 mayores en el agro (concentración)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Top 10 % del agro")), orden=col("d_anio", "anio")),
         visual("tablaEmpresas", 20, 800, 1300, 260, 9, {
             "visualType": "tableEx",
             "query": {"queryState": {"Values": {"projections": [
                 proy(med("Puesto")), proy(col("d_empresa", "empresa"), "Empresa"),
                 proy(med("Exportación empresa millones US$"), "Millones US$"),
                 proy(med("Participación empresa %"), "% del agro")]}},
                 "sortDefinition": {"sort": [{"field": med("Puesto"), "direction": "Ascending"}]}},
             "visualContainerObjects": contenedor("📋 Detalle del ranking")}),
         nota("notaEmpresas", 1336, 800, 564, 260, 10,
              "ℹ️ SUNAT publica cuánto exporta cada empresa, pero no qué cultivo exporta cada una: por eso esta página no "
              "se filtra por cultivo (D-008). Los nombres están unificados entre años (D-006) y las personas naturales "
              "van protegidas por SUNAT (Ley 29733).")]
    return "empresas", "Empresas", v, [("filtroAnio", "concentracion")]


def pagina_piura():
    v = [cabecera("🌞  Piura · aduana de Paita", "Lo que sale por Paita: uva, mango, banano, palta y café del norte"),
         tarjeta("corte", 1500, 16, 400, "📅 Datos anuales hasta", "Último mes SUNAT", VERDE_OSCURO, 2, h=96, tam="18D"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         filtro_cultivo(20, 264, 260, 796, 4),
         tarjeta("kpiPaita", 300, 128, 520, "🚢 Exportado por Paita (millones US$, todo)", "Paita total millones US$",
                 VERDE_OSCURO, 5),
         tarjeta("kpiPeso", 836, 128, 520, "🇵🇪 Peso de Paita en el Perú", "Peso de Paita en el Perú %", "#00838F", 6),
         tarjeta("kpiAgroPaita", 1372, 128, 528, "🍇 Cultivos seleccionados por Paita (millones US$)",
                 "Paita agro millones US$", "#6A1B9A", 7),
         grafico("lineaPaita", 300, 264, 1000, 520, 8, "lineChart", "📊 Cultivos exportados por Paita (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Paita agro millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_anio", "anio")),
         grafico("trimestresPaita", 1316, 264, 584, 520, 9, "clusteredColumnChart",
                 "🗓️ Paita por trimestre del año elegido (millones US$, todo)",
                 proy(col("h_aduana", "Trimestre texto"), "Trimestre"), proy(med("Paita trimestral millones US$")),
                 orden=col("h_aduana", "Trimestre texto"), etiquetas=True, relleno="#F2A900"),
         nota("notaPaita", 300, 800, 1600, 260, 10,
              "ℹ️ Paita no es igual a Piura: por esta aduana sale también café de Cajamarca y Amazonas, y parte de la fruta "
              "de Piura puede salir por otras aduanas. SUNAT lista solo los principales productos de cada aduana. El cuarto "
              "trimestre concentra la campaña de uva de Piura (noviembre y diciembre).")]
    return "piura", "Piura (Paita)", v, [("filtroAnio", "lineaPaita")]


def escribir(nombre: str, titulo: str, visuales: list, sin_filtro: list[tuple[str, str]]) -> None:
    carpeta = PAGINAS / nombre
    if (carpeta / "visuals").exists():
        shutil.rmtree(carpeta / "visuals")
    for vn, cuerpo in visuales:
        destino = carpeta / "visuals" / vn / "visual.json"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(cuerpo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pagina = {"$schema": ESQUEMA_PAGINA, "name": nombre, "displayName": titulo, "displayOption": "FitToPage",
              "height": 1080, "width": 1920}
    if sin_filtro:
        pagina["visualInteractions"] = [{"source": s, "target": t, "type": "NoFilter"} for s, t in sin_filtro]
    (carpeta / "page.json").write_text(json.dumps(pagina, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    orden = []
    for fn in (pagina_cultivos, pagina_mercados, pagina_empresas, pagina_piura):
        nombre, titulo, visuales, sin_filtro = fn()
        escribir(nombre, titulo, visuales, sin_filtro)
        orden.append(nombre)
        print(f"✓ {titulo}: {len(visuales)} visuales")
    meta = PAGINAS / "pages.json"
    m = json.loads(meta.read_text(encoding="utf-8"))
    m["pageOrder"], m["activePageName"] = orden, orden[0]
    meta.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

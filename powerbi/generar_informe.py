"""Genera las páginas del informe Power BI (formato PBIR, solo visuales nativos).

Páginas: Cultivos · Mercados · Empresas · Piura (Paita). Cada una con cabecera, filtros y tarjetas en el estilo
agro (tema AgroPeru) e íconos propios (iconos.py, estilo rcruzh.com). Cerrar Power BI Desktop antes de correrlo (no relee archivos con el proyecto abierto).

Uso: python powerbi/generar_informe.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from iconos import archivo

INFORME = Path(__file__).parent / "AGRO.Report"
PAGINAS = INFORME / "definition" / "pages"
REPORTE = INFORME / "definition" / "report.json"
RECURSOS = INFORME / "StaticResources" / "RegisteredResources"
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


def contenedor(titulo: str | None, fondo: str = "#FFFFFF", borde: str | None = None, sombra: bool = True) -> dict:
    obj = {"background": [{"properties": {"show": lit("true"), "color": color(fondo), "transparency": lit("0D")}}],
           "dropShadow": [{"properties": {"show": lit("true" if sombra else "false")}}]}
    obj["title"] = ([{"properties": {"show": lit("true"), "text": texto(titulo), "fontColor": color(TINTA),
                                     "fontSize": lit("13D"), "bold": lit("true")}}] if titulo
                    else [{"properties": {"show": lit("false")}}])
    if borde:
        obj["border"] = [{"properties": {"show": lit("true"), "color": color(borde), "radius": lit("12D")}}]
    return obj


# --- Íconos (archivos SVG registrados en el informe) -------------------------------------------------------
USADOS: dict[str, tuple[str, str, bool]] = {}  # archivo → (glifo, color, fondo)


def recurso(glifo: str, tinta: str, fondo: bool = True) -> str:
    nombre = f"icono-{glifo}-{tinta.lstrip('#').lower()}{'' if fondo else '-solo'}.svg"
    USADOS[nombre] = (glifo, tinta, fondo)
    return nombre


def imagen(nombre, x, y, w, h, z, glifo, tinta, fondo=True, fondo_visual=None):
    obj = {"background": [{"properties": {"show": lit("true" if fondo_visual else "false")}}],
           "title": [{"properties": {"show": lit("false")}}], "dropShadow": [{"properties": {"show": lit("false")}}]}
    if fondo_visual:
        obj["background"][0]["properties"].update({"color": color(fondo_visual), "transparency": lit("0D")})
    return visual(nombre, x, y, w, h, z, {
        "visualType": "image",
        "objects": {"general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {
                        "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": recurso(glifo, tinta, fondo)}}}}}],
                    "imageScaling": [{"properties": {"imageScalingType": texto("Fit")}}]},
        "visualContainerObjects": obj})


# --- Visuales -----------------------------------------------------------------------------------------------
def visual(nombre, x, y, w, h, z, cuerpo) -> tuple[str, dict]:
    return nombre, {"$schema": ESQUEMA_VISUAL, "name": nombre,
                    "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": cuerpo}


def cabecera(titulo: str, subtitulo: str, glifo: str) -> list:
    """Banda verde: ícono blanco a la izquierda + título y subtítulo."""
    return [imagen("cabeceraIcono", 20, 16, 96, 96, 1, glifo, "#FFFFFF", fondo=False, fondo_visual=VERDE),
            visual("cabecera", 116, 16, 1364, 96, 1, {
                "visualType": "textbox",
                "objects": {"general": [{"properties": {"paragraphs": [
                    {"textRuns": [{"value": titulo, "textStyle": {"fontWeight": "bold", "fontSize": "26pt", "color": "#FFFFFF"}}]},
                    {"textRuns": [{"value": subtitulo, "textStyle": {"fontSize": "12pt", "color": "#E8F5E9"}}]}]}}]},
                "visualContainerObjects": contenedor(None, fondo=VERDE, sombra=False)})]


def tarjeta(nombre, x, y, w, titulo, medida, tinta, z, glifo, medida_color=None, h=120, tam="28D") -> list:
    """Tarjeta con su ícono (cuadro suave del mismo color) en la esquina superior derecha."""
    etiqueta = {"fontSize": lit(tam), "color": color(tinta)}
    if medida_color:
        etiqueta["color"] = {"solid": {"color": {"expr": med(medida_color)}}}
    lado = 40 if h >= 110 else 32
    return [visual(nombre, x, y, w, h, z, {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [proy(med(medida))]}}},
                "objects": {"labels": [{"properties": etiqueta}], "categoryLabels": [{"properties": {"show": lit("false")}}]},
                "visualContainerObjects": contenedor(titulo, borde=tinta)}),
            imagen(nombre + "Icono", x + w - lado - 12, y + 10, lado, lado, z + 50, glifo, tinta)]


def filtro_anio(x, y, w, h, z, defecto: int):
    return visual("filtroAnio", x, y, w, h, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_anio", "anio"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Dropdown")}}],
                    "selection": [{"properties": {"singleSelect": lit("true")}}],
                    "general": [{"properties": {"filter": filtro_in("d_anio", "anio", [f"{defecto}L"])}}]},
        "visualContainerObjects": contenedor("Año")})


def filtro_cultivo(x, y, w, h, z):
    return visual("filtroCultivo", x, y, w, h, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(col("d_cultivo", "cultivo"))]}}},
        "objects": {"data": [{"properties": {"mode": texto("Basic")}}],
                    "selection": [{"properties": {"singleSelect": lit("false"), "selectAllCheckboxEnabled": lit("true")}}],
                    "general": [{"properties": {
                        "filter": filtro_in("d_cultivo", "cultivo", [f"'{c}'" for c in PRINCIPALES])}}]},
        "syncGroup": {"groupName": "cultivo", "fieldChanges": True, "filterChanges": True},
        "visualContainerObjects": contenedor("Cultivos")})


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


def corte(titulo: str) -> list:
    return tarjeta("corte", 1500, 16, 400, titulo, "Último mes SUNAT", VERDE_OSCURO, 2, "registro", h=96, tam="18D")


# --- Páginas ------------------------------------------------------------------------------------------------
def pagina_cultivos():
    v = [*cabecera("Agroexportaciones del Perú", "Foco Piura · fuentes públicas: SUNAT y BCRP · se actualiza cada mes", "hoja"),
         *corte("Datos SUNAT hasta"),
         filtro_anio(20, 128, 260, 120, 3, ANIO_EN_CURSO),
         filtro_cultivo(20, 264, 260, 796, 4),
         *tarjeta("kpiPeriodo", 300, 128, 300, "Periodo", "Periodo", TIERRA, 5, "campana", tam="20D"),
         *tarjeta("kpiExportacion", 616, 128, 316, "Exportación (millones US$)", "Exportación millones US$", VERDE_OSCURO, 6,
                  "barco"),
         *tarjeta("kpiVariacion", 948, 128, 316, "Variación (mismo periodo)", "Variación texto", VERDE, 7, "tendencia",
                  medida_color="Color variación"),
         *tarjeta("kpiVolumen", 1280, 128, 300, "Volumen", "Volumen texto", TIERRA, 8, "balanza", tam="20D"),
         *tarjeta("kpiPrecio", 1596, 128, 304, "Precio promedio", "Precio texto", ORO, 9, "etiqueta", tam="20D"),
         grafico("lineaAnual", 300, 264, 800, 390, 10, "lineChart", "Evolución anual por cultivo (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Exportación millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_anio", "anio")),
         grafico("campanaMensual", 1116, 264, 784, 390, 11, "clusteredColumnChart",
                 "Campaña mes a mes del año elegido (millones US$)",
                 proy(col("d_mes", "nombre_mes"), "Mes"), proy(med("Exportación mensual millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_mes", "nombre_mes")),
         visual("fichasCultivo", 300, 670, 620, 390, 12, {
             "visualType": "tableEx",
             "query": {"queryState": {"Values": {"projections": [proy(col("d_cultivo", "cultivo"), "Cultivo"),
                                                                 proy(med("SVG Cultivo"), "Ficha")]}},
                       "sortDefinition": {"sort": [{"field": col("d_cultivo", "cultivo"), "direction": "Ascending"}]}},
             "objects": {"grid": [{"properties": {"imageHeight": lit("84D"), "gridHorizontal": lit("false")}}]},
             "visualContainerObjects": contenedor("Fichas del periodo elegido")}),
         grafico("precioCultivo", 936, 670, 964, 390, 13, "clusteredBarChart",
                 "Precio por kilo (US$/kg) · años cerrados",
                 proy(col("d_cultivo", "cultivo"), "Cultivo"), proy(med("Precio US$/kg")),
                 orden=med("Precio US$/kg"), desc=True, etiquetas=True, relleno="#7CB342")]
    return "2c8d1c2b05022d1d5921", "Cultivos", v, [("filtroAnio", "lineaAnual")]


def pagina_mercados():
    v = [*cabecera("Mercados de destino",
                   "SUNAT, principales subpartidas por país (cubren el 98 % de uva, arándano y palta; el 60 % del mango) · anual",
                   "globo"),
         *corte("Datos anuales hasta"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         filtro_cultivo(20, 264, 260, 796, 4),
         *tarjeta("kpiDestinos", 300, 128, 520, "Exportado a los destinos (millones US$)",
                  "Exportación a destino millones US$", VERDE_OSCURO, 5, "barco"),
         *tarjeta("kpiPaises", 836, 128, 520, "Países de destino", "Países de destino", "#00838F", 6, "globo"),
         *tarjeta("kpiPrincipal", 1372, 128, 528, "Principal destino", "Principal destino", ORO, 7, "destino", tam="20D"),
         grafico("rankingPaises", 300, 264, 800, 796, 8, "clusteredBarChart", "Destinos (millones US$)",
                 proy(col("d_pais", "pais"), "País"), proy(med("Exportación a destino millones US$")),
                 orden=med("Exportación a destino millones US$"), desc=True, etiquetas=True, relleno="#00838F"),
         visual("matrizDestinos", 1116, 264, 784, 390, 9, {
             "visualType": "pivotTable",
             "query": {"queryState": {"Rows": {"projections": [proy(col("d_pais", "pais"), "País")]},
                                      "Columns": {"projections": [proy(col("d_cultivo", "cultivo"))]},
                                      "Values": {"projections": [proy(med("Exportación a destino millones US$"))]}},
                       "sortDefinition": {"sort": [{"field": med("Exportación a destino millones US$"),
                                                    "direction": "Descending"}]}},
             "visualContainerObjects": contenedor("Destino × cultivo (millones US$)")}),
         grafico("evolucionDestinos", 1116, 670, 784, 390, 10, "clusteredColumnChart",
                 "Exportado a los destinos por año (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Exportación a destino millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_anio", "anio"))]
    return "mercados", "Mercados", v, [("filtroAnio", "evolucionDestinos")]


def pagina_empresas():
    v = [*cabecera("Empresas agroexportadoras",
                   "Ranking agropecuario no tradicional · SUNAT, anuario · SUNAT no publica qué cultivo exporta cada empresa",
                   "empresa"),
         *corte("Datos anuales hasta"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         *tarjeta("kpiLider", 300, 128, 700, "Líder del año", "Líder del año", ORO, 4, "medalla", tam="20D"),
         *tarjeta("kpiTop10", 1016, 128, 430, "Peso de las 10 mayores", "Top 10 % del agro", VERDE, 5, "objetivo"),
         *tarjeta("kpiTotal", 1462, 128, 438, "Agro no tradicional (millones US$)", "Total agro empresas millones US$",
                  VERDE_OSCURO, 6, "monedas"),
         grafico("rankingEmpresas", 20, 264, 980, 520, 7, "clusteredBarChart", "Las 10 mayores del año (millones US$)",
                 proy(col("d_empresa", "empresa"), "Empresa"), proy(med("Top 10 millones US$")),
                 orden=med("Top 10 millones US$"), desc=True, etiquetas=True, relleno=VERDE),
         grafico("concentracion", 1016, 264, 884, 520, 8, "lineChart",
                 "Peso de las 10 mayores en el agro (concentración)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Top 10 % del agro")), orden=col("d_anio", "anio")),
         visual("tablaEmpresas", 20, 800, 1300, 260, 9, {
             "visualType": "tableEx",
             "query": {"queryState": {"Values": {"projections": [
                 proy(med("Puesto")), proy(col("d_empresa", "empresa"), "Empresa"),
                 proy(med("Exportación empresa millones US$"), "Millones US$"),
                 proy(med("Participación empresa %"), "% del agro")]}},
                 "sortDefinition": {"sort": [{"field": med("Puesto"), "direction": "Ascending"}]}},
             "visualContainerObjects": contenedor("Detalle del ranking")}),
         grafico("totalAgroAnual", 1336, 800, 564, 260, 10, "clusteredColumnChart",
                 "Agro no tradicional por año (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Total agro empresas millones US$")),
                 orden=col("d_anio", "anio"), relleno=VERDE_OSCURO)]
    return "empresas", "Empresas", v, [("filtroAnio", "concentracion"), ("filtroAnio", "totalAgroAnual")]


def pagina_piura():
    v = [*cabecera("Piura · aduana de Paita",
                   "Lo que sale por Paita · ojo: por Paita también sale café de Cajamarca y Amazonas (Paita no es igual a Piura)",
                   "puerto"),
         *corte("Datos anuales hasta"),
         filtro_anio(20, 128, 260, 120, 3, ULTIMO_CERRADO),
         filtro_cultivo(20, 264, 260, 796, 4),
         *tarjeta("kpiPaita", 300, 128, 520, "Exportado por Paita (millones US$, todo)", "Paita total millones US$",
                  VERDE_OSCURO, 5, "barco"),
         *tarjeta("kpiPeso", 836, 128, 520, "Peso de Paita en el Perú", "Peso de Paita en el Perú %", "#00838F", 6, "puerto"),
         *tarjeta("kpiAgroPaita", 1372, 128, 528, "Cultivos elegidos por Paita (millones US$)",
                  "Paita agro millones US$", "#6A1B9A", 7, "uva"),
         grafico("lineaPaita", 300, 264, 1000, 520, 8, "lineChart", "Cultivos exportados por Paita (millones US$)",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Paita agro millones US$")),
                 serie=proy(col("d_cultivo", "cultivo")), orden=col("d_anio", "anio")),
         grafico("trimestresPaita", 1316, 264, 584, 520, 9, "clusteredColumnChart",
                 "Paita por trimestre del año elegido (millones US$, todo)",
                 proy(col("h_aduana", "Trimestre texto"), "Trimestre"), proy(med("Paita trimestral millones US$")),
                 orden=col("h_aduana", "Trimestre texto"), etiquetas=True, relleno="#F2A900"),
         grafico("cultivosPaita", 300, 800, 790, 260, 10, "clusteredBarChart",
                 "Cultivos por Paita en el año elegido (millones US$)",
                 proy(col("d_cultivo", "cultivo"), "Cultivo"), proy(med("Paita agro millones US$")),
                 orden=med("Paita agro millones US$"), desc=True, etiquetas=True, relleno="#6A1B9A"),
         grafico("pesoPaita", 1106, 800, 794, 260, 11, "lineChart", "Peso de Paita en las exportaciones del Perú",
                 proy(col("d_anio", "anio"), "Año"), proy(med("Peso de Paita en el Perú %")), orden=col("d_anio", "anio"))]
    return "piura", "Piura (Paita)", v, [("filtroAnio", "lineaPaita"), ("filtroAnio", "pesoPaita")]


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


def registrar_iconos() -> None:
    """Escribe los SVG usados y los registra en report.json (quita los íconos viejos que ya no se usan)."""
    for viejo in RECURSOS.glob("icono-*.svg"):
        viejo.unlink()
    for nombre, (g, tinta, fondo) in USADOS.items():
        (RECURSOS / nombre).write_text(archivo(g, tinta, fondo), encoding="utf-8")
    informe = json.loads(REPORTE.read_text(encoding="utf-8"))
    paquete = next(p for p in informe["resourcePackages"] if p["name"] == "RegisteredResources")
    paquete["items"] = ([i for i in paquete["items"] if not i["name"].startswith("icono-")]
                        + [{"name": n, "path": n, "type": "Image"} for n in sorted(USADOS)])
    REPORTE.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    orden = []
    for fn in (pagina_cultivos, pagina_mercados, pagina_empresas, pagina_piura):
        nombre, titulo, visuales, sin_filtro = fn()
        escribir(nombre, titulo, visuales, sin_filtro)
        orden.append(nombre)
        print(f"✓ {titulo}: {len(visuales)} visuales")
    registrar_iconos()
    print(f"✓ {len(USADOS)} íconos registrados")
    meta = PAGINAS / "pages.json"
    m = json.loads(meta.read_text(encoding="utf-8"))
    m["pageOrder"], m["activePageName"] = orden, orden[0]
    meta.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

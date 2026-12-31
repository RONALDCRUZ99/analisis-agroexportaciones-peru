"""Genera la tabla de medidas `_Medidas` del modelo Power BI (TMDL).

Reglas de negocio:
- El VALOR sale del cuadro SUNAT G7 (mensual): incluye el año en curso y cubre el 98 % del agro (100 % de los
  cultivos principales). El PESO y el PRECIO por kilo salen del G9 (anual): solo años cerrados.
- En el año en curso la variación compara el mismo periodo (p. ej. ene–set 2026 vs ene–set 2025).
- Empresas, destinos y aduanas vienen del anuario SUNAT (anual, hasta el último año cerrado).

Cerrar Power BI Desktop antes de correrlo. Uso: python powerbi/generar_medidas.py
"""
from __future__ import annotations

import uuid
from pathlib import Path

from fichas import FICHAS, descripcion
from iconos import DE_CULTIVO, glifo

DESTINO = Path(__file__).parent / "AGRO.SemanticModel" / "definition" / "tables" / "_Medidas.tmdl"
ICONOS = {c: glifo(n) for c, n in DE_CULTIVO.items()}  # trazos de iconos.py (estilo rcruzh.com)
COLORES = {"Uva": "#6A1B9A", "Arándano": "#283593", "Palta": "#558B2F", "Mango": "#D99A00", "Cacao": "#5D4037",
           "Café": "#6D4C41", "Banano": "#C79100"}


def _switch(variable: str, tabla: dict[str, str], defecto: str) -> str:
    pares = ", ".join(f'"{k}", "{v}"' for k, v in tabla.items())
    return f'SWITCH ( {variable}, {pares}, "{defecto}" )'


MEDIDAS: list[tuple[str, str, str | None, str, bool]] = [
    # (nombre, DAX, formato, carpeta, es_imagen)
    # --- Valor (G7 mensual, incluye el año en curso) ---
    ("Exportación US$", "SUM ( h_producto_mensual[valor_fob] )", "#,0", "1 Valor", False),
    ("Exportación millones US$", "DIVIDE ( [Exportación US$], 1e6 )", "#,0.0", "1 Valor", False),
    ("Exportación mensual millones US$", "[Exportación millones US$]", "#,0.0", "1 Valor", False),
    ("Último mes del año", """VAR anio = MAX ( d_anio[anio] )
RETURN
    CALCULATE ( MAX ( h_producto_mensual[mes] ), ALL ( h_producto_mensual ), h_producto_mensual[anio] = anio )""",
     "0", "1 Valor", False),
    ("Periodo", """VAR anio = MAX ( d_anio[anio] )
VAR mes = [Último mes del año]
RETURN
    IF ( ISBLANK ( mes ), BLANK (), IF ( mes = 12, "Año " & anio, "Ene–" & FORMAT ( DATE ( anio, mes, 1 ), "mmm" ) & " " & anio ) )""",
     None, "1 Valor", False),
    ("Exportación año anterior", """VAR anio = MAX ( d_anio[anio] )
VAR mes = [Último mes del año]
RETURN
    CALCULATE ( [Exportación US$], FILTER ( ALL ( d_anio ), d_anio[anio] = anio - 1 ), FILTER ( ALL ( d_mes ), d_mes[mes] <= mes ) )""",
     "#,0", "1 Valor", False),
    ("Variación %", "DIVIDE ( [Exportación US$] - [Exportación año anterior], [Exportación año anterior] )", "0.0%", "1 Valor", False),
    ("Participación %", "DIVIDE ( [Exportación US$], CALCULATE ( [Exportación US$], ALL ( d_cultivo ), ALL ( d_producto ) ) )",
     "0.0%", "1 Valor", False),
    ("Agro total BCRP millones US$", "SUM ( h_agro_mensual[valor_musd] )", "#,0.0", "1 Valor", False),
    ("Último mes SUNAT", """VAR anio = CALCULATE ( MAX ( h_producto_mensual[anio] ), ALL ( h_producto_mensual ) )
VAR mes = CALCULATE ( MAX ( h_producto_mensual[mes] ), ALL ( h_producto_mensual ), h_producto_mensual[anio] = anio )
RETURN
    FORMAT ( DATE ( anio, mes, 1 ), "mmmm yyyy" )""", None, "1 Valor", False),
    # --- Peso y precio (G9 anual: solo años cerrados) ---
    ("Peso toneladas", "DIVIDE ( SUM ( h_producto_peso[peso_kg] ), 1000 )", "#,0", "2 Peso y precio", False),
    ("Precio US$/kg", "DIVIDE ( SUM ( h_producto_peso[valor_fob] ), SUM ( h_producto_peso[peso_kg] ) )", "0.00", "2 Peso y precio", False),
    ("Volumen texto", """VAR t = [Peso toneladas]
RETURN
    IF ( ISBLANK ( t ), "al cierre del año", FORMAT ( t / 1000, "#,0" ) & " mil t" )""", None, "2 Peso y precio", False),
    ("Precio texto", """VAR p = [Precio US$/kg]
RETURN
    IF ( ISBLANK ( p ), "al cierre del año", FORMAT ( p, "0.00" ) & " US$/kg" )""", None, "2 Peso y precio", False),
    # --- Formato ---
    ("Color variación", 'IF ( [Variación %] >= 0, "#2E7D32", "#C62828" )', None, "3 Formato", False),
    ("Variación texto", """VAR v = [Variación %]
RETURN
    IF ( ISBLANK ( v ), BLANK (), IF ( v >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( v ), "0.0%" ) )""", None, "3 Formato", False),
    ("SVG Cultivo", f"""VAR cultivo = SELECTEDVALUE ( d_cultivo[cultivo] )
VAR icono = {_switch("cultivo", ICONOS, glifo("hoja"))}
VAR color = {_switch("cultivo", COLORES, "#2E7D32")}
VAR fob = [Exportación millones US$]
VAR variacion = [Variación %]
VAR color_var = IF ( variacion >= 0, "#2E7D32", "#C62828" )
VAR precio = IF ( ISBLANK ( [Precio US$/kg] ), "precio al cierre del año", FORMAT ( [Precio US$/kg], "0.00" ) & " US$/kg" )
VAR svg =
    "<svg xmlns='http://www.w3.org/2000/svg' width='440' height='84' viewBox='0 0 440 84'>"
        & "<rect x='1' y='1' width='438' height='82' rx='12' fill='#FFFFFF' stroke='#E8E4D8'/>"
        & "<rect x='1' y='1' width='9' height='82' rx='4' fill='" & color & "'/>"
        & "<rect x='16' y='18' width='48' height='48' rx='12' fill='" & color & "' fill-opacity='0.12'/>"
        & "<g transform='translate(22 24) scale(1.5)' fill='none' stroke='" & color & "' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>" & icono & "</g>"
        & "<text x='80' y='36' font-family='Segoe UI' font-size='18' font-weight='700' fill='#1B3A1B'>" & cultivo & "</text>"
        & "<text x='80' y='62' font-family='Segoe UI' font-size='13' fill='#5D6B4E'>" & precio & " · " & FORMAT ( [Participación %], "0.0%" ) & " del agro</text>"
        & "<text x='424' y='38' text-anchor='end' font-family='Segoe UI' font-size='22' font-weight='700' fill='" & color & "'>" & FORMAT ( fob, "#,0.0" ) & " M</text>"
        & "<text x='424' y='62' text-anchor='end' font-family='Segoe UI' font-size='13' font-weight='600' fill='" & color_var & "'>" & IF ( ISBLANK ( variacion ), "", IF ( variacion >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( variacion ), "0.0%" ) ) & "</text>"
        & "</svg>"
RETURN
    IF ( ISBLANK ( fob ), BLANK (), "data:image/svg+xml;utf8," & SUBSTITUTE ( SUBSTITUTE ( svg, "%", "%25" ), "#", "%23" ) )""",
     None, "3 Formato", True),
    # --- Empresas (anuario SUNAT, ranking agropecuario: top 10 + RESTO) ---
    ("Exportación empresa US$", "SUM ( h_empresa_agro[valor_fob] )", "#,0", "4 Empresas", False),
    ("Exportación empresa millones US$", "DIVIDE ( [Exportación empresa US$], 1e6 )", "#,0.0", "4 Empresas", False),
    ("Top 10 millones US$", """IF ( SELECTEDVALUE ( d_empresa[id_empresa] ) = "RESTO", BLANK (), [Exportación empresa millones US$] )""",
     "#,0.0", "4 Empresas", False),
    ("Puesto", "MIN ( h_empresa_agro[rango] )", "0", "4 Empresas", False),
    ("Participación empresa %", "DIVIDE ( [Exportación empresa US$], CALCULATE ( [Exportación empresa US$], ALL ( d_empresa ) ) )",
     "0.0%", "4 Empresas", False),
    ("Top 10 % del agro", """DIVIDE (
    CALCULATE ( [Exportación empresa US$], d_empresa[id_empresa] <> "RESTO" ),
    CALCULATE ( [Exportación empresa US$], ALL ( d_empresa ) )
)""", "0.0%", "4 Empresas", False),
    ("Líder del año", """VAR lider = FILTER ( ALL ( d_empresa ), CALCULATE ( MIN ( h_empresa_agro[rango] ) ) = 1 )
RETURN
    MAXX ( lider, d_empresa[empresa] )""", None, "4 Empresas", False),
    ("Total agro empresas millones US$", "CALCULATE ( [Exportación empresa millones US$], ALL ( d_empresa ) )", "#,0.0", "4 Empresas", False),
    ("Exportación empresa a destino millones US$", "DIVIDE ( SUM ( h_empresa_pais[valor_fob] ), 1e6 )", "#,0.0", "4 Empresas", False),
    # --- Mercados (anuario SUNAT, principales subpartidas por país) ---
    ("Exportación a destino millones US$", "DIVIDE ( SUM ( h_producto_pais[valor_fob] ), 1e6 )", "#,0.0", "5 Mercados", False),
    ("Participación destino %", """DIVIDE ( SUM ( h_producto_pais[valor_fob] ), CALCULATE ( SUM ( h_producto_pais[valor_fob] ), ALL ( d_pais ) ) )""",
     "0.0%", "5 Mercados", False),
    ("Países de destino", "CALCULATE ( DISTINCTCOUNT ( h_producto_pais[pais] ), h_producto_pais[valor_fob] > 0 )", "0", "5 Mercados", False),
    ("Principal destino", """VAR top = TOPN ( 1, FILTER ( ALL ( d_pais ), [Exportación a destino millones US$] > 0 ), [Exportación a destino millones US$], DESC )
RETURN
    MAXX ( top, d_pais[pais] ) & " · " & FORMAT ( MAXX ( top, [Participación destino %] ), "0%" )""", None, "5 Mercados", False),
    # --- Piura / aduana de Paita ---
    ("Paita total millones US$", """DIVIDE ( CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] = 0 ), 1e6 )""",
     "#,0.0", "6 Piura (Paita)", False),
    ("Paita trimestral millones US$", """DIVIDE ( CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] > 0 ), 1e6 )""",
     "#,0.0", "6 Piura (Paita)", False),
    ("Peso de Paita en el Perú %", """DIVIDE (
    CALCULATE ( SUM ( h_aduana[valor_fob] ), d_aduana[aduana] = "PAITA", h_aduana[trimestre] = 0 ),
    CALCULATE ( SUM ( h_aduana[valor_fob] ), ALL ( d_aduana ), h_aduana[trimestre] = 0 )
)""", "0.0%", "6 Piura (Paita)", False),
    ("Paita agro millones US$", """DIVIDE ( CALCULATE ( SUM ( h_producto_aduana[valor_fob] ), d_aduana[aduana] = "PAITA" ), 1e6 )""",
     "#,0.0", "6 Piura (Paita)", False),
    # --- Ranking por cultivo (fuente secundaria, D-010: Redagrícola / CIEN-ADEX) ---
    ("Ranking millones US$", "DIVIDE ( SUM ( h_ranking_cultivo[valor_fob] ), 1e6 )", "#,0.0", "7 Ranking por cultivo", False),
    ("Ranking año anterior millones US$", "DIVIDE ( SUM ( h_ranking_cultivo[valor_fob_anterior] ), 1e6 )", "#,0.0",
     "7 Ranking por cultivo", False),
    ("Ranking variación %", """DIVIDE (
    SUM ( h_ranking_cultivo[valor_fob] ) - SUM ( h_ranking_cultivo[valor_fob_anterior] ),
    SUM ( h_ranking_cultivo[valor_fob_anterior] )
)""", "0.0%", "7 Ranking por cultivo", False),
    ("Ranking toneladas", "DIVIDE ( SUM ( h_ranking_cultivo[volumen_kg] ), 1000 )", "#,0", "7 Ranking por cultivo", False),
    ("Ranking precio US$/kg", "DIVIDE ( SUM ( h_ranking_cultivo[valor_fob] ), SUM ( h_ranking_cultivo[volumen_kg] ) )",
     "0.00", "7 Ranking por cultivo", False),
    ("Ranking % del cultivo", "SUM ( h_ranking_cultivo[part_cultivo] )", "0.0%", "7 Ranking por cultivo", False),
    ("Total del cultivo millones US$", "DIVIDE ( MAX ( h_ranking_cultivo[total_cultivo_fob] ), 1e6 )", "#,0.0",
     "7 Ranking por cultivo", False),
    ("Líder del cultivo", """VAR lider = CALCULATE ( MAX ( h_ranking_cultivo[empresa] ), h_ranking_cultivo[puesto] = 1 )
VAR parte = CALCULATE ( SUM ( h_ranking_cultivo[part_cultivo] ), h_ranking_cultivo[puesto] = 1 )
RETURN
    IF ( HASONEVALUE ( h_ranking_cultivo[cultivo] ), lider & " · " & FORMAT ( parte, "0%" ), "elige un cultivo" )""",
     None, "7 Ranking por cultivo", False),
    ("Cambio de puesto", """VAR ahora = MIN ( h_ranking_cultivo[puesto] )
VAR antes = MIN ( h_ranking_cultivo[puesto_anterior] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( antes ), "nuevo",
        antes > ahora, "▲ " & ( antes - ahora ),
        antes < ahora, "▼ " & ( ahora - antes ),
        "="
    )""", None, "7 Ranking por cultivo", False),
    ("Año del ranking", """VAR a = MAX ( h_ranking_cultivo[anio] )
RETURN
    a & " vs " & ( a - 1 )""", None, "7 Ranking por cultivo", False),
    ("Top fruta fresca millones US$", "SUM ( h_top_fruta_fresca[valor_musd] )", "#,0.0", "7 Ranking por cultivo", False),
    ("Producto principal", """VAR p = MAX ( h_top_fruta_fresca[producto_principal] )
VAR s = MAX ( h_top_fruta_fresca[part_producto_principal] )
RETURN
    IF ( ISBLANK ( p ), "sin detalle en la fuente", p & " · " & FORMAT ( s, "0%" ) & " de sus ventas" )""",
     None, "7 Ranking por cultivo", False),
    ("Piura región fruta fresca", """VAR v = CALCULATE ( SUM ( h_region_fruta[valor_musd] ), h_region_fruta[region] = "Piura" )
VAR p = CALCULATE ( MIN ( h_region_fruta[puesto] ), h_region_fruta[region] = "Piura" )
RETURN
    IF ( ISBLANK ( v ), "sin dato público ese año", FORMAT ( v, "#,0" ) & " M US$ · " & p & ".ª región" )""",
     None, "6 Piura (Paita)", False),
]


def tmdl() -> str:
    g = lambda: str(uuid.uuid4())  # noqa: E731
    s = f"table _Medidas\n\tlineageTag: {g()}\n\n"
    faltan = [m[0] for m in MEDIDAS if m[0] not in FICHAS]
    if faltan:
        raise SystemExit(f"Medidas sin ficha en fichas.py: {faltan}")
    for nombre, dax, formato, carpeta, imagen in MEDIDAS:
        lineas = dax.strip("\n").split("\n")
        s += f"\t/// {descripcion(nombre)}\n"  # descripción que Power BI muestra al pasar el mouse
        s += (f"\tmeasure '{nombre}' = {lineas[0]}\n" if len(lineas) == 1
              else f"\tmeasure '{nombre}' =\n" + "".join(f"\t\t\t{x}\n" for x in lineas))
        if formato:
            s += f"\t\tformatString: {formato}\n"
        s += f"\t\tdisplayFolder: {carpeta}\n\t\tlineageTag: {g()}\n"
        if imagen:
            s += "\t\tdataCategory: ImageUrl\n"
        s += "\n"
    s += f"""	column Medidas
		dataType: string
		isHidden
		lineageTag: {g()}
		summarizeBy: none
		isNameInferred
		sourceColumn: [Medidas]

		annotation SummarizationSetBy = User

	partition _Medidas = calculated
		mode: import
		source = ROW ( "Medidas", BLANK () )

"""
    return s


if __name__ == "__main__":
    DESTINO.write_text(tmdl(), encoding="utf-8")
    print(f"✓ {len(MEDIDAS)} medidas en {DESTINO.name}")

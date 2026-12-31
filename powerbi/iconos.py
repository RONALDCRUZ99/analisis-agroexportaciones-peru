"""Íconos del tablero, en el estilo de los artículos agro de rcruzh.com.

Regla de dibujo (la misma del sitio): retícula de 24, línea de 1,5, un solo color, puntas y uniones redondeadas,
trazos hechos a mano. Los glifos usan comillas simples para poder ir dentro de una cadena DAX.

- `archivo(nombre, color)` → SVG de 40×40 con fondo suave del color (tarjetas) o sin fondo (cabecera, en blanco).
- `glifo(nombre)` → solo los trazos, para incrustarlos en el SVG de las fichas de cultivo (medida DAX).
"""
from __future__ import annotations

GLIFOS: dict[str, str] = {
    # --- Cultivos ---
    "uva": ("<path d='M12 6.8V3M12 4.5c1.4-1.3 3.4-1.4 5-.3'/><circle cx='8' cy='9' r='1.9'/><circle cx='12' cy='9' r='1.9'/>"
            "<circle cx='16' cy='9' r='1.9'/><circle cx='10' cy='12.8' r='1.9'/><circle cx='14' cy='12.8' r='1.9'/>"
            "<circle cx='12' cy='16.6' r='1.9'/>"),
    "arandano": ("<circle cx='12' cy='13.5' r='7'/><path d='M9 8.2 10 5.6l2 1.6 2-1.6 1 2.6'/>"
                 "<path d='M8.6 15.2a3.6 3.6 0 0 0 2.2 1.9'/>"),
    "palta": ("<path d='M12 3c-2.6 0-4.1 3-5 6.5C6 13.3 5 14.8 5 16.6a7 7 0 0 0 14 0c0-1.8-1-3.3-2-7.1C16.1 6 14.6 3 12 3z'/>"
              "<circle cx='12' cy='15.8' r='2.8'/>"),
    "mango": ("<path d='M5.2 17.8C3.4 13.6 5.6 7.6 10.6 5.6c4.4-1.8 8.6.4 8.9 4.6.4 5.4-4.6 10.4-9.8 10.8-2.2.2-3.7-.9-4.5-3.2z'/>"
              "<path d='M16.4 6.4c.2-1.6 1.4-2.8 3.2-3 .1 1.6-1.1 2.8-3.2 3'/>"),
    "cacao": ("<path d='M12 2.5c3.4 2.5 5 6 5 9.5s-1.6 7-5 9.5c-3.4-2.5-5-6-5-9.5s1.6-7 5-9.5z'/>"
              "<path d='M12 3v18M9.6 5.6c-.9 4-.9 8.8 0 12.8M14.4 5.6c.9 4 .9 8.8 0 12.8'/>"),
    "cafe": ("<path d='M7.4 4.6c4-2.6 10 .4 11.6 5.4s-1 9.6-5 10.1S4.4 18 3.5 13.5 4.4 6.5 7.4 4.6z'/>"
             "<path d='M7.6 5.2c2.6 3.4 1.6 6 4.1 8.6s5.1 3 5.6 6'/>"),
    "banano": ("<path d='M4.5 6.5c.8 7.2 6.2 11.8 13.6 10.8 1.4-.2 2.4-.9 2.9-1.9-6 .4-11-3.1-13.6-9.4z'/>"
               "<path d='M4.5 6.5 4 4.5M7.4 6c1.6 4.8 5.2 8 10.3 9'/>"),
    "citrico": ("<circle cx='12' cy='12' r='8.5'/><circle cx='12' cy='12' r='5.5'/>"
                "<path d='M12 6.5v11M6.5 12h11M8.1 8.1l7.8 7.8M15.9 8.1l-7.8 7.8'/>"),
    "esparrago": ("<path d='M12 21V9M12 9c-1.6-1.4-1.6-4.6 0-6 1.6 1.4 1.6 4.6 0 6M9.6 12.5 12 14l2.4-1.5M9.8 16.5 12 18l2.2-1.5'/>"
                  "<path d='M7 21h10'/>"),
    "hoja": ("<path d='M12 20v-8M12 12C12 8.5 9.5 6 5.5 6c0 3.5 2.5 6 6.5 6M12 10.5c0-3 2-5.5 6-5.5 0 3-2 5.5-6 5.5'/>"
             "<path d='M5 20.5h14'/>"),
    # --- Tablero ---
    "campana": "<rect x='3.5' y='5' width='17' height='15.5' rx='2'/><path d='M3.5 10h17M8 3v4M16 3v4M8 14h2M14 14h2M8 17h2'/>",
    "barco": "<path d='M2.5 15h19l-2.6 4.5H5.1z'/><path d='M5.5 15v-3.5h5V15M10.5 15V8.5h5V15M15.5 15v-2.5h3V15'/>",
    "tendencia": "<path d='M3.5 17.5 9 12l4 4 7.5-8'/><path d='M15 8h5.5v5.5'/><path d='M3.5 21h17'/>",
    "balanza": ("<path d='M12 5.4V20.5M8 20.5h8M4.5 7h15'/><circle cx='12' cy='4.2' r='1.2'/>"
                "<path d='M4.5 7 2 13a2.6 2.6 0 0 0 5 0zM19.5 7 17 13a2.6 2.6 0 0 0 5 0z'/>"),
    "etiqueta": ("<path d='M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.3 8.3a1.4 1.4 0 0 1 0 2l-6.7 6.7a1.4 1.4 0 0 1-2 0z'/>"
                 "<circle cx='8' cy='8' r='1.5'/>"),
    "globo": ("<circle cx='12' cy='12' r='9'/>"
              "<path d='M3 12h18M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9c-2.5-2.5-3.8-5.5-3.8-9S9.5 5.5 12 3z'/>"),
    "destino": "<path d='M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z'/><circle cx='12' cy='10' r='2.4'/>",
    "empresa": ("<path d='M4 20.5V5.5a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1v15M14 9.5h5a1 1 0 0 1 1 1v10M2.5 20.5h19'/>"
                "<path d='M7.5 8h3M7.5 11.5h3M7.5 15h3M16.5 13h1M16.5 16.5h1'/>"),
    "medalla": "<circle cx='12' cy='15' r='5.5'/><path d='M8.5 3.5 10.6 9.7M15.5 3.5l-2.1 6.2M8.5 3.5h7M12 12.8v4.4'/>",
    "objetivo": "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='5'/><circle cx='12' cy='12' r='1.2'/>",
    "monedas": ("<ellipse cx='9' cy='6' rx='5.5' ry='2.2'/>"
                "<path d='M3.5 6v8c0 1.2 2.5 2.2 5.5 2.2M14.5 6v3M3.5 10c0 1.2 2.5 2.2 5.5 2.2'/>"
                "<circle cx='16' cy='15.5' r='4.8'/><path d='M16 13.3v4.4'/>"),
    "puerto": ("<path d='M12 3v13M8.5 6.5h7M5 12.5a7 7 0 0 0 14 0'/><path d='M3.5 12.5h3M17.5 12.5h3'/>"
               "<path d='M2.5 20.5c1.5 0 1.5-1 3-1s1.5 1 3 1 1.5-1 3-1 1.5 1 3 1 1.5-1 3-1 1.5 1 3 1'/>"),
    "registro": "<rect x='5' y='4' width='14' height='17' rx='2'/><path d='M9 4V2.8h6V4M8.5 9.5h7M8.5 13h7M8.5 16.5h4'/>",
}

# Ícono de cada cultivo (los que no estén usan la hoja genérica)
DE_CULTIVO = {"Uva": "uva", "Arándano": "arandano", "Palta": "palta", "Mango": "mango", "Cacao": "cacao", "Café": "cafe",
              "Banano": "banano", "Limón": "citrico", "Mandarina": "citrico", "Naranja": "citrico", "Espárrago": "esparrago"}

TRAZO = "fill='none' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'"


def glifo(nombre: str) -> str:
    return GLIFOS[nombre]


def archivo(nombre: str, color: str, fondo: bool = True) -> str:
    """SVG de 40×40: glifo de 24 centrado; con fondo = cuadro redondeado del mismo color al 12 %."""
    base = f"<rect width='40' height='40' rx='10' fill='{color}' fill-opacity='0.12'/>" if fondo else ""
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40' viewBox='0 0 40 40'>{base}"
            f"<g transform='translate(8 8)' stroke='{color}' {TRAZO}>{GLIFOS[nombre]}</g></svg>\n")

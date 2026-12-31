"""Rutas y fuentes en un solo lugar: si una URL cambia, se corrige aquí."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"          # bronce: tal cual llega (fuera de git)
INTERIM = RAIZ / "data" / "interim"  # plata: limpio (fuera de git)
PUBLIC = RAIZ / "data" / "public"    # oro: tablas para Power BI (en git)

# Identifica al proyecto ante los servidores públicos (nunca se suplanta un navegador, D-004).
USER_AGENT = "analisis-agroexportaciones-peru/0.1 (+https://github.com/RONALDCRUZ99/analisis-agroexportaciones-peru)"
PAUSA_S = 1.0  # pausa cortés entre descargas

SUNAT_ANUARIO = "https://www.sunat.gob.pe/estad-comExt/modelo_web/anuario{aa:02d}.html"
SUNAT_ANIOS = range(2010, 2026)  # ediciones publicadas; cada una trae el año y el anterior
BCRP_API = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{serie}/json/{desde}/{hasta}"

# Cuadros del anuario que usa el proyecto. Se reconocen por el título del enlace (la numeración puede cambiar).
# «ultimo»: el título se repite en importaciones y exportaciones; las de exportación van después.
CUADROS = {
    "sectores": {"titulo": r"exportaci[oó]n por sectores", "pregunta": "P1"},
    "empresas_sector": {"titulo": r"principales empresas por sectores", "pregunta": "P3"},
    "productos_sector": {"titulo": r"principales productos por sectores", "pregunta": "P1"},
    "productos_nt": {"titulo": r"principales 500 productos no tradicionales", "pregunta": "P1"},
    "subpartidas_nt_pais": {"titulo": r"subpartidas no tradicionales por pa", "pregunta": "P2"},
    "exportadores_nt_pais": {"titulo": r"exportadores no tradicionales por pa", "pregunta": "P3"},
    "paises": {"titulo": r"ranking principales pa[ií]ses destino", "pregunta": "P2"},
    "empresas_500": {"titulo": r"principales 500 empresas exportadoras", "pregunta": "P3"},
    # Foco Piura (plan 2): el anuario no trae regiones, pero sí aduanas; Paita es la salida de la fruta de Piura.
    "aduanas": {"titulo": r"exportaciones fob por aduanas", "pregunta": "Piura"},
    "productos_aduana": {"titulo": r"principales productos exportados por aduanas", "pregunta": "Piura"},
}

"""Pruebas del ETL: cada forma rara de los cuadros de SUNAT queda como prueba."""
import openpyxl
import pytest

from etl.extraer import elegir
from etl.leer import cabecera, leer_cuadro


def _xlsx(ruta, filas):
    libro = openpyxl.Workbook()
    for f in filas:
        libro.active.append(f)
    libro.save(ruta)
    return ruta


def test_cabecera_encuentra_los_dos_anios():
    filas = [(None, "Sector/Empresa", None, "Valor FOB"), (None, None, None, 2024, 2025), (None, "TOTAL", None, 1, 2)]
    assert cabecera(filas) == (1, 3, 2024, 2025)


def test_cabecera_sin_anios_falla():
    with pytest.raises(ValueError):
        cabecera([("a", "b"), (1, 3)])


def test_cuadro_con_grupo_resto_y_totales(tmp_path):
    # forma real del cuadro «Principales empresas por sectores» (2025)
    ruta = _xlsx(tmp_path / "c.xlsx", [
        (None, "Sector/Empresa", None, None, None, "Valor FOB"),
        (None, None, None, None, None, 2024, 2025),
        (None, "TOTAL", None, None, None, 100.0, 200.0),
        (None, "PRODUCTOS NO TRADICIONALES"),
        (None, None, "AGROPECUARIO", 1, "MACHU PICCHU FOODS S.A.C.", 30.0, 50.0),
        (None, None, None, 2, "CAMPOSOL S.A.", 40.0, 45.0),
        (None, None, None, None, "RESTO", 30.0, 105.0),
        (None, None, "Total AGROPECUARIO", None, None, 100.0, 200.0),
        (None, "Fuente: Declaraciones Aduaneras"),
    ])
    datos, totales = leer_cuadro(ruta, 2025, "empresas_sector")
    assert len(datos) == 6  # 3 filas × 2 años
    primera = datos[0]
    assert primera[2:8] == ("PRODUCTOS NO TRADICIONALES", "AGROPECUARIO", 1, None, "MACHU PICCHU FOODS S.A.C.", False)
    assert datos[1][8:] == (2025, 50.0)
    assert datos[2][3] == "AGROPECUARIO"  # el grupo se arrastra a las filas siguientes
    assert datos[4][7] is True  # RESTO
    assert {(t[3], t[4], t[5]) for t in totales} >= {("TOTAL", 2025, 200.0), ("AGROPECUARIO", 2024, 100.0)}


def test_subpartida_se_separa_de_la_descripcion(tmp_path):
    ruta = _xlsx(tmp_path / "p.xlsx", [
        (None, "Subpartidas", None, None, "Valor FOB"),
        (None, None, None, None, 2024, 2025),
        (None, 1, "0806100000", "UVAS  FRESCAS", 1.5, 2.5),
    ])
    datos, _ = leer_cuadro(ruta, 2025, "productos_nt")
    assert datos[0][5:7] == ("0806100000", "UVAS FRESCAS")  # código aparte y espacios compactados


def test_elegir_toma_la_seccion_de_exportacion():
    enlaces = [("imp.xlsx", "Cuadro N°7: Principales 500 empresas exportadoras"),  # título repetido (caso hipotético)
               ("exp.xlsx", "Cuadro N°30: Principales 500 empresas exportadoras")]
    assert elegir(enlaces)["empresas_500"][0] == "exp.xlsx"


# --- Resolución de empresas (D-006) ---------------------------------------------------------------------
@pytest.mark.parametrize("a, b", [
    ("CAMPOSOL S.A.", "CAMPOSOL S A"),
    ("OLAM AGRO PER┌ S.A.C.", "OLAM AGRO PERÚ S.A.C."),                     # tilde mal codificada
    ("CIA.INTERNACIONAL DEL CAFE S.A.C.", "COMPAÑIA INTERNACIONAL DEL CAFE SOCIEDAD ANONIMA CERRADA"),
    ("DOE RUN PERU S.R.L.", "DOE RUN PERU S.R.L. EN LIQUIDACION EN MARCHA"),
])
def test_normalizar_une_variantes(a, b):
    from etl.empresas import normalizar
    assert normalizar(a) == normalizar(b)


def test_normalizar_no_une_empresas_distintas():
    from etl.empresas import normalizar
    assert normalizar("CARTAVIO SOCIEDAD ANONIMA ABIERTA") != normalizar("CARTAVIO RUM COMPANY S.A.C.")


def test_grupos_encadena_equivalencias():
    from etl.empresas import Grupos
    g = Grupos()
    g.unir("SOCIEDAD AGRICOLA VIRU", "VIRU")
    g.unir("VIRU", "VIRU GROUP PERU")
    assert g.raiz("SOCIEDAD AGRICOLA VIRU") == g.raiz("VIRU GROUP PERU")
    assert g.raiz("CAMPOSOL") != g.raiz("VIRU")


# --- Productos (D-007) ----------------------------------------------------------------------------------
@pytest.mark.parametrize("codigo, cultivo, presentacion", [
    ("0804502000", "Mango", "Fresco"),
    ("0811909100", "Mango", "Congelado"),             # el prefijo más largo gana sobre «0811»
    ("2008993000", "Mango", "Conserva y preparado"),
    ("0806200000", "Uva", "Seco"),                    # pasas
    ("2009892000", "Maracuyá", "Jugo"),
])
def test_clasificar_por_cultivo_y_presentacion(codigo, cultivo, presentacion):
    from etl.productos import clasificar
    assert clasificar(codigo) == (cultivo, presentacion)


def test_alcance_agro_excluye_pesca():
    from etl.productos import es_agro
    assert es_agro("0806100000") and not es_agro("0307430000") and not es_agro("2301201100")

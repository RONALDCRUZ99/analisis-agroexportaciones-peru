"""La transcripción de fuentes secundarias (D-010) debe cuadrar con las sumas que publica la propia fuente."""
import copy

from etl.secundarias import _leer, validar


def test_transcripcion_cuadra_con_la_fuente():
    assert validar(_leer("ranking_cultivo.csv"), _leer("totales_cultivo.csv")) == []


def test_detecta_un_digito_mal_copiado():
    ranking = copy.deepcopy(_leer("ranking_cultivo.csv"))
    ranking[0]["valor_fob"] = str(int(ranking[0]["valor_fob"]) + 1000)  # un dígito cambiado
    assert any("top10_valor_fob" in e for e in validar(ranking, _leer("totales_cultivo.csv")))


def test_detecta_puestos_desordenados():
    ranking = copy.deepcopy(_leer("ranking_cultivo.csv"))
    ranking[0]["puesto"], ranking[1]["puesto"] = ranking[1]["puesto"], ranking[0]["puesto"]
    assert any("orden" in e for e in validar(ranking, _leer("totales_cultivo.csv")))

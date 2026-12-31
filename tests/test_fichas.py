"""Las fichas de indicadores (powerbi/fichas.py) cubren todas las medidas y la documentación está al día."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "powerbi"))

from fichas import FICHAS, TIPOS  # noqa: E402
from generar_docs import MD, markdown, registros  # noqa: E402
from generar_medidas import MEDIDAS  # noqa: E402

OBLIGATORIAS = ("tipo", "forma", "pregunta", "como", "porque")


def test_cada_medida_tiene_ficha_completa():
    nombres = {m[0] for m in MEDIDAS}
    assert nombres == set(FICHAS), f"sobran o faltan fichas: {nombres ^ set(FICHAS)}"
    for nombre, f in FICHAS.items():
        assert all(f.get(k) for k in OBLIGATORIAS), nombre
        assert f["tipo"] in TIPOS, nombre


def test_indicadores_md_al_dia():
    assert MD.read_text(encoding="utf-8") == markdown(registros()), "corre: python powerbi/generar_docs.py"

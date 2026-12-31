"""Plan 1 · Extracción: anuarios de comercio exterior de SUNAT (2010–2025).

Para cada edición lee la página índice del anuario, encuentra los cuadros del proyecto por su TÍTULO (la
numeración puede cambiar entre años) y los descarga a `data/raw/sunat_anuario/<año>/<clave>.<ext>`.
Cada archivo queda en el manifiesto `data/public/fuentes.json` con URL, tamaño, SHA-256 y fecha de descarga,
para poder comprobar que el análisis se hizo sobre los mismos archivos (linaje).

- Cliente identificado con el User-Agent del proyecto y pausa entre descargas (D-004).
- Si un archivo ya está y tiene la misma huella registrada, no se vuelve a bajar (ediciones cerradas).

Uso:
  python -m etl.extraer               # todas las ediciones
  python -m etl.extraer 2024 2025     # solo esas ediciones
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import time
from datetime import UTC, datetime
from urllib.parse import urljoin

import requests

from etl.config import CUADROS, PAUSA_S, PUBLIC, RAW, SUNAT_ANIOS, SUNAT_ANUARIO, USER_AGENT

MANIFIESTO = PUBLIC / "fuentes.json"
SESION = requests.Session()
SESION.headers["User-Agent"] = USER_AGENT
ENLACE = re.compile(r'<a[^>]+href="([^"]+\.xlsx?)"[^>]*>(.*?)</a>', re.S | re.I)


def _sha(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _texto(fragmento: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(fragmento))).strip()


def enlaces(anio: int) -> list[tuple[str, str]]:
    """[(url absoluta, título)] de los cuadros de una edición, en el orden de la página."""
    url = SUNAT_ANUARIO.format(aa=anio % 100)
    r = SESION.get(url, timeout=60)
    r.raise_for_status()
    pagina = r.content.decode(r.encoding or "latin-1", errors="replace")
    return [(urljoin(url, m.group(1)), _texto(m.group(2))) for m in ENLACE.finditer(pagina)]


def elegir(lista: list[tuple[str, str]]) -> dict[str, tuple[str, str]]:
    """Clave del proyecto → (url, título). Si un título se repite, se toma el último (sección de exportación)."""
    elegidos = {}
    for clave, c in CUADROS.items():
        coincidencias = [(u, t) for u, t in lista if re.search(c["titulo"], t, re.I)]
        if coincidencias:
            elegidos[clave] = coincidencias[-1]
    return elegidos


def extraer(anios: list[int]) -> dict:
    manifiesto = json.loads(MANIFIESTO.read_text(encoding="utf-8")) if MANIFIESTO.exists() else {"archivos": {}}
    faltan, cambios = [], 0
    for anio in anios:
        elegidos = elegir(enlaces(anio))
        faltan += [f"{anio}:{k}" for k in CUADROS if k not in elegidos]
        carpeta = RAW / "sunat_anuario" / str(anio)
        carpeta.mkdir(parents=True, exist_ok=True)
        for clave, (url, titulo) in elegidos.items():
            ext = url.rsplit(".", 1)[-1].lower()
            destino = carpeta / f"{clave}.{ext}"
            rel = destino.relative_to(RAW).as_posix()
            previo = manifiesto["archivos"].get(rel)
            if destino.exists() and previo and _sha(destino.read_bytes()) == previo["sha256"]:
                continue
            r = SESION.get(url, timeout=120)
            r.raise_for_status()
            destino.write_bytes(r.content)
            if previo and previo["sha256"] == _sha(r.content):
                continue  # mismo archivo que el registrado (p. ej. descarga desde cero en GitHub Actions)
            cambios += 1
            manifiesto["archivos"][rel] = {
                "fuente": "SUNAT, Anuario Estadístico de Comercio Exterior",
                "edicion": anio, "clave": clave, "titulo": titulo, "url": url,
                "bytes": len(r.content), "sha256": _sha(r.content),
                "descargado": datetime.now(UTC).isoformat(timespec="seconds"),
            }
            print(f"  {rel}  ({len(r.content) // 1024} KB) · {titulo}")
            time.sleep(PAUSA_S)
        print(f"✓ Edición {anio}: {len(elegidos)} de {len(CUADROS)} cuadros")
    if cambios or "actualizado" not in manifiesto:
        manifiesto["actualizado"] = datetime.now(UTC).isoformat(timespec="seconds")
    MANIFIESTO.parent.mkdir(parents=True, exist_ok=True)
    MANIFIESTO.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if faltan:
        print(f"⚠ Cuadros no encontrados: {', '.join(faltan)}")
    return manifiesto


if __name__ == "__main__":
    pedidos = [int(a) for a in sys.argv[1:]] or list(SUNAT_ANIOS)
    extraer(pedidos)

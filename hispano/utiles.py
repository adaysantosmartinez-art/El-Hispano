# -*- coding: utf-8 -*-
"""Utilidades de texto, fechas (hora de Madrid) y red."""

import html
import json
import re
import unicodedata
import urllib.request
from datetime import datetime, timedelta, timezone

from . import config

# ----------------------------------------------------------------------
#  Texto
# ----------------------------------------------------------------------


def normalizar(texto):
    """Minúsculas y sin acentos, para comparar."""
    texto = unicodedata.normalize("NFD", (texto or "").lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def limpiar_html(texto):
    """Quita etiquetas HTML y entidades; deja texto plano."""
    texto = re.sub(r"<[^>]+>", " ", texto or "")
    texto = html.unescape(texto)
    return re.sub(r"\s+", " ", texto).strip()


def recortar(texto, limite=210):
    if len(texto) <= limite:
        return texto
    corte = texto[:limite].rsplit(" ", 1)[0].rstrip(",;:.-")
    return corte + "…"


def esc(texto):
    return html.escape(texto or "", quote=True)


PALABRAS_VACIAS = set("""
para como pero esta este estos estas esto sobre entre desde hasta cuando donde
tras ante bajo segun sido tiene tienen hace hacen puede pueden sera seran
the and for with that this from have has will after over into about their
more than they were been what when who says said new una unos unas los las del
que por con sus mas muy sin son fue ser han hay tambien otro otra todo todos
""".split())


def palabras_clave(titulo):
    """Conjunto de palabras significativas de un titular (para detectar duplicados)."""
    res = set()
    for w in re.findall(r"[a-z0-9]+", normalizar(titulo)):
        if w in PALABRAS_VACIAS:
            continue
        if w.isdigit():
            if len(w) == 4 and w[:2] in ("19", "20"):
                continue  # años: demasiado comunes
            if len(w) < 2:
                continue
        elif len(w) < 4:
            continue
        res.add(w[:7] if len(w) > 7 else w)  # raíz aproximada
    return res


def numero_es(valor, decimales=2):
    """1234.5 -> '1.234,50'"""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


# ----------------------------------------------------------------------
#  Fechas: hora de Madrid sin depender de la base de datos de zonas horarias
#  (en Windows no suele estar instalada). Horario de verano de la UE:
#  del último domingo de marzo al último domingo de octubre, a la 01:00 UTC.
# ----------------------------------------------------------------------


def _ultimo_domingo(anio, mes):
    d = datetime(anio, mes, 31, 1, 0, tzinfo=timezone.utc)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def a_madrid(fecha_utc):
    """Convierte una fecha con zona horaria a hora de Madrid (aware)."""
    fecha_utc = fecha_utc.astimezone(timezone.utc)
    verano = _ultimo_domingo(fecha_utc.year, 3) <= fecha_utc < _ultimo_domingo(fecha_utc.year, 10)
    return fecha_utc.astimezone(timezone(timedelta(hours=2 if verano else 1)))


def ahora_madrid():
    return a_madrid(datetime.now(timezone.utc))


def fecha_larga(f):
    return f"{config.DIAS[f.weekday()].capitalize()}, {f.day} de {config.MESES[f.month - 1]} de {f.year}"


def fecha_corta(f):
    """'3 dic · 21:14' (hora de Madrid)."""
    f = a_madrid(f)
    return f"{f.day} {config.MESES[f.month - 1][:3]}, {f:%H:%M}"


# ----------------------------------------------------------------------
#  Red (se puede sustituir en las pruebas)
# ----------------------------------------------------------------------


def descargar(url, tiempo=None, cabeceras=None):
    cab = {"User-Agent": config.AGENTE,
           "Accept": "application/rss+xml, application/xml, text/xml, application/json, */*"}
    if cabeceras:
        cab.update(cabeceras)
    peticion = urllib.request.Request(url, headers=cab)
    with urllib.request.urlopen(peticion, timeout=tiempo or config.TIEMPO_ESPERA) as r:
        return r.read()


def descargar_json(url, descargador=descargar):
    return json.loads(descargador(url).decode("utf-8", errors="replace"))

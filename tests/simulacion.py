# -*- coding: utf-8 -*-
"""Datos SIMULADOS solo para pruebas automáticas y capturas de diseño.
Nada de esto se usa jamás en la generación real del periódico."""
import hashlib
import json
import math
import random
import re
import urllib.parse
from datetime import datetime, timedelta, timezone

TEMAS = ["presupuestos del Gobierno", "reforma educativa en el Congreso", "incendio forestal en la sierra",
         "récord de turistas internacionales", "acuerdo comercial con la Unión Europea", "huelga de transporte",
         "descubrimiento científico en el CSIC", "nueva ley de vivienda", "temporal de lluvia en el Mediterráneo",
         "cumbre del clima", "elecciones autonómicas", "inflación de noviembre", "final de Copa", "premio de literatura",
         "ola de frío en Europa", "acuerdo de paz en Oriente Medio", "crisis energética", "tenis: final del torneo",
         "Gran Premio de Fórmula 1", "tecnología: nuevo chip europeo", "sanidad: campaña de vacunación"]


def _rss(url, base_img, ahora):
    h = int(hashlib.md5(url.encode()).hexdigest(), 16)
    rnd = random.Random(h)
    comun = "opinion" in url or "commentisfree" in url
    items = []
    for k in range(14):
        tema = TEMAS[(k * 3 + h) % len(TEMAS)] if k < 7 else TEMAS[rnd.randrange(len(TEMAS))]
        if k < 3:
            tema = TEMAS[k]                          # los mismos temas arriba en todos los medios
        titulo = f"[PRUEBA] {tema.capitalize()} {'' if k < 3 else k}".strip()
        enlace = f"https://ejemplo.test/{'opinion/' if comun else ''}{hashlib.md5((url + titulo).encode()).hexdigest()[:10]}"
        f = (ahora - timedelta(hours=k * 2 + 1)).strftime("%a, %d %b %Y %H:%M:%S +0000")
        img = f'<media:content url="{base_img}/{k % 6}.svg" medium="image" type="image/jpeg" width="800"/>' if rnd.random() > .25 else ""
        items.append(f"<item><title>{titulo}</title><link>{enlace}</link>"
                     f"<description>Resumen de prueba de la noticia sobre {tema}, con texto suficiente para comprobar el diseño de las tarjetas.</description>"
                     f"<pubDate>{f}</pubDate><dc:creator>Autora de Prueba</dc:creator>{img}</item>")
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>t</title>' + "".join(items) + "</channel></rss>").encode()


def _yahoo(url, ahora):
    simbolo = urllib.parse.unquote(url.split("/chart/")[1].split("?")[0])
    rango = re.search(r"range=(\w+)", url).group(1)
    n = {"1d": 78, "5d": 130, "1mo": 22, "6mo": 126, "1y": 252}[rango]
    paso = {"1d": 300, "5d": 1800, "1mo": 86400, "6mo": 86400, "1y": 86400}[rango]
    rnd = random.Random(simbolo + rango)
    base = 5000 + (hash(simbolo) % 1000) * 7
    ahora_s = int(ahora.timestamp())
    ts = [ahora_s - paso * (n - i) for i in range(n)]
    v, cierres = base, []
    for _ in ts:
        v *= 1 + rnd.uniform(-.004, .0042)
        cierres.append(round(v, 2))
    return json.dumps({"chart": {"result": [{"meta": {"regularMarketPrice": cierres[-1], "regularMarketTime": ts[-1],
                                                      "gmtoffset": 3600},
                                             "timestamp": ts, "indicators": {"quote": [{"close": cierres}]}}]}}).encode()


def descargador_falso(base_img="http://127.0.0.1:8765", ahora=None):
    ahora = ahora or datetime.now(timezone.utc)

    def get(url, *a, **k):
        if "finance.yahoo.com" in url:
            return _yahoo(url, ahora)
        if "/feed/onthisday/" in url:
            tipo = "selected" if "/selected/" in url else "events"
            eventos = [{"text": f"Suceso de prueba número {i} ocurrido en Madrid", "year": 1500 + i * 97,
                        "pages": [{"title": f"Prueba_{i}", "normalizedtitle": f"Prueba {i}", "type": "standard",
                                   "extract": "Texto de prueba " * 20, "description": "Madrid, España",
                                   "content_urls": {"desktop": {"page": f"https://es.wikipedia.org/wiki/Prueba_{i}"}}}]}
                       for i in range(5)] + \
                      [{"text": f"Evento mundial de prueba {i}", "year": 1700 + i * 55,
                        "pages": [{"title": f"Mundo_{i}", "normalizedtitle": f"Mundo {i}", "type": "standard",
                                   "extract": "Mundo de prueba " * 20, "description": "evento",
                                   "content_urls": {"desktop": {"page": f"https://es.wikipedia.org/wiki/Mundo_{i}"}}}]}
                       for i in range(5)]
            return json.dumps({tipo: eventos}).encode()
        if "wikipedia.org/w/api.php" in url or "commons.wikimedia.org" in url:
            if "prop=extracts" in url:
                return json.dumps({"query": {"pages": [{"extract": "Primer párrafo de prueba.\nSegundo párrafo de prueba."}]}}).encode()
            raise OSError("sin imagen en pruebas")
        if "stooq.com" in url:
            raise OSError("sin stooq en pruebas")
        return _rss(url, base_img, ahora)
    return get

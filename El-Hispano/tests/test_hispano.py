# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import generar
from hispano import config, historia, mercados, noticias, render
from hispano.utiles import a_madrid, palabras_clave
from tests.simulacion import descargador_falso

RSS = b"""<?xml version="1.0"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<channel><item><title>Titular uno &amp; dos</title><link>https://x.test/a</link><description>&lt;p&gt;Un resumen suficientemente largo para mostrarlo.&lt;/p&gt;</description>
<pubDate>Fri, 04 Dec 2026 10:00:00 +0000</pubDate><dc:creator>Ana Gil</dc:creator><media:content url="https://x.test/i.jpg" medium="image"/></item>
<item><title>Otro</title><link>https://x.test/opinion/b</link></item></channel></rss>"""
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom titular</title><link href="https://y.test/1"/>
<summary>Resumen de la entrada atom suficientemente largo.</summary><author><name>Luis</name></author><updated>2026-12-04T09:00:00Z</updated></entry></feed>"""


class Feeds(unittest.TestCase):
    def test_rss(self):
        n = noticias.parsear_feed(RSS)
        self.assertEqual(len(n), 2)
        self.assertEqual(n[0]["titulo"], "Titular uno & dos")
        self.assertEqual(n[0]["autor"], "Ana Gil")
        self.assertEqual(n[0]["imagen"], "https://x.test/i.jpg")
        self.assertIsNotNone(n[0]["fecha"])

    def test_atom(self):
        n = noticias.parsear_feed(ATOM)
        self.assertEqual((n[0]["titulo"], n[0]["autor"]), ("Atom titular", "Luis"))

    def test_feed_roto_no_rompe_todo(self):
        def get(url, *a, **k):
            if "elpais" in url:
                raise urllib.error.URLError("caído")
            if "elmundo" in url:
                return b"<html>no es xml"
            return RSS
        cache, _ = noticias.cargar_todos(config.FUENTES, get, verbose=False)
        self.assertTrue(any(cache.values()))

    def test_duplicados_entre_medios(self):
        f1 = config.F("espana", "A", "u1")
        f2 = config.F("espana", "B", "u2")
        mk = lambda t, f, e: noticias.Noticia(t, e, "", None, None, None, "", f.fuente, "es", feed=f)
        n = [mk("El Gobierno aprueba los presupuestos de 2027 en el Consejo de Ministros", f1, "https://a/1"),
             mk("Consejo de Ministros aprueba los presupuestos del Gobierno para 2027", f2, "https://b/1"),
             mk("Final de Copa: el Athletic gana en la prórroga", f1, "https://a/2")]
        g = noticias.agrupar(n)
        self.assertEqual(len(g), 2)

    def test_opinion_separada(self):
        self.assertTrue(noticias.es_opinion_por_url("https://elpais.com/opinion/2026-12-01/x.html"))
        self.assertFalse(noticias.es_opinion_por_url("https://elpais.com/espana/2026/x.html"))


class Hora(unittest.TestCase):
    def test_madrid_invierno_y_verano(self):
        self.assertEqual(a_madrid(datetime(2026, 12, 3, 23, 30, tzinfo=timezone.utc)).day, 4)   # 00:30 del 4
        self.assertEqual(a_madrid(datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)).hour, 14)
        self.assertEqual(a_madrid(datetime(2026, 3, 29, 0, 59, tzinfo=timezone.utc)).hour, 1)
        self.assertEqual(a_madrid(datetime(2026, 3, 29, 1, 0, tzinfo=timezone.utc)).hour, 3)


class Historia(unittest.TestCase):
    def test_cambia_cada_dia(self):
        a = historia.curadas_del_dia(datetime(2026, 12, 3))
        b = historia.curadas_del_dia(datetime(2026, 12, 4))
        self.assertNotEqual([e["titulo"] for e in a["mundo"]], [e["titulo"] for e in b["mundo"]])
        self.assertTrue(a["espana"] and a["mundo"] and b["espana"] and b["mundo"])

    def test_fichas_completas(self):
        for e in historia.cargar_curadas():
            for k in ("fecha", "ambito", "anio", "titulo", "lugar", "contexto", "relato", "importancia", "fuente"):
                self.assertTrue(e.get(k), (e.get("fecha"), k))
            m, d = map(int, e["fecha"].split("-"))
            datetime(2024, m, d)      # fecha válida (2024 es bisiesto)

    def test_sin_red_funciona(self):
        h = historia.construir(datetime(2026, 12, 3), en_red=False)
        self.assertTrue(h["espana"] and h["mundo"] and not h["wikipedia"])

    def test_con_wikipedia_simulada_rellena(self):
        h = historia.construir(datetime(2026, 2, 10), descargador_falso(), en_red=True)
        self.assertEqual((len(h["espana"]), len(h["mundo"])), (3, 3))
        self.assertTrue(h["wikipedia"])

    def test_wikipedia_caida_no_rompe(self):
        def get(*a, **k):
            raise OSError("sin red")
        h = historia.construir(datetime(2026, 12, 3), get, en_red=True)
        self.assertTrue(h["espana"])


class Mercados(unittest.TestCase):
    def test_parseo_y_variacion(self):
        ahora = datetime.now(timezone.utc)
        r = mercados.cargar_mercados(descargador_falso(ahora=ahora), verbose=False, ahora=ahora)
        self.assertEqual(len(r), len(config.INDICES))
        i = r[0]
        self.assertAlmostEqual(i["cambio"], i["valor"] - i["previo"], places=1)
        self.assertEqual(set(i["rangos"]), {"1D", "5D", "1M", "6M", "1A"})
        self.assertTrue(all(len(v) <= config.PUNTOS_MAX for v in i["rangos"].values()))

    def test_sin_datos_no_inventa(self):
        def get(*a, **k):
            raise OSError("caído")
        self.assertEqual(mercados.cargar_mercados(get, verbose=False), [])

    def test_reducir(self):
        pts = [(i, float(i)) for i in range(1000)]
        r = mercados.reducir(pts, 100)
        self.assertEqual((r[0], r[-1]), (pts[0], pts[-1]))
        self.assertLessEqual(len(r), 100)


class Pagina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp())
        datos, ind, hist, ahora, dia, _ = generar.generar(descargador_falso(), True, None, verbose=False)
        cls.datos = datos
        cls.ruta = generar.escribir_sitio(cls.dir, datos, ind, hist, ahora, dia)
        cls.html = cls.ruta.read_text(encoding="utf-8")

    def test_orden_y_anclas(self):
        ids = ["portada", "espana", "internacional", "politica", "economia", "mercados", "deportes",
               "buenas-noticias", "tal-dia-como-hoy"]
        pos = [self.html.index(f'<section id="{i}"') for i in ids]
        self.assertEqual(pos, sorted(pos))
        for i in ids:
            self.assertIn(f'href="#{i}"', self.html)
        self.assertIn("Lo más destacado de España", self.html)

    def test_sin_duplicados_en_pagina(self):
        import re
        enlaces = re.findall(r'<h[2-4]><a href="([^"]+)"', self.html)
        self.assertEqual(len(enlaces), len(set(enlaces)))

    def test_opinion_aparte(self):
        self.assertIn("Opinión y análisis", self.html)

    def test_archivos_pwa(self):
        for f in ("manifest.webmanifest", "service-worker.js", "icons/icon-192.png", "icons/icon-512.png",
                  "icons/apple-touch-icon.png", "icons/favicon.ico", "estilo.css", "hispano.js", ".nojekyll"):
            self.assertTrue((self.dir / f).exists(), f)
        m = json.loads((self.dir / "manifest.webmanifest").read_text())
        self.assertEqual((m["name"], m["short_name"]), ("El Hispano", "Hispano"))
        self.assertNotIn("{{BUILD}}", (self.dir / "service-worker.js").read_text())
        for ic in m["icons"]:
            self.assertTrue((self.dir / ic["src"]).exists())

    def test_mercados_json_valido(self):
        import re
        j = re.search(r'id="datos-mercados">(.*?)</script>', self.html, re.S).group(1)
        self.assertEqual(len(json.loads(j.replace("<\\/", "</"))), len(config.INDICES))

    def test_pagina_vacia_honesta(self):
        d = noticias.seleccionar_todo([], datetime.now(timezone.utc))
        h = render.construir_pagina(d, [], {"espana": [], "mundo": []}, [], a_madrid(datetime.now(timezone.utc)), "t")
        self.assertIn("No se muestran cifras simuladas", h)


if __name__ == "__main__":
    unittest.main()

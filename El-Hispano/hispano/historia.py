# -*- coding: utf-8 -*-
"""
TAL DÍA COMO HOY

Dos fuentes, por este orden de calidad:
  1. datos/efemerides.json: fichas escritas y revisadas a mano (contexto, relato,
     importancia, fuente). Cubren un número limitado de fechas (ver README).
  2. Wikipedia en español (API oficial de "Efemérides" + resúmenes de artículos),
     que cubre los 366 días del año cuando hay conexión. Texto bajo licencia
     CC BY-SA; se cita siempre el artículo. Las imágenes solo se usan si están
     en Wikimedia Commons con licencia libre (se comprueba la licencia).

Si no hay red, la sección sigue funcionando con las fichas propias; si ese día
tampoco tiene ficha propia, lo dice con claridad (no se inventa nada).
"""

import json
import re
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from . import config
from .utiles import descargar, descargar_json, limpiar_html, normalizar, recortar

RUTA_CURADAS = config.RAIZ / "datos" / "efemerides.json"

PATRON_ESPANA = re.compile(
    r"\b(espana|espanol\w*|espanyol|reino de (castilla|aragon|leon|navarra|espana)|madrid|barcelona|sevilla|"
    r"granada|cadiz|valencia|toledo|castilla|aragon|cataluna|andalucia|galicia|navarra|asturias|"
    r"reconquista|franquis\w+|franco|guerra civil espanola|borbon\w*|casa de austria|felipe ii|carlos v|"
    r"reyes catolicos|imperio espanol|corona de (castilla|aragon)|monarquia hispanica|"
    r"cortes de cadiz|union iberica|al-andalus|conquistador\w*)\b")


def clave_dia(f):
    return f"{f.month:02d}-{f.day:02d}"


def etiqueta_anio(anio):
    return f"{abs(anio)} a. C." if anio < 0 else str(anio)


# ----------------------------------------------------------------------
#  1. Fichas propias
# ----------------------------------------------------------------------
def cargar_curadas(ruta=RUTA_CURADAS):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def curadas_del_dia(f, ruta=RUTA_CURADAS):
    res = {"espana": [], "mundo": []}
    k = clave_dia(f)
    for e in cargar_curadas(ruta):
        if e.get("fecha") == k and e.get("ambito") in res:
            e = dict(e, origen="curada")
            res[e["ambito"]].append(e)
    for lista in res.values():
        lista.sort(key=lambda e: e["anio"])
    return res


def dias_con_ficha(ruta=RUTA_CURADAS):
    return sorted({e["fecha"] for e in cargar_curadas(ruta)})


# ----------------------------------------------------------------------
#  2. Wikipedia
# ----------------------------------------------------------------------
def _api(parametros, descargador, host=config.WIKI_API):
    url = f"{host}/w/api.php?format=json&formatversion=2&redirects=1&" + urllib.parse.urlencode(parametros)
    return descargar_json(url, descargador)


def extracto_largo(titulo, descargador, caracteres=1400):
    datos = _api({"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1,
                  "exchars": caracteres, "titles": titulo}, descargador)
    paginas = datos.get("query", {}).get("pages", [])
    return (paginas[0].get("extract") or "").strip() if paginas and not paginas[0].get("missing") else ""


def imagen_libre(titulo, descargador):
    """Imagen del artículo SOLO si está en Wikimedia Commons con licencia libre."""
    try:
        d = _api({"action": "query", "prop": "pageimages", "piprop": "name", "titles": titulo}, descargador)
        pag = d["query"]["pages"][0]
        archivo = pag.get("pageimage")
        if not archivo:
            return None
        c = _api({"action": "query", "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 800,
                  "titles": "File:" + archivo}, descargador, host="https://commons.wikimedia.org")
        p = c["query"]["pages"][0]
        if p.get("missing") or not p.get("imageinfo"):
            return None            # no está en Commons: podría no ser libre
        info = p["imageinfo"][0]
        meta = info.get("extmetadata", {})
        licencia = limpiar_html(meta.get("LicenseShortName", {}).get("value", ""))
        if not re.match(r"(CC[ -]BY|CC0|Public domain|PD|Dominio p)", licencia, re.I) or re.search(r"\bNC\b|-NC", licencia):
            return None
        autor = limpiar_html(meta.get("Artist", {}).get("value", "")) or "Autor desconocido"
        return {"url": info.get("thumburl") or info.get("url"), "pagina": info.get("descriptionurl"),
                "credito": f"{recortar(autor, 80)} · {licencia} · Wikimedia Commons"}
    except Exception:  # noqa: BLE001
        return None


def _pagina_principal(ev):
    paginas = [p for p in ev.get("pages", []) if p.get("type", "standard") == "standard"] or ev.get("pages", [])
    texto = normalizar(ev.get("text", ""))
    for p in paginas:
        t = normalizar(p.get("normalizedtitle") or (p.get("title") or "").replace("_", " "))
        if t and t in texto:
            return p
    return paginas[0] if paginas else None


def _es_de_espana(ev):
    partes = [ev.get("text", "")]
    for p in ev.get("pages", [])[:3]:
        partes += [p.get("description", ""), (p.get("extract") or "")[:300]]
    return bool(PATRON_ESPANA.search(normalizar(" ".join(partes))))


def _puntos(ev, extra):
    p = _pagina_principal(ev) or {}
    return 2 * len(ev.get("pages", [])) + len(p.get("extract") or "") / 150 + extra


def _elegir_variados(eventos, n):
    """Los n más relevantes procurando que sean de siglos distintos."""
    eventos = sorted(eventos, key=lambda e: e["_puntos"], reverse=True)
    res, siglos = [], set()
    for e in eventos:
        if len(res) >= n:
            break
        siglo = e["year"] // 100
        if siglo not in siglos:
            res.append(e)
            siglos.add(siglo)
    for e in eventos:
        if len(res) >= n:
            break
        if e not in res:
            res.append(e)
    return sorted(res, key=lambda e: e["year"])


def eventos_wikipedia(f, descargador=descargar):
    """Eventos del día desde la API de Efemérides de Wikipedia (es)."""
    eventos = {}
    for tipo, extra in (("selected", 6), ("events", 0)):
        try:
            url = f"{config.WIKI_API}/api/rest_v1/feed/onthisday/{tipo}/{f.month:02d}/{f.day:02d}"
            for ev in descargar_json(url, descargador).get(tipo, []):
                if "year" not in ev or not ev.get("text") or not ev.get("pages"):
                    continue
                clave = (ev["year"], normalizar(ev["text"])[:50])
                ev["_puntos"] = _puntos(ev, extra)
                if clave not in eventos or eventos[clave]["_puntos"] < ev["_puntos"]:
                    eventos[clave] = ev
        except Exception:  # noqa: BLE001
            continue
    return list(eventos.values())


def ficha_desde_evento(ev, descargador):
    p = _pagina_principal(ev)
    titulo = (p.get("normalizedtitle") or p.get("title", "").replace("_", " ")) if p else ev["text"][:60]
    url = ((p.get("content_urls") or {}).get("desktop") or {}).get("page") if p else None
    try:
        largo = extracto_largo(titulo, descargador)
    except Exception:  # noqa: BLE001
        largo = ""
    relato = largo or (p.get("extract") if p else "") or ""
    ficha = {
        "anio": ev["year"], "titulo": titulo, "lugar": "", "contexto": "",
        "resumen_dia": limpiar_html(ev["text"]), "relato": relato, "importancia": "",
        "fuente": {"nombre": "Wikipedia en español: " + titulo, "url": url or "https://es.wikipedia.org"},
        "origen": "wikipedia", "wiki": titulo,
    }
    return ficha


def wikipedia_del_dia(f, descargador=descargar, por_bloque=config.HISTORIA_POR_BLOQUE, excluir=None):
    excluir = excluir or {"espana": set(), "mundo": set()}
    eventos = eventos_wikipedia(f, descargador)
    es = [e for e in eventos if _es_de_espana(e) and e["year"] not in excluir["espana"]]
    mundo = [e for e in eventos if not _es_de_espana(e) and e["year"] not in excluir["mundo"]]
    elegidos = {"espana": _elegir_variados(es, por_bloque), "mundo": _elegir_variados(mundo, por_bloque)}
    return {k: [ficha_desde_evento(e, descargador) for e in v] for k, v in elegidos.items()}


# ----------------------------------------------------------------------
#  Composición final
# ----------------------------------------------------------------------
def construir(f, descargador=descargar, en_red=True, por_bloque=config.HISTORIA_POR_BLOQUE, ruta=RUTA_CURADAS):
    """Devuelve {'espana': [...], 'mundo': [...], 'wikipedia': bool, 'fecha': 'MM-DD'}."""
    res = curadas_del_dia(f, ruta)
    usa_wiki = False
    if en_red:
        necesita = any(len(res[k]) < por_bloque for k in res)
        if necesita:
            wiki = wikipedia_del_dia(
                f, descargador, por_bloque,
                excluir={k: {e["anio"] for e in res[k]} for k in res})
            for k in res:
                titulos = {normalizar(e["titulo"]) for e in res[k]}
                for e in wiki[k]:
                    if len(res[k]) < por_bloque and normalizar(e["titulo"]) not in titulos:
                        res[k].append(e)
                        usa_wiki = True
        # imágenes libres (fichas propias con artículo asociado y fichas de Wikipedia)
        pendientes = [e for k in res for e in res[k] if e.get("wiki")]
        if pendientes:
            with ThreadPoolExecutor(max_workers=4) as pool:
                for e, img in zip(pendientes, pool.map(lambda x: imagen_libre(x["wiki"], descargador), pendientes)):
                    if img:
                        e["imagen"] = img
    for k in res:
        res[k].sort(key=lambda e: e["anio"])
    return {"espana": res["espana"], "mundo": res["mundo"], "wikipedia": usa_wiki, "fecha": clave_dia(f)}

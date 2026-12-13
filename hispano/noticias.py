# -*- coding: utf-8 -*-
"""Lectura de feeds RSS/Atom, detección de duplicados y selección por relevancia."""

import html
import math
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional

from . import config
from .utiles import descargar, limpiar_html, normalizar, palabras_clave, recortar


# ======================================================================
#  Modelos
# ======================================================================
@dataclass
class Noticia:
    """Una noticia tal como la publica un feed concreto."""
    titulo: str
    enlace: str
    resumen: str
    imagen: Optional[str]
    imagen_hd: Optional[str]
    fecha: Optional[datetime]
    autor: str
    fuente: str
    idioma: str
    categorias: list = field(default_factory=list)
    feed: object = None
    pos: int = 0              # posición en su feed (los medios ponen arriba lo importante)
    opinion: bool = False
    tema: str = ""
    cid: int = -1             # identificador del grupo de noticias iguales


@dataclass
class Nota:
    """Una historia a mostrar: la mejor versión de una noticia (y quién más la cuenta)."""
    titulo: str
    enlace: str
    resumen: str
    imagen: Optional[str]
    imagen_hd: Optional[str]
    credito_imagen: str
    fecha: Optional[datetime]
    autor: str
    fuente: str
    idioma: str
    tema: str
    opinion: bool
    region: str
    tambien: list
    puntos: float
    cid: int
    pais: str = "INT"


# ======================================================================
#  Filtros por palabras clave
# ======================================================================
PALABRAS_POLITICA = re.compile(
    r"\b(gobierno|president[ea]s?|ministr[oa]s?|elecciones|electoral(es)?|"
    r"parlament\w*|congreso|senado|diputad[oa]s?|partidos?|pp|psoe|vox|sumar|"
    r"podemos|junts|erc|pnv|bildu|feijoo|sanchez|abascal|trump|biden|putin|zelenski|"
    r"macron|merz|meloni|starmer|von der leyen|otan|ue|union europea|"
    r"comision europea|coalicion|oposicion|mocion|reforma|leyes?|decreto|"
    r"votacion|votar|politic[oa]s?|casa blanca|kremlin|moncloa|referendum|"
    r"candidat[oa]s?|alcald[ei]\w*|embajad\w*|sanciones|diplomatic\w*|"
    r"legislatura|presupuestos|investidura|tribunal supremo|fiscal general|"
    r"government|minister|election|parliament|senate|congress|labour|tory|tories|"
    r"downing street|white house|sanctions|diplomat\w*|treaty|referendum)\b"
)
PALABRAS_MERCADOS = re.compile(
    r"\b(bolsa|bursatil\w*|ibex|wall street|nasdaq|dow jones|s&p|cotiza\w*|"
    r"prima de riesgo|bonos?|euribor|tipos de interes|banco central|bce|reserva federal|"
    r"brent|petroleo|divisas?|dolar|bitcoin|criptomonedas?|indices?|dax|cac 40|ftse|"
    r"stocks?|shares|markets?|investors?|bond yields?|gilts?|sterling|equities)\b"
)
PALABRAS_POSITIVO = re.compile(
    r"\b(avance|avanza\w*|descubr\w+|logra\w*|consigue\w*|recupera\w*|salva\w*|"
    r"reintrodu\w+|regresa\w*|exito|aprueba\w* (un )?(nuevo )?(tratamiento|farmaco|vacuna)|"
    r"curar?|cura|vacuna|hallazgo|innovaci\w+|solidari\w+|rescat\w+|reduce\w*|mejora\w*|"
    r"protege\w*|proteccion|conserva\w*|restaura\w*|primera vez|nueva especie|"
    r"breakthrough|discover\w*|recover\w*|saves?|saved|restor\w+|rewild\w*|first-ever|cure|"
    r"hope|success\w*|improv\w+|protect\w*)\b"
)
PALABRAS_NEGATIVO = re.compile(
    r"\b(muert\w+|mata\w*|asesin\w+|ataque\w*|guerra|bomb\w+|crisis|tiroteo|"
    r"naufrag\w+|accidente|crimen|violaci\w+|terror\w*|atentado|masacre|"
    r"killed|dead|deaths?|war|attack\w*|murder\w*|shooting|crash|abuse|crisis)\b"
)

TEMAS_ES = [
    ("Sucesos", re.compile(r"\b(detenid\w+|detiene\w*|asesin\w+|crimen|homicid\w+|policia|guardia civil|incendio|"
                           r"accidente|apunal\w+|tirote\w+|rescat\w+|desaparecid\w+|naufrag\w+|muere\w*|fallec\w+)\b")),
    ("Sanidad", re.compile(r"\b(sanidad|hospital\w*|salud|medic\w+|vacuna\w*|enfermedad\w*|cancer|paciente\w*|sanitari\w+)\b")),
    ("Educación", re.compile(r"\b(educacion|colegios?|escuelas?|universidad\w*|alumnos|profesores|selectividad|estudiantes|pisa)\b")),
]
TEMAS_DEPORTE = [
    ("Champions League", re.compile(r"\b(champions)\b")),
    ("LaLiga", re.compile(r"\b(laliga|la liga|barcelona|real madrid|atletico|sevilla fc|athletic|villarreal|betis|real sociedad)\b")),
    ("Selecciones", re.compile(r"\b(seleccion\w*|luis de la fuente|eurocopa|mundial)\b")),
    ("Baloncesto", re.compile(r"\b(baloncesto|acb|nba|euroliga|basket\w*)\b")),
    ("Tenis", re.compile(r"\b(tenis|tennis|alcaraz|djokovic|sinner|nadal|atp|wta|grand slam|wimbledon)\b")),
    ("Fórmula 1", re.compile(r"\b(formula 1|f1|formula one|verstappen|sainz|alonso|hamilton|gran premio|grand prix)\b")),
    ("MotoGP", re.compile(r"\b(motogp|marquez|moto2|moto3|bagnaia)\b")),
]
REGIONES = {
    "Europa": re.compile(r"\b(ucrania|ukrain\w*|rusia|russia\w*|francia|france|french|alemania|german\w*|reino unido|"
                         r"britain|british|uk|londres|london|bruselas|brussels|union europea|\beu\b|italia|italy|"
                         r"polonia|poland|paris|berlin|hungria|hungary|grecia|greece|europa|europe\w*|nato|otan)\b"),
    "América": re.compile(r"\b(estados unidos|eeuu|ee uu|trump|washington|mexic\w+|canada|canadian|brasil|brazil\w*|"
                          r"argentin\w+|venezuel\w+|colombia\w*|cuba\w*|chile\w*|peru\w*|latinoamerica|america\w*|"
                          r"white house|haiti|ecuador|bolivia|panama|nicaragua|guatemala)\b"),
    "Asia": re.compile(r"\b(china|chin\w+|japon|japan\w*|india\w*|corea|korea\w*|taiwan|pakistan|afganistan|afghan\w*|"
                       r"indonesia\w*|filipinas|philippine\w*|vietnam\w*|tailandia|thailand|myanmar|birmania|asia\w*|"
                       r"pekin|beijing|tokio|tokyo|bangladesh|nepal)\b"),
    "África": re.compile(r"\b(africa\w*|nigeria\w*|sudan\w*|etiopia|ethiopia\w*|kenia|kenya\w*|sudafrica|congo|somalia|"
                         r"libia|libya\w*|marruecos|morocc\w+|mali|niger|egipto|egypt\w*|argelia|algeria\w*|sahel|"
                         r"uganda|ghana|senegal|camerun|mozambique|zimbabwe|tunez|tunisia)\b"),
    "Oriente Medio": re.compile(r"\b(israel\w*|gaza|palestin\w+|iran\w*|irak|iraq\w*|siria|syria\w*|libano|lebanon|lebanese|"
                                r"yemen|arabia|saudi|catar|qatar|turquia|turkey|turkish|hamas|hezbola|hezbollah|"
                                r"oriente medio|middle east|cisjordania|west bank|emiratos|houthi\w*)\b"),
    "Oceanía": re.compile(r"\b(australia\w*|nueva zelanda|new zealand|oceania|papua|fiyi|fiji|sidney|sydney|melbourne)\b"),
}
ORDEN_REGIONES = ["Europa", "América", "Asia", "África", "Oriente Medio", "Oceanía"]

URL_OPINION = re.compile(
    r"/(opinion|opinión|editoriales?|tribunas?|columnas?|commentisfree|cartas-al-director|blogs?|firmas|"
    r"el-acento|el-rincon)/", re.I)


def coincide(patron, *textos):
    return bool(patron.search(normalizar(" ".join(t or "" for t in textos))))


def es_politica(x):
    return coincide(PALABRAS_POLITICA, x.titulo, x.resumen)


def es_opinion_por_url(enlace, categorias=()):
    return bool(URL_OPINION.search(enlace)) or any(
        "opini" in normalizar(c) or "editorial" in normalizar(c) for c in categorias)


# ======================================================================
#  Lectura de feeds (RSS 2.0, RSS 1.0/RDF y Atom)
# ======================================================================
def nombre_local(el):
    return el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""


def parsear_fecha(texto):
    if not texto:
        return None
    texto = texto.strip()
    try:
        fecha = parsedate_to_datetime(texto)
    except (TypeError, ValueError, IndexError):
        try:
            fecha = datetime.fromisoformat(texto.replace("Z", "+00:00"))
        except ValueError:
            return None
    if fecha is None:
        return None
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=timezone.utc)
    return fecha.astimezone(timezone.utc)


def direccion_valida(url):
    if not url:
        return None
    url = url.strip()
    if url.startswith("//"):
        url = "https:" + url
    return url if re.match(r"https?://", url, re.I) else None


def mejorar_imagen(url):
    """La BBC publica miniaturas pequeñas: pedimos la versión grande."""
    if "ichef.bbci.co.uk" in url:
        grande = re.sub(r"/(\d{2,4})/(?=cpsprodpb|amz)", "/800/", url, count=1)
        if grande != url:
            return grande
    return None


def buscar_imagen(el, textos_html):
    candidatas = []
    for hijo in el.iter():
        nombre = nombre_local(hijo)
        url = None
        if nombre in ("content", "thumbnail", "enclosure"):
            url = hijo.get("url")
        elif nombre == "link" and hijo.get("rel") == "enclosure":
            url = hijo.get("href")
        url = direccion_valida(url)
        if not url:
            continue
        tipo = (hijo.get("type") or hijo.get("medium") or "").lower()
        if nombre != "thumbnail":
            if tipo and not tipo.startswith("image"):
                continue
            if not tipo and not re.search(r"\.(jpe?g|png|webp|gif)(\?|$)", url, re.I):
                continue
        try:
            ancho = int(hijo.get("width") or 0)
        except ValueError:
            ancho = 0
        candidatas.append((ancho, url))
    if candidatas:
        return max(candidatas, key=lambda c: c[0])[1]
    for bruto in textos_html:
        for url in re.findall(r"<img[^>]+src=[\"']([^\"']+)", bruto or "", re.I):
            url = direccion_valida(html.unescape(url))
            if url and not re.search(r"pixel|1x1|feedburner|tracking|logo", url, re.I):
                return url
    return None


def limpiar_autor(texto):
    texto = limpiar_html(texto)
    texto = re.sub(r"^\S+@\S+\s*\((.*)\)$", r"\1", texto)   # 'a@b.com (Nombre)'
    texto = re.sub(r"\s*\S+@\S+", "", texto).strip()
    return texto[:70]


def parsear_feed(contenido):
    """Devuelve una lista de diccionarios con los datos de cada noticia del feed."""
    try:
        raiz = ET.fromstring(contenido)
    except ET.ParseError:
        texto = contenido.decode("utf-8", errors="replace") if isinstance(contenido, bytes) else contenido
        texto = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", texto)
        texto = re.sub(r"^<\?xml[^>]*\?>", "", texto.strip())
        raiz = ET.fromstring(texto)
    noticias = []
    for el in raiz.iter():
        if nombre_local(el) not in ("item", "entry"):
            continue
        t = {}
        categorias = []
        for hijo in el:
            n = nombre_local(hijo)
            if n == "link":
                href = hijo.get("href")
                if href:
                    if hijo.get("rel", "alternate") == "alternate":
                        t.setdefault("link", href)
                elif hijo.text and hijo.text.strip():
                    t.setdefault("link", hijo.text.strip())
            elif n == "content" and not hijo.get("url"):
                t.setdefault("content", "".join(hijo.itertext()))
            elif n == "category":
                categorias.append((hijo.get("term") or "".join(hijo.itertext())).strip())
            elif n == "author":
                nombre = next((h for h in hijo if nombre_local(h) == "name"), None)
                t.setdefault("autor", "".join(nombre.itertext()) if nombre is not None else "".join(hijo.itertext()))
            elif n in ("title", "description", "summary", "encoded", "creator",
                       "pubDate", "published", "updated", "date"):
                clave = "autor" if n == "creator" else n
                t.setdefault(clave, "".join(hijo.itertext()).strip())
        titulo = limpiar_html(t.get("title"))
        enlace = direccion_valida(t.get("link"))
        if not titulo or not enlace:
            continue
        bruto = t.get("description") or t.get("summary") or t.get("content") or ""
        resumen = limpiar_html(bruto)
        if normalizar(resumen) == normalizar(titulo) or len(resumen) < 25:
            resumen = ""
        imagen = buscar_imagen(el, [bruto, t.get("encoded"), t.get("content")])
        noticias.append({
            "titulo": titulo,
            "enlace": enlace,
            "resumen": recortar(resumen, 200),
            "imagen": imagen,
            "imagen_hd": mejorar_imagen(imagen) if imagen else None,
            "fecha": parsear_fecha(t.get("pubDate") or t.get("published")
                                   or t.get("updated") or t.get("date")),
            "autor": limpiar_autor(t.get("autor")),
            "categorias": [c for c in categorias if c],
        })
    return noticias


def cargar_todos(feeds, descargador=descargar, verbose=True):
    """Descarga cada dirección una sola vez, en paralelo. Devuelve {url: [dict]}."""
    direcciones = {}
    for f in feeds:
        direcciones.setdefault(f.url, f)

    def tarea(f):
        try:
            return f.url, parsear_feed(descargador(f.url)), None
        except Exception as error:  # noqa: BLE001 - cualquier fallo se salta
            return f.url, [], error

    cache, estado = {}, {}
    with ThreadPoolExecutor(max_workers=config.HILOS) as pool:
        for url, items, error in pool.map(tarea, direcciones.values()):
            cache[url] = items
            f = direcciones[url]
            estado[url] = (f.fuente, len(items), error)
            if verbose:
                nombre = f"{f.fuente} ({url.split('//', 1)[-1][-46:]})"
                if error:
                    print(f"  [--] {nombre}: no disponible ({type(error).__name__})")
                else:
                    print(f"  [OK] {nombre}: {len(items)} noticias")
    return cache, estado


# ======================================================================
#  Del feed a las noticias candidatas
# ======================================================================
def es_reciente(item, ahora):
    return item["fecha"] is None or ahora - item["fecha"] <= config.MAX_ANTIGUEDAD


def detectar_tema(n):
    """Afina la etiqueta temática de una noticia según su contenido."""
    tema = n.feed.tema or ""
    sec = n.feed.seccion
    if sec == "espana" and tema in ("Actualidad", "Sociedad"):
        for nombre, patron in TEMAS_ES:
            if coincide(patron, n.titulo, n.resumen):
                return nombre
        return "Sociedad" if tema == "Sociedad" else "Actualidad"
    if sec == "deportes" and tema in ("Deportes", "Fútbol", "Motor", "Fútbol internacional"):
        for nombre, patron in TEMAS_DEPORTE:
            if coincide(patron, n.titulo, n.resumen):
                return nombre
        return tema if tema != "Deportes" else "Deportes"
    return tema


def region_de(n):
    if n.feed.region and n.feed.region in ORDEN_REGIONES:
        return n.feed.region
    mejor, puntos = "", 0
    texto = normalizar(n.titulo + " " + n.resumen)
    for region, patron in REGIONES.items():
        k = len(patron.findall(texto))
        if k > puntos:
            mejor, puntos = region, k
    return mejor


def recolectar(cache, feeds, ahora):
    """Convierte lo descargado en objetos Noticia por cada feed configurado."""
    todas = []
    for f in feeds:
        items = cache.get(f.url, [])
        recientes = [(i, it) for i, it in enumerate(items) if es_reciente(it, ahora)]
        if not recientes:
            recientes = list(enumerate(items))
        cogidas = 0
        for pos, it in recientes:
            if cogidas >= f.maximo:
                break
            txt = (it["titulo"], it["resumen"])
            if f.filtro == "politica" and not coincide(PALABRAS_POLITICA, *txt):
                continue
            if f.filtro == "mercados" and not coincide(PALABRAS_MERCADOS, *txt):
                continue
            if f.filtro == "positivo" and (not coincide(PALABRAS_POSITIVO, *txt)
                                           or coincide(PALABRAS_NEGATIVO, *txt)):
                continue
            opinion = f.tema == "Opinión"
            if not opinion and es_opinion_por_url(it["enlace"], it["categorias"]):
                continue            # los artículos de opinión solo van en su bloque propio
            n = Noticia(titulo=it["titulo"], enlace=it["enlace"], resumen=it["resumen"],
                        imagen=it["imagen"] if config.MOSTRAR_IMAGENES_NOTICIAS else None,
                        imagen_hd=it["imagen_hd"] if config.MOSTRAR_IMAGENES_NOTICIAS else None,
                        fecha=it["fecha"], autor=it["autor"], fuente=f.fuente, idioma=f.idioma,
                        categorias=it["categorias"], feed=f, pos=pos, opinion=opinion)
            n.tema = detectar_tema(n)
            todas.append(n)
            cogidas += 1
    return todas


# ======================================================================
#  Duplicados: la misma noticia en varios medios es UNA sola historia
# ======================================================================
def _enlace_canonico(url):
    return re.sub(r"[?#].*$", "", url).rstrip("/").lower()


def agrupar(noticias):
    """Asigna a cada noticia un `cid`; las que cuentan lo mismo comparten cid."""
    n = len(noticias)
    padre = list(range(n))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    def unir(a, b):
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[rb] = ra

    claves = [palabras_clave(x.titulo) for x in noticias]
    por_enlace, por_palabra = {}, {}
    for i, x in enumerate(noticias):
        por_enlace.setdefault(_enlace_canonico(x.enlace), []).append(i)
        for w in claves[i]:
            por_palabra.setdefault(w, []).append(i)
    for lista in por_enlace.values():
        for j in lista[1:]:
            unir(lista[0], j)
    visto = set()
    for lista in por_palabra.values():
        if len(lista) > 80:          # palabra demasiado común: no sirve para comparar
            continue
        for a in range(len(lista)):
            for b in range(a + 1, len(lista)):
                i, j = lista[a], lista[b]
                par = (i, j)
                if par in visto or raiz(i) == raiz(j):
                    continue
                visto.add(par)
                comun = len(claves[i] & claves[j])
                if comun < 2:
                    continue
                minimo = min(len(claves[i]), len(claves[j])) or 1
                union = len(claves[i] | claves[j]) or 1
                if (comun >= 3 and comun / minimo >= 0.6) or comun / union >= 0.5:
                    unir(i, j)
    grupos = {}
    for i, x in enumerate(noticias):
        x.cid = raiz(i)
        grupos.setdefault(x.cid, []).append(x)
    return grupos


# ======================================================================
#  Relevancia
# ======================================================================
def peso_posicion(x):
    """Lo que un medio coloca arriba es más importante que lo que coloca abajo."""
    return x.feed.peso / (1 + 0.4 * x.pos)


def puntuar(items, ahora):
    mejor_por_medio = {}
    for x in items:
        mejor_por_medio[x.fuente] = max(mejor_por_medio.get(x.fuente, 0), peso_posicion(x))
    base = sum(mejor_por_medio.values())
    base += 0.6 * (len(mejor_por_medio) - 1)             # cuantos más medios la cuentan, más importa
    fechas = [x.fecha for x in items if x.fecha]
    edad_h = (ahora - max(fechas)).total_seconds() / 3600 if fechas else 12
    base *= 0.6 + 0.4 * math.exp(-max(edad_h, 0) / 24)    # la hora cuenta, pero no manda
    return base


def nota_de(items, ahora):
    """Elige la mejor versión de un grupo de noticias iguales y construye la Nota."""
    maximo = max(peso_posicion(x) for x in items)
    candidatas = [x for x in items if peso_posicion(x) >= 0.6 * maximo] or items
    rep = max(candidatas, key=lambda x: (bool(x.imagen), bool(x.resumen), peso_posicion(x)))
    img_item = rep if rep.imagen else next((x for x in sorted(items, key=peso_posicion, reverse=True) if x.imagen), None)
    tambien = sorted({x.fuente for x in items if x.fuente != rep.fuente})
    return Nota(
        titulo=rep.titulo, enlace=rep.enlace,
        resumen=rep.resumen or next((x.resumen for x in items if x.resumen), ""),
        imagen=img_item.imagen if img_item else None,
        imagen_hd=img_item.imagen_hd if img_item else None,
        credito_imagen=img_item.fuente if img_item else "",
        fecha=rep.fecha or next((x.fecha for x in items if x.fecha), None),
        autor=rep.autor, fuente=rep.fuente, idioma=rep.idioma, tema=rep.tema,
        opinion=rep.opinion, region=region_de(rep), tambien=tambien,
        puntos=puntuar(items, ahora), cid=rep.cid, pais=rep.feed.pais)


def elegir(notas, n, tope_tema=None, tope_fuente=None, defecto_tema=99):
    """Las n mejores, sin pasarse de ciertos topes por tema/medio para dar variedad."""
    tope_tema = tope_tema or {}
    cuenta_t, cuenta_f, res, resto = {}, {}, [], []
    for nota in sorted(notas, key=lambda x: x.puntos, reverse=True):
        if len(res) >= n:
            break
        t_ok = cuenta_t.get(nota.tema, 0) < tope_tema.get(nota.tema, defecto_tema)
        f_ok = tope_fuente is None or cuenta_f.get(nota.fuente, 0) < tope_fuente
        if t_ok and f_ok:
            res.append(nota)
            cuenta_t[nota.tema] = cuenta_t.get(nota.tema, 0) + 1
            cuenta_f[nota.fuente] = cuenta_f.get(nota.fuente, 0) + 1
        else:
            resto.append(nota)
    for nota in resto:                        # si faltan, se rellena sin topes
        if len(res) >= n:
            break
        res.append(nota)
    return sorted(res, key=lambda x: x.puntos, reverse=True)


def elegir_destacada(notas):
    """La destacada es una de las 3 primeras: la que tenga foto si la hay."""
    for nota in notas[:3]:
        if nota.imagen:
            return nota
    return notas[0] if notas else None


# ======================================================================
#  Selección de todas las secciones
# ======================================================================
class Selector:
    def __init__(self, noticias, ahora):
        self.ahora = ahora
        self.grupos = agrupar(noticias)
        self.usados = set()

    def tomar(self, pred, n, tope_tema=None, tope_fuente=None, ajuste=None):
        notas = []
        for cid, items in self.grupos.items():
            if cid in self.usados:
                continue
            sel = [x for x in items if pred(x)]
            if not sel:
                continue
            nota = nota_de(sel, self.ahora)
            if ajuste:
                nota.puntos *= ajuste(nota)
            notas.append(nota)
        elegidas = elegir(notas, n, tope_tema, tope_fuente)
        self.usados.update(x.cid for x in elegidas)
        return elegidas


def seleccionar_todo(noticias, ahora):
    L = config.LIMITES
    s = Selector(noticias, ahora)
    d = {}

    # PORTADA: lo más importante de España (cualquier sección nacional, no regional)
    portada = s.tomar(
        lambda x: x.feed.pais == "ES" and x.feed.seccion in ("espana", "politica", "economia")
        and not x.opinion and x.feed.tema != "Comunidades" and x.feed.tema != "Unión Europea",
        1 + L["portada_secundarias"], tope_fuente=3)
    d["portada"] = portada

    # INTERNACIONAL: actualidad mundial + una franja por regiones
    mundo = s.tomar(lambda x: x.feed.seccion == "internacional" and not x.feed.region,
                    L["internacional_mundo"], tope_fuente=2)
    regiones = {}
    for region in ORDEN_REGIONES:
        regiones[region] = s.tomar(
            lambda x, r=region: x.feed.seccion == "internacional" and region_de(x) == r,
            L["internacional_region"], tope_fuente=2)
    d["internacional"] = {"mundo": mundo, "regiones": regiones}

    # POLÍTICA (hechos) y OPINIÓN (aparte)
    d["politica"] = s.tomar(lambda x: x.feed.seccion == "politica" and not x.opinion,
                            L["politica"], tope_tema={"Política española": 5, "Unión Europea": 2,
                                                      "Política internacional": 3}, tope_fuente=3)
    d["opinion"] = s.tomar(lambda x: x.feed.seccion == "politica" and x.opinion,
                           L["opinion"], tope_fuente=2)

    # ESPAÑA: más noticias (lo político ya está en su sección)
    d["espana"] = s.tomar(
        lambda x: x.feed.seccion == "espana" and x.feed.tema != "Comunidades",
        L["espana"], tope_tema={"Actualidad": 4, "Sociedad": 2, "Sucesos": 2, "Educación": 2,
                                "Sanidad": 2, "Ciencia": 2, "Cultura": 2, "Tecnología": 2,
                                "Medio ambiente": 2}, tope_fuente=4,
        ajuste=lambda nota: 0.6 if coincide(PALABRAS_POLITICA, nota.titulo, nota.resumen) else 1.0)
    comunidades = s.tomar(lambda x: x.feed.seccion == "espana" and x.feed.tema == "Comunidades",
                          L["comunidades"], tope_fuente=2)
    d["comunidades"] = comunidades

    d["economia"] = s.tomar(lambda x: x.feed.seccion == "economia", L["economia"],
                            tope_tema={"Economía internacional": 3}, tope_fuente=4)
    d["mercados"] = s.tomar(lambda x: x.feed.seccion == "mercados", L["mercados"], tope_fuente=3)
    d["deportes"] = s.tomar(lambda x: x.feed.seccion == "deportes", L["deportes"],
                            tope_tema={"Deportes": 4}, tope_fuente=4, ajuste=None)
    d["buenas"] = s.tomar(lambda x: x.feed.seccion == "buenas", L["buenas"], tope_fuente=3)
    return d


def fuentes_usadas(d):
    notas = list(d["portada"]) + list(d["espana"]) + list(d["comunidades"]) + list(d["politica"]) \
        + list(d["opinion"]) + list(d["economia"]) + list(d["mercados"]) + list(d["deportes"]) \
        + list(d["buenas"]) + list(d["internacional"]["mundo"])
    for lista in d["internacional"]["regiones"].values():
        notas += lista
    return sorted({n.fuente for n in notas} | {m for n in notas for m in n.tambien})


def contar(d):
    return len({n.cid for n in
                list(d["portada"]) + list(d["espana"]) + list(d["comunidades"]) + list(d["politica"])
                + list(d["opinion"]) + list(d["economia"]) + list(d["mercados"]) + list(d["deportes"])
                + list(d["buenas"]) + list(d["internacional"]["mundo"])
                + [x for l in d["internacional"]["regiones"].values() for x in l]})

# -*- coding: utf-8 -*-
"""
AJUSTES Y FUENTES DE EL HISPANO

Todo lo que puedes querer cambiar está en este archivo:
  - nombre, lema y límites de noticias,
  - la lista de medios (feeds RSS) de cada sección,
  - los índices bursátiles.
Si una fuente falla, el periódico sigue funcionando sin ella.
"""

from collections import namedtuple
from datetime import timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# ======================================================================
#  IDENTIDAD
# ======================================================================
NOMBRE = "EL HISPANO"
NOMBRE_APP = "El Hispano"
NOMBRE_CORTO = "Hispano"
LEMA = "Actualidad española e internacional, en una sola página"
COLOR_TEMA = "#0b1b33"          # azul marino del logo
COLOR_FONDO_APP = "#ffffff"

# ======================================================================
#  AJUSTES GENERALES
# ======================================================================
MAX_ANTIGUEDAD = timedelta(days=3)   # se ignoran noticias más viejas (si hay otras)
TIEMPO_ESPERA = 15                   # segundos máximos por descarga
HILOS = 8                            # descargas simultáneas de noticias
AGENTE = "Mozilla/5.0 (compatible; ElHispano/1.0; lector RSS personal)"

# Imágenes de las noticias: se muestran las miniaturas que el propio medio
# publica en su RSS (enlazadas desde su servidor, nunca copiadas ni guardadas
# aquí) con crédito al medio y enlace a la noticia original.
# Pon False si prefieres un periódico sin fotos de agencias/medios.
MOSTRAR_IMAGENES_NOTICIAS = True

LIMITES = {                 # nº máximo de noticias por bloque
    "portada_secundarias": 6,
    "espana": 12,
    "comunidades": 6,
    "internacional_mundo": 5,
    "internacional_region": 3,
    "politica": 8,
    "opinion": 4,
    "economia": 9,
    "mercados": 6,
    "deportes": 12,
    "buenas": 9,
}

# ======================================================================
#  FUENTES DE NOTICIAS
# ======================================================================
Feed = namedtuple("Feed", "seccion fuente url idioma maximo filtro tema pais region peso")


def F(seccion, fuente, url, idioma="es", maximo=6, filtro=None, tema=None,
      pais=None, region=None, peso=1.0):
    """seccion: espana | internacional | politica | economia | mercados | deportes | buenas
       filtro : None | 'politica' | 'mercados' | 'positivo'  (solo se quedan las noticias que encajan)
       pais   : 'ES' (medio/tema nacional, puede ir a portada) o 'INT'
       peso   : importancia relativa del feed (las portadas pesan más que las secciones)"""
    if pais is None:
        pais = "ES" if seccion in ("espana", "politica", "economia", "mercados", "deportes") and idioma == "es" else "INT"
    return Feed(seccion, fuente, url, idioma, maximo, filtro, tema, pais, region, peso)


EP = "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/section/"
CD = "https://feeds.elpais.com/mrss-s/pages/ep/site/cincodias.elpais.com/"
EM = "https://e00-elmundo.uecdn.es/elmundo/rss/"
MA = "https://e00-xlk-ue-marca.uecdn.es/rss/"
AS = "https://feeds.as.com/mrss-s/pages/as/site/as.com/"
BBC = "https://feeds.bbci.co.uk/"
GU = "https://www.theguardian.com/"
DW = "https://rss.dw.com/rdf/rss-sp-all"

FUENTES = [
    # ------------------------------------------------------------ ESPAÑA
    F("espana", "El País", EP + "espana/portada", maximo=8, tema="Actualidad"),
    F("espana", "El Mundo", EM + "espana.xml", maximo=6, tema="Actualidad"),
    F("espana", "RTVE", "https://www.rtve.es/api/noticias.rss", maximo=5, tema="Actualidad"),
    F("espana", "Europa Press", "https://www.europapress.es/rss/rss.aspx", maximo=4, tema="Actualidad", peso=.9),
    F("espana", "elDiario.es", "https://www.eldiario.es/rss/", maximo=4, tema="Actualidad", peso=.9),
    F("espana", "20minutos", "https://www.20minutos.es/rss/", maximo=3, tema="Actualidad", peso=.8),
    F("espana", "El País", EP + "sociedad/portada", maximo=4, tema="Sociedad", peso=.8),
    F("espana", "El País", EP + "educacion/portada", maximo=2, tema="Educación", peso=.7),
    F("espana", "El Mundo", EM + "salud.xml", maximo=3, tema="Sanidad", peso=.7),
    F("espana", "El País", EP + "ciencia/portada", maximo=3, tema="Ciencia", peso=.7),
    F("espana", "El País", EP + "cultura/portada", maximo=3, tema="Cultura", peso=.7),
    F("espana", "El Mundo", EM + "cultura.xml", maximo=2, tema="Cultura", peso=.7),
    F("espana", "El País", EP + "tecnologia/portada", maximo=3, tema="Tecnología", peso=.7),
    F("espana", "El País", EP + "clima-y-medio-ambiente/portada", maximo=3, tema="Medio ambiente", peso=.7),
    # Comunidades autónomas (medios regionales de referencia)
    F("espana", "La Vanguardia", "https://www.lavanguardia.com/rss/home.xml", maximo=3, tema="Comunidades", region="Cataluña", peso=.8),
    F("espana", "Heraldo de Aragón", "https://www.heraldo.es/rss/portada.xml", maximo=2, tema="Comunidades", region="Aragón", peso=.8),
    F("espana", "La Voz de Galicia", "https://www.lavozdegalicia.es/index.xml", maximo=2, tema="Comunidades", region="Galicia", peso=.8),
    F("espana", "El Correo", "https://www.elcorreo.com/rss/2.0/portada/", maximo=2, tema="Comunidades", region="País Vasco", peso=.8),
    F("espana", "Diario de Sevilla", "https://www.diariodesevilla.es/rss/", maximo=2, tema="Comunidades", region="Andalucía", peso=.8),
    F("espana", "Las Provincias", "https://www.lasprovincias.es/rss/2.0/portada/", maximo=2, tema="Comunidades", region="C. Valenciana", peso=.8),

    # ------------------------------------------------------ INTERNACIONAL
    F("internacional", "El País", EP + "internacional/portada", maximo=6, tema="Mundo", peso=1.0),
    F("internacional", "BBC Mundo", BBC + "mundo/rss.xml", maximo=5, tema="Mundo", peso=1.0),
    F("internacional", "DW", DW, maximo=4, tema="Mundo", peso=.9),
    F("internacional", "France 24", "https://www.france24.com/es/rss", maximo=3, tema="Mundo", peso=.9),
    F("internacional", "ONU Noticias", "https://news.un.org/feed/subscribe/es/news/all/rss.xml", maximo=3, tema="Mundo", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/rss.xml", "en", maximo=4, tema="Mundo", peso=1.0),
    F("internacional", "The Guardian", GU + "world/rss", "en", maximo=4, tema="Mundo", peso=1.0),
    F("internacional", "Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "en", maximo=3, tema="Mundo", region="Oriente Medio", peso=.8),
    F("internacional", "NPR", "https://feeds.npr.org/1004/rss.xml", "en", maximo=3, tema="Mundo", peso=.8),
    # Feeds por regiones
    F("internacional", "BBC News", BBC + "news/world/europe/rss.xml", "en", maximo=4, region="Europa", tema="Europa", peso=.8),
    F("internacional", "The Guardian", GU + "world/europe-news/rss", "en", maximo=4, region="Europa", tema="Europa", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/us_and_canada/rss.xml", "en", maximo=4, region="América", tema="América", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/latin_america/rss.xml", "en", maximo=3, region="América", tema="América", peso=.8),
    F("internacional", "The Guardian", GU + "world/americas/rss", "en", maximo=4, region="América", tema="América", peso=.8),
    F("internacional", "El País", EP + "america/portada", maximo=4, region="América", tema="América", peso=.9),
    F("internacional", "BBC News", BBC + "news/world/asia/rss.xml", "en", maximo=4, region="Asia", tema="Asia", peso=.8),
    F("internacional", "The Guardian", GU + "world/asia-pacific/rss", "en", maximo=4, region="Asia", tema="Asia", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/africa/rss.xml", "en", maximo=4, region="África", tema="África", peso=.8),
    F("internacional", "The Guardian", GU + "world/africa/rss", "en", maximo=4, region="África", tema="África", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/middle_east/rss.xml", "en", maximo=4, region="Oriente Medio", tema="Oriente Medio", peso=.8),
    F("internacional", "The Guardian", GU + "world/middleeast/rss", "en", maximo=4, region="Oriente Medio", tema="Oriente Medio", peso=.8),
    F("internacional", "BBC News", BBC + "news/world/australia/rss.xml", "en", maximo=3, region="Oceanía", tema="Oceanía", peso=.8),
    F("internacional", "The Guardian", GU + "australia-news/rss", "en", maximo=3, region="Oceanía", tema="Oceanía", peso=.8),

    # ------------------------------------------------------------ POLÍTICA
    F("politica", "El País", EP + "espana/portada", maximo=6, filtro="politica", tema="Política española", peso=.9),
    F("politica", "El Mundo", EM + "espana.xml", maximo=5, filtro="politica", tema="Política española", peso=.9),
    F("politica", "El Mundo", EM + "portada.xml", maximo=4, filtro="politica", tema="Política española", peso=.9),
    F("politica", "RTVE", "https://www.rtve.es/api/noticias.rss", maximo=3, filtro="politica", tema="Política española", peso=.9),
    F("politica", "Europa Press", "https://www.europapress.es/rss/rss.aspx", maximo=3, filtro="politica", tema="Política española", peso=.8),
    F("politica", "Parlamento Europeo", "https://www.europarl.europa.eu/rss/doc/top-stories/es.xml", maximo=3, tema="Unión Europea", pais="INT", peso=.8),
    F("politica", "El País", EP + "internacional/portada", maximo=3, filtro="politica", tema="Política internacional", pais="INT", peso=.8),
    F("politica", "BBC Mundo", BBC + "mundo/rss.xml", maximo=3, filtro="politica", tema="Política internacional", pais="INT", peso=.8),
    F("politica", "DW", DW, maximo=2, filtro="politica", tema="Política internacional", pais="INT", peso=.8),
    F("politica", "BBC News", BBC + "news/politics/rss.xml", "en", maximo=3, tema="Política internacional", pais="INT", peso=.8),
    F("politica", "The Guardian", GU + "politics/rss", "en", maximo=3, tema="Política internacional", pais="INT", peso=.8),
    # Opinión: se muestra aparte para distinguir hechos de opiniones
    F("politica", "El País", EP + "opinion/portada", maximo=4, tema="Opinión", peso=1.0),
    F("politica", "El Mundo", EM + "opinion.xml", maximo=3, tema="Opinión", peso=1.0),
    F("politica", "The Guardian", GU + "commentisfree/rss", "en", maximo=3, tema="Opinión", pais="INT", peso=1.0),

    # ------------------------------------------------------------ ECONOMÍA
    F("economia", "El País", EP + "economia/portada", maximo=6, tema="Economía", peso=1.0),
    F("economia", "Cinco Días", CD + "portada", maximo=5, tema="Economía", peso=1.0),
    F("economia", "El Mundo", EM + "economia.xml", maximo=4, tema="Economía", peso=.9),
    F("economia", "Expansión", "https://e00-expansion.uecdn.es/rss/portada.xml", maximo=4, tema="Economía", peso=.9),
    F("economia", "BBC News", BBC + "news/business/rss.xml", "en", maximo=3, tema="Economía internacional", pais="INT", peso=.9),
    F("economia", "The Guardian", GU + "uk/business/rss", "en", maximo=3, tema="Economía internacional", pais="INT", peso=.9),

    # ------------------------------------------------- MERCADOS (noticias)
    F("mercados", "Cinco Días", CD + "section/mercados-financieros/portada", maximo=4, tema="Mercados", peso=1.0),
    F("mercados", "Expansión", "https://e00-expansion.uecdn.es/rss/mercados.xml", maximo=4, tema="Mercados", peso=1.0),
    F("mercados", "El País", EP + "economia/portada", maximo=4, filtro="mercados", tema="Mercados", peso=.9),
    F("mercados", "Cinco Días", CD + "portada", maximo=4, filtro="mercados", tema="Mercados", peso=.9),
    F("mercados", "El Mundo", EM + "economia.xml", maximo=3, filtro="mercados", tema="Mercados", peso=.8),
    F("mercados", "BBC News", BBC + "news/business/rss.xml", "en", maximo=3, filtro="mercados", tema="Mercados", pais="INT", peso=.8),
    F("mercados", "The Guardian", GU + "business/stock-markets/rss", "en", maximo=3, tema="Mercados", pais="INT", peso=.8),

    # ------------------------------------------------------------ DEPORTES
    F("deportes", "Marca", MA + "portada.xml", maximo=6, tema="Deportes", peso=1.0),
    F("deportes", "Marca", MA + "futbol/primera-division.xml", maximo=4, tema="LaLiga", peso=.8),
    F("deportes", "Marca", MA + "futbol/champions-league.xml", maximo=3, tema="Champions League", peso=.8),
    F("deportes", "Marca", MA + "baloncesto.xml", maximo=3, tema="Baloncesto", peso=.8),
    F("deportes", "Marca", MA + "tenis.xml", maximo=3, tema="Tenis", peso=.8),
    F("deportes", "Marca", MA + "motor/formula1.xml", maximo=3, tema="Fórmula 1", peso=.8),
    F("deportes", "Marca", MA + "motor/motogp.xml", maximo=3, tema="MotoGP", peso=.8),
    F("deportes", "AS", AS + "portada", maximo=6, tema="Deportes", peso=1.0),
    F("deportes", "AS", AS + "section/futbol/portada", maximo=3, tema="Fútbol", peso=.8),
    F("deportes", "AS", AS + "section/baloncesto/portada", maximo=2, tema="Baloncesto", peso=.8),
    F("deportes", "AS", AS + "section/motor/portada", maximo=3, tema="Motor", peso=.8),
    F("deportes", "El País", EP + "deportes/portada", maximo=5, tema="Deportes", peso=1.0),
    F("deportes", "El Mundo", EM + "deportes.xml", maximo=4, tema="Deportes", peso=.9),
    F("deportes", "BBC Sport", BBC + "sport/football/rss.xml", "en", maximo=3, tema="Fútbol internacional", pais="INT", peso=.8),
    F("deportes", "BBC Sport", BBC + "sport/tennis/rss.xml", "en", maximo=2, tema="Tenis", pais="INT", peso=.7),
    F("deportes", "BBC Sport", BBC + "sport/formula1/rss.xml", "en", maximo=2, tema="Fórmula 1", pais="INT", peso=.7),
    F("deportes", "The Guardian", GU + "football/rss", "en", maximo=3, tema="Fútbol internacional", pais="INT", peso=.8),
    F("deportes", "The Guardian", GU + "sport/basketball/rss", "en", maximo=2, tema="Baloncesto", pais="INT", peso=.7),

    # ----------------------------------------------------- BUENAS NOTICIAS
    F("buenas", "Positive News", "https://www.positive.news/feed/", "en", maximo=5, tema="Periodismo constructivo", peso=1.0),
    F("buenas", "Good News Network", "https://www.goodnewsnetwork.org/feed/", "en", maximo=5, tema="Periodismo constructivo", peso=.9),
    F("buenas", "El País", EP + "ciencia/portada", maximo=4, filtro="positivo", tema="Ciencia y salud", peso=.9),
    F("buenas", "El País", EP + "clima-y-medio-ambiente/portada", maximo=4, filtro="positivo", tema="Medio ambiente", peso=.9),
    F("buenas", "El Mundo", EM + "ciencia.xml", maximo=3, filtro="positivo", tema="Ciencia y salud", peso=.8),
    F("buenas", "ONU Noticias", "https://news.un.org/feed/subscribe/es/news/all/rss.xml", maximo=3, filtro="positivo", tema="Ayuda humanitaria", pais="INT", peso=.8),
    F("buenas", "NASA", "https://www.nasa.gov/rss/dyn/breaking_news.rss", "en", maximo=2, tema="Ciencia y exploración", pais="INT", peso=.8),
    F("buenas", "The Guardian", GU + "environment/rss", "en", maximo=4, filtro="positivo", tema="Medio ambiente", pais="INT", peso=.7),
]

# ======================================================================
#  ÍNDICES BURSÁTILES   (símbolo Yahoo Finance, nombre, mercado, símbolo Stooq)
# ======================================================================
INDICES = [
    ("^IBEX", "IBEX 35", "España", "^ibex"),
    ("^GDAXI", "DAX", "Alemania", "^dax"),
    ("^FCHI", "CAC 40", "Francia", "^cac"),
    ("^FTSE", "FTSE 100", "Reino Unido", "^ukx"),
    ("^STOXX50E", "Euro Stoxx 50", "Zona euro", "^sx5e"),
    ("^GSPC", "S&P 500", "EE. UU.", "^spx"),
    ("^IXIC", "Nasdaq Composite", "EE. UU.", "^ndq"),
    ("^DJI", "Dow Jones", "EE. UU.", "^dji"),
    ("^N225", "Nikkei 225", "Japón", "^nkx"),
    ("^HSI", "Hang Seng", "Hong Kong", "^hsi"),
]
# Rango, intervalo de Yahoo, etiqueta del botón
RANGOS = [("1d", "5m", "1D"), ("5d", "30m", "5D"), ("1mo", "1d", "1M"),
          ("6mo", "1d", "6M"), ("1y", "1d", "1A")]
RANGO_BASE = "1M"          # el que se usa para calcular valor y variación diaria
PUNTOS_MAX = 110           # puntos por gráfico (se reduce la muestra)

# ======================================================================
#  HISTORIA ("Tal día como hoy")
# ======================================================================
WIKI_API = "https://es.wikipedia.org"
HISTORIA_POR_BLOQUE = 3

# ======================================================================
#  FECHAS
# ======================================================================
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# ======================================================================
#  SECCIONES DE LA PÁGINA (orden de aparición y pestañas)
# ======================================================================
NAVEGACION = [
    ("portada", "Portada"),
    ("espana", "España"),
    ("internacional", "Internacional"),
    ("politica", "Política"),
    ("economia", "Economía"),
    ("mercados", "Mercados"),
    ("deportes", "Deportes"),
    ("buenas-noticias", "Buenas noticias"),
    ("tal-dia-como-hoy", "Tal día como hoy"),
]

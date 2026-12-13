# -*- coding: utf-8 -*-
"""Construcción del HTML de EL HISPANO (una sola página de desplazamiento continuo)."""

import json

from . import config
from .noticias import ORDEN_REGIONES, elegir_destacada
from .historia import etiqueta_anio
from .utiles import esc, fecha_corta, fecha_larga, numero_es

# ----------------------------------------------------------------------
#  Piezas de noticias
# ----------------------------------------------------------------------


def hora(f):
    return f'<time datetime="{f.isoformat()}">{esc(fecha_corta(f))}</time>' if f else ""


def meta_nota(n, con_tema=True):
    partes = [f'<span class="medio">{esc(n.fuente)}</span>']
    if n.autor and n.autor.lower() not in ("redacción", "redaccion"):
        partes.append(f'<span class="autor">Por {esc(n.autor)}</span>')
    t = hora(n.fecha)
    if t:
        partes.append(t)
    if n.idioma != "es":
        partes.append('<span class="idioma" title="Noticia publicada en inglés">en inglés</span>')
    return '<div class="meta">' + '<span class="sep">·</span>'.join(partes) + "</div>"


def kicker(n):
    etiquetas = []
    if n.opinion:
        etiquetas.append('<span class="etiqueta opinion">Opinión</span>')
    elif n.tema:
        etiquetas.append(f'<span class="etiqueta">{esc(n.tema)}</span>')
    return f'<div class="kicker">{"".join(etiquetas)}</div>' if etiquetas else ""


def foto(n, hero=False):
    if not n.imagen:
        return ""
    src = n.imagen_hd if (hero and n.imagen_hd) else n.imagen
    respaldo = f' data-f="{esc(n.imagen)}"' if src != n.imagen else ""
    credito = f'<figcaption>Imagen: {esc(n.credito_imagen)}</figcaption>' if hero and n.credito_imagen else ""
    return (f'<figure class="foto"><a href="{esc(n.enlace)}" target="_blank" rel="noopener noreferrer" tabindex="-1" aria-hidden="true">'
            f'<img src="{esc(src)}"{respaldo} alt="" loading="{"eager" if hero else "lazy"}" decoding="async" '
            f'referrerpolicy="no-referrer" onerror="fallo(this)"></a>{credito}</figure>')


def tambien(n):
    if not n.tambien:
        return ""
    return f'<p class="tambien">También lo cuentan: {esc(", ".join(n.tambien[:4]))}</p>'


def tarjeta(n, nivel=3, resumen=True, clase=""):
    res = f'<p class="resumen">{esc(n.resumen)}</p>' if resumen and n.resumen else ""
    return (f'<article class="tarjeta {clase}{"" if n.imagen else " sin-foto"}">{foto(n)}'
            f'<div class="cuerpo">{kicker(n)}<h{nivel}><a href="{esc(n.enlace)}" target="_blank" rel="noopener noreferrer">'
            f'{esc(n.titulo)}</a></h{nivel}>{res}{meta_nota(n)}{tambien(n)}</div></article>')


def destacada(n, nivel=3, clase="hero"):
    res = f'<p class="resumen">{esc(n.resumen)}</p>' if n.resumen else ""
    return (f'<article class="{clase}{"" if n.imagen else " sin-foto"}">{foto(n, hero=True)}'
            f'<div class="cuerpo">{kicker(n)}<h{nivel}><a href="{esc(n.enlace)}" target="_blank" rel="noopener noreferrer">'
            f'{esc(n.titulo)}</a></h{nivel}>{res}{meta_nota(n)}{tambien(n)}</div></article>')


def lateral(n):
    return (f'<article class="lateral{"" if n.imagen else " sin-foto"}">{foto(n)}<div class="cuerpo">{kicker(n)}'
            f'<h3><a href="{esc(n.enlace)}" target="_blank" rel="noopener noreferrer">{esc(n.titulo)}</a></h3>'
            f'{meta_nota(n)}</div></article>')


def cuadricula(notas, nivel=3, clase=""):
    if not notas:
        return ""
    return f'<div class="cuadricula {clase}">' + "".join(tarjeta(n, nivel) for n in notas) + "</div>"


def bloque_destacada_y_rejilla(notas, vacio="No hay noticias disponibles en este momento."):
    if not notas:
        return f'<p class="vacio">{esc(vacio)}</p>'
    d = elegir_destacada(notas)
    resto = [n for n in notas if n is not d]
    return destacada(d) + cuadricula(resto)


def seccion(id_, titulo, sub, cuerpo, extra_clase=""):
    return (f'<section id="{id_}" class="seccion {extra_clase}" aria-labelledby="t-{id_}">'
            f'<header class="sec-cab"><h2 id="t-{id_}">{esc(titulo)}</h2>'
            f'{f"<p class=sec-sub>{sub}</p>" if sub else ""}</header>{cuerpo}</section>')


def subtitulo(texto):
    return f'<h3 class="subseccion"><span>{esc(texto)}</span></h3>'


# ----------------------------------------------------------------------
#  Secciones
# ----------------------------------------------------------------------
def s_portada(notas):
    if not notas:
        cuerpo = '<p class="vacio">No se han podido descargar las noticias en este momento. Inténtalo de nuevo en unos minutos.</p>'
        return seccion("portada", "Lo más destacado de España", "", cuerpo, "portada")
    d = elegir_destacada(notas)
    resto = [n for n in notas if n is not d]
    laterales, fila = resto[:3], resto[3:]
    cuerpo = ('<div class="portada-grid">'
              f'<div class="portada-principal">{destacada(d, 2, "hero hero-grande")}</div>'
              f'<div class="portada-laterales">{"".join(lateral(n) for n in laterales)}</div></div>'
              + cuadricula(fila))
    return seccion("portada", "Lo más destacado de España",
                   "Seleccionadas por su importancia informativa y por cuántos medios las cuentan.", cuerpo, "portada")


def s_espana(d):
    cuerpo = bloque_destacada_y_rejilla(d["espana"])
    if d["comunidades"]:
        cuerpo += subtitulo("Desde las comunidades autónomas") + cuadricula(d["comunidades"], 3, "compacta")
    return seccion("espana", "España",
                   "Actualidad nacional, sociedad, sucesos, educación, sanidad, ciencia, cultura, tecnología y medio ambiente.",
                   cuerpo)


def s_internacional(d):
    inter = d["internacional"]
    cuerpo = bloque_destacada_y_rejilla(inter["mundo"], "No hay noticias internacionales disponibles en este momento.")
    for region in ORDEN_REGIONES:
        notas = inter["regiones"].get(region) or []
        if notas:
            cuerpo += subtitulo(region) + cuadricula(notas, 3, "compacta")
    return seccion("internacional", "Internacional",
                   "Política, conflictos, diplomacia, economía, ciencia y sociedad en cinco continentes y Oriente Medio.", cuerpo)


def s_politica(d):
    cuerpo = ('<p class="aviso-seccion"><strong>Información:</strong> hechos y decisiones políticas. '
              'Los artículos de opinión van aparte, en su propio bloque.</p>')
    cuerpo += bloque_destacada_y_rejilla(d["politica"], "No hay noticias políticas disponibles en este momento.")
    if d["opinion"]:
        cuerpo += subtitulo("Opinión y análisis")
        cuerpo += ('<p class="aviso-seccion opinion"><strong>Atención:</strong> estos textos expresan el punto de vista '
                   'de sus autores y no son información objetiva.</p>')
        cuerpo += cuadricula(d["opinion"], 3, "compacta opinion")
    return seccion("politica", "Política",
                   "Gobierno y oposición, Congreso y Senado, elecciones, política autonómica, Unión Europea y relaciones internacionales.",
                   cuerpo)


def s_economia(d):
    return seccion("economia", "Economía",
                   "Economía española e internacional, empresas, empleo, inflación, vivienda, comercio y energía.",
                   bloque_destacada_y_rejilla(d["economia"], "No hay noticias económicas disponibles en este momento."))


def _badge(cambio, pct):
    if cambio is None or pct is None:
        return '<span class="var neutro">sin variación disponible</span>'
    clase, flecha = ("sube", "▲") if cambio >= 0 else ("baja", "▼")
    signo = "+" if cambio >= 0 else "−"
    return (f'<span class="var {clase}"><span aria-hidden="true">{flecha}</span> {signo}{numero_es(abs(cambio))} '
            f'({signo}{numero_es(abs(pct))} %)</span>')


def s_mercados(d, indices, ahora):
    notas = d["mercados"]
    if indices:
        items = []
        for i, ind in enumerate(indices):
            items.append(
                f'<li><button type="button" class="indice" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">'
                f'<span class="ind-nombre">{esc(ind["nombre"])}<small>{esc(ind["mercado"])}</small></span>'
                f'<span class="ind-valor">{numero_es(ind["valor"])}</span>{_badge(ind["cambio"], ind["pct"])}'
                f'<span class="ind-hora">{esc(ind["actualizado_txt"])}</span></button></li>')
        fuentes = ", ".join(sorted({i["origen"] for i in indices}))
        antiguos = any(i["antiguo"] for i in indices)
        aviso = (f'<p class="aviso-datos"><strong>Datos con posible retraso</strong> (habitualmente 15 minutos o más, '
                 f'según el mercado). Fuente: {esc(fuentes)}. Horas en horario de Madrid. '
                 f'{"Algunos índices muestran el último dato disponible, no el de hoy. " if antiguos else ""}'
                 f'Información con fines meramente informativos: no constituye asesoramiento ni recomendación de inversión.</p>')
        datos_js = json.dumps([{k: ind[k] for k in ("nombre", "mercado", "valor", "cambio", "pct", "actualizado_txt", "rangos", "origen")}
                               for ind in indices], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        cuerpo = (aviso + '<div class="mercados-grid"><ul class="indices" role="list">' + "".join(items) + "</ul>"
                  '<div class="grafico-panel" aria-live="polite">'
                  '<div class="grafico-cab"><div><h3 id="g-nombre"></h3><p class="g-sub" id="g-sub"></p></div>'
                  '<div class="g-cifras"><span id="g-valor"></span><span id="g-var"></span></div></div>'
                  '<div class="rangos" role="group" aria-label="Intervalo del gráfico" id="g-rangos"></div>'
                  '<div class="grafico" id="g-grafico" role="img" aria-label="Gráfico de evolución del índice seleccionado"></div>'
                  '<p class="g-pie" id="g-pie"></p></div></div>'
                  f'<noscript><p class="vacio">Activa JavaScript para ver los gráficos de evolución.</p></noscript>'
                  f'<script type="application/json" id="datos-mercados">{datos_js}</script>')
    else:
        cuerpo = ('<p class="vacio">Los datos bursátiles no están disponibles ahora mismo porque la fuente no ha respondido. '
                  'No se muestran cifras simuladas: se recuperarán en la próxima actualización.</p>')
    if notas:
        cuerpo += subtitulo("Noticias de mercados y finanzas") + cuadricula(notas, 3, "compacta")
    return seccion("mercados", "Mercados y bolsa",
                   "IBEX 35, DAX, CAC 40, FTSE 100, S&amp;P 500, Nasdaq, Dow Jones y otros índices.", cuerpo)


def s_deportes(d):
    return seccion("deportes", "Deportes",
                   "Fútbol, LaLiga, Champions League, selecciones, baloncesto, tenis, Fórmula 1, MotoGP y más.",
                   bloque_destacada_y_rejilla(d["deportes"], "No hay noticias deportivas disponibles en este momento."))


def s_buenas(d):
    aviso = ('<p class="aviso-seccion">Selección automática de noticias positivas publicadas por medios e instituciones '
             'reconocidos. Cada una enlaza con su fuente original para que puedas contrastarla.</p>')
    return seccion("buenas-noticias", "Buenas noticias",
                   "Ciencia, medioambiente, innovación, ayuda humanitaria y proyectos que mejoran la vida de las personas.",
                   aviso + bloque_destacada_y_rejilla(d["buenas"], "Hoy no se han encontrado buenas noticias nuevas."))


# ----------------------------------------------------------------------
#  Tal día como hoy
# ----------------------------------------------------------------------
def _parrafos(texto):
    partes = [p.strip() for p in (texto or "").split("\n") if p.strip()]
    return "".join(f"<p>{esc(p)}</p>" for p in partes)


def ficha_historica(e, fecha):
    img = e.get("imagen")
    figura = ""
    if img:
        pie = esc(img.get("credito", ""))
        enlace = img.get("pagina")
        pie_html = f'<a href="{esc(enlace)}" target="_blank" rel="noopener noreferrer">{pie}</a>' if enlace else pie
        figura = (f'<figure class="hist-foto"><img src="{esc(img["url"])}" alt="" loading="lazy" decoding="async" '
                  f'referrerpolicy="no-referrer" onerror="fallo(this)"><figcaption>{pie_html}</figcaption></figure>')
    partes = []
    if e.get("lugar"):
        partes.append(f'<p class="hist-lugar"><strong>Lugar:</strong> {esc(e["lugar"])}</p>')
    if e.get("resumen_dia"):
        partes.append(f'<p class="hist-dek">{esc(e["resumen_dia"])}</p>')
    if e.get("contexto"):
        partes.append(f'<h5>Contexto histórico</h5><p>{esc(e["contexto"])}</p>')
    if e.get("relato"):
        partes.append(f'<h5>{"Lo que ocurrió" if e.get("origen") == "curada" else "Relato"}</h5>{_parrafos(e["relato"])}')
    if e.get("importancia"):
        partes.append(f'<h5>Importancia histórica</h5><p>{esc(e["importancia"])}</p>')
    fuente = e.get("fuente") or {}
    pie_f = []
    if fuente.get("nombre"):
        pie_f.append(f'Fuente: <a href="{esc(fuente.get("url", "#"))}" target="_blank" rel="noopener noreferrer">{esc(fuente["nombre"])}</a>')
    if e.get("origen") == "curada" and e.get("wiki"):
        url = "https://es.wikipedia.org/wiki/" + e["wiki"].replace(" ", "_")
        pie_f.append(f'Para ampliar: <a href="{esc(url)}" target="_blank" rel="noopener noreferrer">Wikipedia</a>')
    if e.get("origen") == "wikipedia":
        pie_f.append('Texto de Wikipedia, bajo licencia <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" '
                     'target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>')
    etiqueta_origen = "Ficha editorial" if e.get("origen") == "curada" else "Wikipedia"
    return (f'<article class="hist"><div class="hist-anio"><span class="anio">{esc(etiqueta_anio(e["anio"]))}</span>'
            f'<span class="dia">{fecha.day} de {config.MESES[fecha.month - 1]}</span>'
            f'<span class="hist-origen">{etiqueta_origen}</span></div>'
            f'<div class="hist-cuerpo"><h4>{esc(e["titulo"])}</h4>{figura}{"".join(partes)}'
            f'<p class="hist-fuente">{" · ".join(pie_f)}</p></div></article>')


def s_historia(h, fecha):
    bloques = ""
    for clave, titulo in (("espana", "Historia de España"), ("mundo", "Historia del mundo")):
        fichas = h.get(clave) or []
        cont = "".join(ficha_historica(e, fecha) for e in fichas) if fichas else (
            '<p class="vacio">Hoy no hay una ficha verificada para este bloque y no se ha podido consultar la fuente '
            'histórica en línea. Volverá a intentarse en la próxima actualización.</p>')
        bloques += f'<div class="hist-bloque">{subtitulo(titulo)}{cont}</div>'
    nota = ('<p class="aviso-seccion">Las fechas anteriores a 1582 se citan según el calendario juliano, como es habitual '
            'en historiografía. Las fichas editoriales se han contrastado con fuentes de referencia; '
            'cuando la fuente es Wikipedia, se indica en cada entrada. Las imágenes solo se muestran si tienen licencia libre.</p>')
    return seccion("tal-dia-como-hoy", "Tal día como hoy",
                   f"Acontecimientos ocurridos un {fecha.day} de {config.MESES[fecha.month - 1]}.", bloques + nota)


# ----------------------------------------------------------------------
#  Página completa
# ----------------------------------------------------------------------
INSTALAR = """
<details class="instalar" id="instalar">
<summary>Instalar EL HISPANO como aplicación</summary>
<div class="instalar-cuerpo">
<p>EL HISPANO es una <strong>aplicación web progresiva (PWA)</strong>: se instala desde el navegador, sin tiendas de aplicaciones, y se abre en su propia ventana con su icono. No es una aplicación nativa de Google Play ni de la App Store.</p>
<dl>
<dt>Android (Chrome)</dt><dd>Abre la web, pulsa el menú ⋮ y elige «Instalar aplicación» o «Añadir a pantalla de inicio».</dd>
<dt>iPhone y iPad (Safari)</dt><dd>Abre la web en Safari, pulsa Compartir y elige «Añadir a pantalla de inicio».</dd>
<dt>Windows (Chrome o Edge)</dt><dd>Pulsa el icono de instalar en la barra de direcciones, o menú ⋮ → «Instalar EL HISPANO».</dd>
<dt>Mac (Chrome, Edge o Safari)</dt><dd>En Chrome o Edge, usa el icono de instalar en la barra de direcciones. En Safari (macOS Sonoma o posterior): Archivo → «Añadir al Dock».</dd>
</dl>
</div>
</details>
"""


def construir_pagina(datos, indices, historia, fuentes, ahora, build, dia=None):
    fecha = fecha_larga(ahora)
    dia_anio = ahora.timetuple().tm_yday
    nav = "".join(f'<a href="#{id_}" data-sec="{id_}">{esc(nombre)}</a>' for id_, nombre in config.NAVEGACION)
    cuerpo = "\n".join([
        s_portada(datos["portada"]), s_espana(datos), s_internacional(datos), s_politica(datos),
        s_economia(datos), s_mercados(datos, indices, ahora), s_deportes(datos), s_buenas(datos),
        s_historia(historia, dia or ahora)])
    lista_fuentes = esc(", ".join(fuentes)) if fuentes else "sin datos en esta edición"
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(config.NOMBRE)} · {esc(fecha)}</title>
<meta name="description" content="{esc(config.NOMBRE)}: {esc(config.LEMA)}. Noticias de España y del mundo, mercados, deportes, buenas noticias y la historia de cada día.">
<meta name="theme-color" content="{config.COLOR_TEMA}">
<meta name="color-scheme" content="light">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/favicon.ico" sizes="any">
<link rel="icon" href="icons/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{esc(config.NOMBRE_APP)}">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="stylesheet" href="estilo.css?v={build}">
<script>function fallo(i){{var f=i.getAttribute('data-f');if(f){{i.removeAttribute('data-f');i.src=f;}}else{{var c=i.closest('figure'),a=i.closest('article');if(c)c.remove();if(a)a.classList.add('sin-foto');}}}}</script>
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera" id="inicio">
<div class="barra-fecha"><div class="contenedor barra-fecha-in">
<span>{esc(fecha)}</span><span>Edición n.º {dia_anio}</span><span>Actualizado a las {ahora:%H:%M} (hora de Madrid)</span>
</div></div>
<div class="contenedor marca">
<a class="marca-enlace" href="#portada" aria-label="{esc(config.NOMBRE)}, ir a la portada">
<img class="logo" src="img/logo-el-hispano-420.png" srcset="img/logo-el-hispano-420.png 1x, img/logo-el-hispano-840.png 2x" width="420" height="203" alt="Logotipo de {esc(config.NOMBRE)}: letras EH sobre la silueta de la península ibérica">
<span class="nombre">{esc(config.NOMBRE)}</span></a>
<p class="lema">{esc(config.LEMA)}</p>
</div>
</header>
<nav class="navegacion" id="navegacion" aria-label="Secciones del periódico">
<div class="contenedor nav-in">
<a class="nav-logo" href="#inicio" aria-label="Volver arriba"><img src="img/logo-el-hispano-420.png" alt="" width="54" height="26"></a>
<div class="nav-pestanas" id="nav-pestanas">{nav}</div>
<button type="button" class="btn-instalar" id="btn-instalar" hidden>Instalar app</button>
</div>
</nav>
<main id="contenido" class="contenedor">
{cuerpo}
</main>
<footer class="pie">
<div class="contenedor">
{INSTALAR}
<p><strong>{esc(config.NOMBRE)}</strong> es un agregador automático: muestra titulares y breves extractos publicados por los medios, con enlace a cada noticia original, donde puedes leerla completa. Los titulares, resúmenes e imágenes pertenecen a sus medios de origen.</p>
<p>Medios en esta edición: {lista_fuentes}.</p>
<p>«Tal día como hoy»: fichas editoriales propias y artículos de <a href="https://es.wikipedia.org" target="_blank" rel="noopener noreferrer">Wikipedia</a> (licencia CC BY-SA 4.0). Datos bursátiles de Yahoo Finance/Stooq con posible retraso, solo informativos.</p>
<p class="pie-peq">Generada automáticamente el {esc(fecha)} a las {ahora:%H:%M} (hora de Madrid) · versión {esc(build)}</p>
</div>
</footer>
<script src="hispano.js?v={build}" defer></script>
</body>
</html>
"""

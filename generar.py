#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EL HISPANO - generador del periódico digital.

Uso (doble clic o desde la terminal):
    python generar.py                 genera la carpeta site/ y abre el periódico
    python generar.py --no-abrir      sin abrir el navegador (lo usa GitHub Actions)
    python generar.py --salida DIR    carpeta de salida (por defecto: site)
    python generar.py --comprobar     solo comprueba qué fuentes responden
    python generar.py --sin-red       no descarga nada (solo secciones que no necesitan Internet)
    python generar.py --fecha 2026-12-25   fecha para «Tal día como hoy» (pruebas)

Solo usa la biblioteca estándar de Python 3.8+. No hay que instalar nada.
"""

import argparse
import os
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path
from datetime import datetime, timezone

from hispano import config, historia, mercados, noticias, render
from hispano.utiles import a_madrid, ahora_madrid, descargar

RAIZ = config.RAIZ
APP = RAIZ / "app"
ARCHIVOS_APP = ["estilo.css", "hispano.js", "manifest.webmanifest"]


def _sin_red(url, *a, **k):
    raise OSError("modo --sin-red")


def generar(descargador=descargar, en_red=True, fecha=None, verbose=True):
    """Devuelve (datos de noticias, índices, historia, ahora, estado de fuentes)."""
    ahora_utc = datetime.now(timezone.utc)
    ahora = a_madrid(ahora_utc)
    dia = fecha or ahora

    estado = {}
    if en_red:
        if verbose:
            print("Descargando las noticias de hoy...")
        cache, estado = noticias.cargar_todos(config.FUENTES, descargador, verbose)
    else:
        cache = {}
    todas = noticias.recolectar(cache, config.FUENTES, ahora_utc)
    datos = noticias.seleccionar_todo(todas, ahora_utc)

    indices = []
    if en_red:
        if verbose:
            print("Descargando datos bursátiles...")
        indices = mercados.cargar_mercados(descargador, verbose, ahora_utc)

    if verbose:
        print("Preparando «Tal día como hoy»...")
    hist = historia.construir(dia, descargador, en_red=en_red)
    return datos, indices, hist, ahora, dia, estado


def escribir_sitio(salida, datos, indices, hist, ahora, dia):
    salida.mkdir(parents=True, exist_ok=True)
    build = f"{ahora:%Y%m%d%H%M}"
    pagina = render.construir_pagina(datos, indices, hist, noticias.fuentes_usadas(datos), ahora, build, dia)
    (salida / "index.html").write_text(pagina, encoding="utf-8")
    for nombre in ARCHIVOS_APP:
        shutil.copy2(APP / nombre, salida / nombre)
    sw = (APP / "service-worker.js").read_text(encoding="utf-8").replace("{{BUILD}}", build)
    (salida / "service-worker.js").write_text(sw, encoding="utf-8")
    for carpeta in ("icons", "img"):
        destino = salida / carpeta
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(APP / carpeta, destino, ignore=shutil.ignore_patterns("logo-original.png"))
    (salida / ".nojekyll").write_text("", encoding="utf-8")
    return salida / "index.html"


def buscar_chrome():
    candidatas = []
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
        base = os.environ.get(variable)
        if base:
            candidatas.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
    for ruta in candidatas:
        if os.path.isfile(ruta):
            return ruta
    for nombre in ("google-chrome", "google-chrome-stable", "chrome"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return None


def abrir_navegador(direccion):
    chrome = buscar_chrome()
    if chrome:
        try:
            subprocess.Popen([chrome, direccion])
            return
        except OSError:
            pass
    webbrowser.open(direccion)


def avisar(mensaje):
    if sys.stdin is not None and sys.stdout is not None:
        print("\n" + mensaje)
        try:
            input("Pulsa Enter para salir...")
        except EOFError:
            pass
        return
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, mensaje, config.NOMBRE, 0x10)
    except Exception:  # noqa: BLE001
        pass


def main(argv=None):
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="Genera el periódico EL HISPANO")
    ap.add_argument("--salida", default=str(RAIZ / "site"))
    ap.add_argument("--no-abrir", action="store_true")
    ap.add_argument("--sin-red", action="store_true")
    ap.add_argument("--comprobar", action="store_true")
    ap.add_argument("--fecha", help="AAAA-MM-DD (solo para probar «Tal día como hoy»)")
    args = ap.parse_args(argv)

    if args.comprobar:
        noticias.cargar_todos(config.FUENTES)
        mercados.cargar_mercados()
        return 0

    fecha = None
    if args.fecha:
        fecha = datetime.strptime(args.fecha, "%Y-%m-%d")
    en_red = not args.sin_red
    datos, indices, hist, ahora, dia, _ = generar(en_red=en_red, fecha=fecha)
    total = noticias.contar(datos)
    if total == 0 and en_red:
        # No se publica una página vacía: en GitHub Actions esto evita sustituir
        # la última edición buena por una sin noticias.
        avisar("No se ha podido descargar ninguna noticia. Revisa tu conexión a Internet.")
        return 1
    destino = escribir_sitio(Path(args.salida), datos, indices, hist, ahora, dia)
    print(f"\nListo: {total} noticias, {len(indices)} índices bursátiles, "
          f"{len(hist['espana']) + len(hist['mundo'])} fichas históricas.\nGenerado en: {destino}")
    if os.environ.get("GITHUB_ACTIONS") != "true" and not args.no_abrir:
        abrir_navegador(destino.resolve().as_uri())
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # noqa: BLE001
        avisar(f"Ha ocurrido un error: {type(error).__name__}: {error}")
        sys.exit(1)

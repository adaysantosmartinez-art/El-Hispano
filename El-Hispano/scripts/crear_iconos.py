#!/usr/bin/env python3
"""Genera los iconos de la PWA a partir del logo original (app/img/logo-original.png).

El logo NO se redibuja ni se deforma: solo se recorta el margen blanco, se
reescala proporcionalmente y se centra sobre un lienzo cuadrado blanco.
Necesita Pillow (solo para este script; el generador del periódico no lo usa):
    pip install pillow
"""
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "app" / "img" / "logo-original.png"
ICONOS = RAIZ / "app" / "icons"
IMG = RAIZ / "app" / "img"
BLANCO = (255, 255, 255)


def recortar(im, umbral=235, margen=0):
    """Recorta el margen blanco exterior sin tocar un solo píxel del dibujo."""
    gris = im.convert("L").point(lambda v: 255 if v < umbral else 0)
    caja = gris.getbbox()
    izq, arr, der, aba = caja
    return im.crop((max(izq - margen, 0), max(arr - margen, 0),
                    min(der + margen, im.width), min(aba + margen, im.height)))


def icono(logo, lado, ocupa):
    """Lienzo cuadrado blanco con el logo centrado ocupando `ocupa` del ancho."""
    ancho = round(lado * ocupa)
    alto = round(logo.height * ancho / logo.width)
    pieza = logo.resize((ancho, alto), Image.LANCZOS)
    lienzo = Image.new("RGB", (lado, lado), BLANCO)
    lienzo.paste(pieza, ((lado - ancho) // 2, (lado - alto) // 2))
    return lienzo


def main():
    ICONOS.mkdir(parents=True, exist_ok=True)
    logo = recortar(Image.open(ORIGEN).convert("RGB"))
    print("Logo recortado:", logo.size)

    # Para la cabecera de la web (proporción original, 2 tamaños)
    for ancho in (420, 840):
        a = round(logo.height * ancho / logo.width)
        logo.resize((ancho, a), Image.LANCZOS).save(IMG / f"logo-el-hispano-{ancho}.png", optimize=True)

    icono(logo, 192, 0.82).save(ICONOS / "icon-192.png", optimize=True)
    icono(logo, 512, 0.82).save(ICONOS / "icon-512.png", optimize=True)
    # Maskable: el logo debe caber en la «zona segura» (círculo del 80 %)
    icono(logo, 512, 0.58).save(ICONOS / "icon-maskable-512.png", optimize=True)
    icono(logo, 180, 0.86).save(ICONOS / "apple-touch-icon.png", optimize=True)
    icono(logo, 32, 0.94).save(ICONOS / "favicon-32.png", optimize=True)
    icono(logo, 256, 0.94).save(ICONOS / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Iconos generados en", ICONOS)


if __name__ == "__main__":
    main()

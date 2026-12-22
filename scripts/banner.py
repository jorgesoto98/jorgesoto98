"""Genera los banners del perfil. Uso (en macOS): python3 scripts/banner.py

Los textos se guardan como trazos de Avenir para que se vean igual en cualquier equipo.
"""
import re
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection

FUENTES = {f["name"].getDebugName(4): f for f in TTCollection("/System/Library/Fonts/Avenir.ttc").fonts}
SALIDA = Path(__file__).resolve().parent.parent / "assets"
AZUL = "#003462"

NOMBRE = "Jorge Soto"
TEXTOS = {"es": "Consultoría y desarrollo de software", "en": "Software consulting & development"}

# Logo oficial en blanco, de 1200 x 491.
LOGO = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", (Path(__file__).parent / "logo-is-del-norte.svg").read_text(), flags=re.S)

# Cada logo se dibuja en una caja de 24 x 24.
PRODUCTOS = [
    ("#1a5a75", '<path fill="#fff" d="M3 3H15V9H21V21H12V12H3ZM3 15H9V21H3Z"/>'),
    ("#34d399", '<g fill="none" stroke="#0b1220" stroke-width="2" stroke-linecap="round">'
                '<circle cx="6" cy="19" r="3"/><circle cx="18" cy="5" r="3"/>'
                '<path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/></g>'),
    ("#2f73d6", '<path fill="#fff" d="M5 3h7a9 9 0 0 1 0 18H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/>'
                '<g fill="#2f73d6"><rect x="6.2" y="7.3" width="4.1" height="4.1" rx=".9"/>'
                '<rect x="6.2" y="12.6" width="4.1" height="4.1" rx=".9"/>'
                '<rect x="11.5" y="12.6" width="4.1" height="4.1" rx=".9"/></g>'
                '<rect x="11.5" y="7.3" width="4.1" height="4.1" rx=".9" fill="#f7b84d"/>'),
    ("#e8eef5", '<path fill="#013462" d="M21 18v1c0 1.1-.9 2-2 2H5c-1.11 0-2-.9-2-2V5c0-1.1.89-2 2-2h14c1.1 0 2 .9 2 2v1h-9'
                'c-1.11 0-2 .9-2 2v8c0 1.1.89 2 2 2h9zm-9-2h10V8H12v8zm4-2.5c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 '
                '1.5.67 1.5 1.5-.67 1.5-1.5 1.5z"/>'),
]


def texto(cadena, x, y, cuerpo, color, fuente, espacio=0.0):
    f = FUENTES[fuente]
    glifos, mapa, escala = f.getGlyphSet(), f.getBestCmap(), cuerpo / f["head"].unitsPerEm
    trazo = SVGPathPen(glifos, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for letra in cadena:
        g = glifos[mapa[ord(letra)]]
        g.draw(TransformPen(trazo, Transform(escala, 0, 0, -escala, x, y)))
        x += g.width * escala + espacio
    return f'<path fill="{color}" d="{trazo.getCommands()}"/>'


def largo(cadena, cuerpo, fuente):
    f = FUENTES[fuente]
    mapa = f.getBestCmap()
    return sum(f["hmtx"][mapa[ord(letra)]][0] for letra in cadena) * cuerpo / f["head"].unitsPerEm


def mosaico(i, x, y, lado):
    fondo, logo = PRODUCTOS[i]
    k = lado * 0.5 / 18
    d = lado / 2 - 12 * k
    return (f'<rect x="{x}" y="{y}" width="{lado}" height="{lado}" fill="{fondo}"/>'
            f'<g transform="translate({x + d:.2f} {y + d:.2f}) scale({k:.4f})">{logo}</g>')


def logo(x, y, alto):
    return f'<g transform="translate({x} {y}) scale({alto / 491:.4f})">{LOGO}</g>'


def svg(ancho, alto, idioma, cuerpo):
    etiqueta = f"{NOMBRE}. {TEXTOS[idioma]}. IS del Norte".replace("&", "&amp;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" '
            f'role="img" aria-label="{etiqueta}">'
            f'<clipPath id="c"><rect width="{ancho}" height="{alto}" rx="16"/></clipPath>'
            f'<g clip-path="url(#c)"><rect width="{ancho}" height="{alto}" fill="{AZUL}"/>{cuerpo}</g></svg>\n')


for idioma, linea in TEXTOS.items():
    x = 64 + largo(linea, 27, "Avenir Medium") + 36
    ancho = [texto(NOMBRE, 64, 147, 54, "#fff", "Avenir Heavy", -0.6),
             texto(linea, 65, 193, 27, "#b9cfe4", "Avenir Medium"),
             f'<rect x="{x:.0f}" y="110" width="2" height="82" fill="#fff" fill-opacity=".3"/>',
             logo(round(x) + 38, 110, 82)]
    ancho += [mosaico(i, 900 + 150 * (i % 2), 150 * (i // 2), 150) for i in range(4)]
    (SALIDA / f"banner-{idioma}.svg").write_text(svg(1200, 300, idioma, "".join(ancho)))

    movil = [texto(NOMBRE, 40, 82, 46, "#fff", "Avenir Heavy", -0.5),
             texto(linea, 41, 121, 26, "#b9cfe4", "Avenir Medium"),
             logo(41, 150, 62)]
    movil += [mosaico(i, 160 * i, 252, 160) for i in range(4)]
    (SALIDA / f"banner-{idioma}-mobile.svg").write_text(svg(640, 412, idioma, "".join(movil)))

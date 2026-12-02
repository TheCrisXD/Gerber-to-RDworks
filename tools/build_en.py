#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera en/index.html (versión en inglés) a partir de index.html (versión en español).

    python3 tools/build_en.py

- Copia desde index.html el bloque <style>, el motor Python (<script id="py-src">) y el
  JavaScript de la interfaz, para que ambas versiones usen SIEMPRE el mismo convertidor.
- El <head> SEO y el HTML visible en inglés viven en tools/en_template.html.
- Los textos del JavaScript se traducen con la tabla JS_EN. Si cambias un texto en
  index.html y ya no coincide, el script se detiene y avisa (así no queda nada a medias).

Ejecuta este script cada vez que modifiques index.html y sube también en/index.html.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ES = RAIZ / "index.html"
PLANTILLA = RAIZ / "tools" / "en_template.html"
SALIDA = RAIZ / "en" / "index.html"

# (texto en español exacto, traducción, ¿reemplazar todas las apariciones?)
JS_EN = [
    ('"Cargando Python (WebAssembly)…"', '"Loading Python (WebAssembly)…"', False),
    ('"Cargando NumPy, Shapely y Pillow…"', '"Loading NumPy, Shapely and Pillow…"', False),
    ('"Preparando el convertidor…"', '"Preparing the converter…"', False),
    ('"Tu navegador no permite ejecutar el motor (Web Workers de módulo). Prueba con Chrome, Edge, Firefox o Safari actualizados."',
     '"Your browser cannot run the engine (module Web Workers). Try an up-to-date Chrome, Edge, Firefox or Safari."', False),
    ('"Listo. Sube tus archivos y pulsa «Convertir»."', '"Ready. Upload your files and press “Convert”."', False),
    ('textContent = "Convertir"', 'textContent = "Convert"', True),
    ('"Error al cargar el motor: "', '"Failed to load the engine: "', False),
    ('"revisa tu conexión a internet y recarga la página."', '"check your internet connection and reload the page."', False),
    ('q.textContent = "quitar"', 'q.textContent = "remove"', False),
    ('"Sube el ZIP de ARES o, como mínimo, el Gerber de cobre."', '"Upload the Gerber ZIP or, at least, the copper Gerber file."', False),
    ('"Elige al menos un formato de salida (PNG, DXF, PLT o SVG)."', '"Choose at least one output format (PNG, DXF, PLT or SVG)."', False),
    ('"Convirtiendo…"', '"Converting…"', True),
    ('"No se pudo convertir."', '"Conversion failed."', False),
    ('"Registro detallado"', '"Detailed log"', False),
    ('mk("summary", "", "Registro")', 'mk("summary", "", "Log")', False),
    ('"Listo: conversión terminada."', '"Done: conversion finished."', False),
    ('mk("b", "", "Avisos")', 'mk("b", "", "Warnings")', False),
    ('"Tamaño real del trabajo: "', '"Real job size: "', False),
    ('" mm — escribe esta medida en tu software láser."', '" mm — enter this size in your laser software."', False),
    ('"Vista previa: contornos rojos de corte"', '"Preview: red cut outlines"', True),
    ('"Vista previa: los contornos rojos son lo que se corta (modo Cut)."', '"Preview: the red outlines are what gets cut (Cut mode)."', False),
    ('"Vista previa: negro = lo que graba el láser"', '"Preview: black = what the laser engraves"', False),
    ('"Trabajo 1: negro = lo que graba el láser (Scan), blanco = lo que se queda."',
     '"Job 1: black = what the laser engraves (Scan), white = what stays."', False),
    ('"Trabajo 2: los contornos rojos son lo que se corta (modo Cut), en la misma posición que el trabajo 1."',
     '"Job 2: the red outlines are what gets cut (Cut mode), in the same position as job 1."', False),
    ('"Vista previa: máscara de pads en forma de dona"', '"Preview: donut-shaped pad mask"', False),
    ('"Trabajo 3 (máscara de pads): verde = donas que el láser destapa (Scan) sobre la pintura; gris claro = pistas que quedan cubiertas y protegidas; borde azul = marco de referencia."',
     '"Job 3 (pad mask): green = donuts the laser uncovers (Scan) on the paint; light grey = tracks that stay covered and protected; blue border = reference frame."', False),
    ('"Imagen en blanco y negro a escala real"', '"Real-scale black and white image"', False),
    ('"Vectorial (RDWorks, LightBurn…)"', '"Vector (RDWorks, LightBurn…)"', False),
    ('"HPGL, respaldo para RDWorks"', '"HPGL, backup for RDWorks"', False),
    ('svg: "Vectorial", zip: "Todos los archivos juntos"', 'svg: "Vector", zip: "All files together"', False),
    ('"Círculos rellenos (modo Scan)"', '"Filled circles (Scan mode)"', False),
    ('"Círculos de corte en rojo (modo Cut)"', '"Red cut circles (Cut mode)"', False),
    ('"Contornos para cortar (HPGL)"', '"Outlines to cut (HPGL)"', False),
    ('"Contornos rojos para cortar (modo Cut)"', '"Red outlines to cut (Cut mode)"', False),
    ('"Donas negras a escala real (modo Scan)"', '"Real-scale black donuts (Scan mode)"', False),
    ('"Donas en verde (modo Scan)"', '"Green donuts (Scan mode)"', False),
    ('"Donas en HPGL (modo Scan)"', '"HPGL donuts (Scan mode)"', False),
    ('"Donas verdes (Scan) + marco azul de alineación (Output: No)"', '"Green donuts (Scan) + blue alignment frame (Output: No)"', False),
    ('"⬇ Descargar todo (ZIP)"', '"⬇ Download all (ZIP)"', False),
    ('"SVG multicapa RDWorks (Negro Scan · Rojo Cut · Verde Donas Scan · Azul Ref.)"',
     '"RDWorks multilayer SVG (Black Scan · Red Cut · Green donuts Scan · Blue ref.)"', False),
]


def extraer(patron, texto, nombre):
    m = re.search(patron, texto, re.S)
    if not m:
        sys.exit("ERROR: no encontré %s en index.html" % nombre)
    return m.group(0)


def main():
    es = ES.read_text(encoding="utf-8")
    plantilla = PLANTILLA.read_text(encoding="utf-8")

    estilo = extraer(r"<style>.*?</style>", es, "el bloque <style>")
    motor = extraer(r'<script id="py-src" type="text/plain">.*?</script>', es, "el motor <script id=\"py-src\">")
    js = extraer(r'<script>\s*"use strict";.*?</script>', es, "el JavaScript de la interfaz")

    for original, traduccion, todas in JS_EN:
        n = js.count(original)
        if n == 0:
            sys.exit("ERROR: el texto %s ya no existe en index.html; actualiza JS_EN en tools/build_en.py" % original)
        if n > 1 and not todas:
            sys.exit("ERROR: el texto %s aparece %d veces; marca 'todas' en JS_EN" % (original, n))
        js = js.replace(original, traduccion)

    if "<!--STYLE-->" not in plantilla:
        sys.exit("ERROR: falta <!--STYLE--> en tools/en_template.html")
    html = plantilla.replace("<!--STYLE-->", estilo).rstrip() + "\n\n" + motor + "\n" + js + "\n</body>\n</html>\n"

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(html, encoding="utf-8")
    print("OK: %s generado (%d KB)" % (SALIDA.relative_to(RAIZ), len(html.encode("utf-8")) // 1024))


if __name__ == "__main__":
    main()

"""Carruseles de novedades (juegos de mesa y Pokémon cargados el 28/12/2026): una lámina por producto.

  python -m guarida.novedades   # genera data/eventos/novedades-2026-12/<grupo>/ (láminas + caption.txt)
Los diseños de Python son base: lo que se publica es lo diseñado y aprobado en Canva. Sin precios.
El texto de cada lámina sale de la descripción de la tienda; si falta el dato, no se inventa.
"""
import io
import json
import re

import requests
from PIL import Image, ImageDraw

from guarida import images, tiendanube
from guarida.images import BOLD, CAROUSEL, IMPACT, font
from guarida.slides import CHARCOAL, GOLD, OLIVE_D, OLIVE_L, WARM

OUT = images.DATA / "eventos" / "novedades-2026-12"
CACHE = images.ROOT / "assets" / "novedades"
BROWN = "#986C45"
SITE = "https://www.guaridadeltroll.com.ar/productos/"

# (nombre en la tienda, título corto, texto de la lámina: solo datos de la descripción de la tienda)
GRUPOS = {
    "pokemon": {
        "titulo": ("NOVEDADES", "POKÉMON TCG"), "color": OLIVE_D, "txt": WARM,
        "gancho": "⚡ Llegó Pokémon a la Guarida: latas, colección premium y accesorios",
        "intro": "Todo para coleccionar y proteger tus cartas:",
        "items": [
            ("Pokémon TCG: Poké Ball Tin 2025", "Poké Ball Tin 2025",
             "Lata con forma de Poké Ball (edición 2025, en inglés). Trae sobres de cartas y pegatinas."),
            ("Pokémon TCG: Mega Zygarde ex Premium Collection", "Mega Zygarde ex",
             "Colección premium con cartas promocionales y sobres de refuerzo (en inglés)."),
            ("Pokémon TCG: Mega Moonlit Tin x6", "Mega Moonlit Tin x6",
             "Lata Mega Evolución Moonlit con Mega Gengar ex, sobres de refuerzo y una carta promocional."),
            ("Álbum Pokémon Pikachu Ultra Pro 9 bolsillos", "Álbum Pikachu Ultra Pro",
             "Carpeta PRO Binder de 9 bolsillos por hoja para guardar y mostrar tu colección."),
            ("Protectores Pokémon Pikachu 2019 (65 unidades)", "Protectores Pikachu",
             "Fundas Deck Protector en paquete de 65, tamaño estándar. Protegen tu mazo del desgaste."),
        ],
    },
    "estrategia": {
        "titulo": ("NOVEDADES", "PARA ESTRATEGAS"), "color": BROWN, "txt": WARM,
        "gancho": "🧠 Llegaron juegos para los que disfrutan planificar",
        "intro": "Siete títulos de estrategia y eurogames:",
        "items": [
            ("Scythe", "Scythe",
             "Estrategia 4x en una realidad paralela de 1920. De 1 a 5 jugadores, cinco facciones de Europa del Este."),
            ("Everdell: Edición Esencial", "Everdell: Edición Esencial",
             "Liderá criaturas del bosque: construí edificios, conocé personajes y hacé crecer tu ciudad."),
            ("Finspan", "Finspan", "Eurogame de cartas con draft, de la familia de Wingspan."),
            ("Ethnos", "Ethnos",
             "Uní clanes en alianzas para controlar las seis regiones. De Paolo Mori, ilustrado por Davide Tosello."),
            ("Wingspan: expansión Américas", "Wingspan: Américas",
             "Cuarta expansión: 111 aves nuevas de México, Centroamérica, Sudamérica y el Caribe, y cartas de colibríes."),
            ("The White Castle: Matcha", "The White Castle: Matcha",
             "Expansión con nuevo tablero, casa de té, geishas y un turno extra para sumar influencia."),
            ("Faraway", "Faraway",
             "Explorá Alula, cumplí misiones y contá los puntos de atrás hacia adelante. De 2 a 6 jugadores, 10+."),
        ],
    },
    "familiares": {
        "titulo": ("NOVEDADES", "PARA JUGAR EN MESA"), "color": OLIVE_L, "txt": CHARCOAL,
        "gancho": "🎲 Llegaron juegos nuevos para todos los gustos",
        "intro": "Memoria, faroleo, construcción y misterio:",
        "items": [
            ("El Laberinto Mágico", "El Laberinto Mágico",
             "Aprendices de mago recogen objetos en un laberinto con paredes invisibles. Hace falta buena memoria."),
            ("La Torre Encantada", "La Torre Encantada",
             "Un hechicero esconde una llave y el resto intenta encontrarla antes de que llegue a ella."),
            ("Castle Builder", "Castle Builder",
             "Construí el castillo más lindo, baldosa por baldosa. De 2 a 4 jugadores, 45 a 60 min, desde 8 años."),
            ("Póquer de Bichos", "Póquer de Bichos",
             "Faroleo: ofrecé una carta boca abajo y decí qué bicho es. ¡Podés mentir! De Jacques Zeimet."),
            ("Mazescape: Versailles", "Mazescape: Versailles",
             "Juego de laberintos para un jugador, con siete mapas. De autoría chilena."),
            ("Alice ha desaparecido", "Alice ha desaparecido",
             "Rol mudo: se comunican solo por mensajes de texto para descubrir qué le pasó a Alice. Una sola sesión."),
            ("Alice ha desaparecido: Silent Falls", "Alice: Silent Falls",
             "Expansión con nuevos sospechosos, ubicaciones y eventos. Necesita el juego básico."),
        ],
    },
}


def _photo(p):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{p['id']}.jpg"
    if not f.exists():
        r = requests.get(p["images"][0]["src"], timeout=30)
        r.raise_for_status()
        f.write_bytes(r.content)
    return Image.open(f).convert("RGBA")


def _c(d, text, y, size, fill, face=IMPACT, w=1080):
    f = font(face, size)
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    return y + int(size * 1.2)


def cover(g, n):
    img = Image.new("RGB", CAROUSEL, g["color"])
    d = ImageDraw.Draw(img)
    images.logo(img, 150, 460)
    y = _c(d, g["titulo"][0], 520, 130, GOLD if g["txt"] == WARM else CHARCOAL)
    y = _c(d, g["titulo"][1], y - 10, 100 if len(g["titulo"][1]) < 14 else 82, g["txt"])
    d.line((340, y + 20, 740, y + 20), fill=g["txt"], width=6)
    _c(d, f"{n} para sumar a tu mesa" if g["titulo"][1] != "POKÉMON TCG" else f"{n} para tu colección", y + 50, 46, g["txt"], BOLD)
    _c(d, "Ya en la tienda · Local 12, Paseo Alta Italia", 1230, 32, g["txt"], BOLD)
    return img


def slide(g, p, corto, txt):
    img = Image.new("RGB", CAROUSEL, g["color"])
    d = ImageDraw.Draw(img)
    card = (90, 90, 990, 780)
    d.rounded_rectangle(card, radius=36, fill=WARM)
    ph = images.tighten(_photo(p))
    ph.thumbnail((780, 600))
    img.paste(ph, ((1080 - ph.width) // 2, 90 + (690 - ph.height) // 2), ph)
    f = font(IMPACT, 78 if len(corto) < 20 else 60)
    y = 830
    for line in images.wrap(d, corto.upper(), f, 900):
        y = _c(d, line, y, f.size, GOLD if g["txt"] == WARM else CHARCOAL)
    fb = font(BOLD, 36)
    y += 10
    for line in images.wrap(d, txt, fb, 860):
        _c(d, line, y, 36, g["txt"], BOLD)
        y += 48
    _c(d, "Disponible en la tienda · @guaridadeltroll", 1260, 30, g["txt"], BOLD)
    return img


def caption(g, prods):
    lines = [g["gancho"], "", g["intro"]]
    for p, (_, corto, txt) in prods:
        lines.append(f"🔹 {corto}: {txt}")
    lines += ["", "🛒 Los encontrás en la tienda online y en el local:"]
    for p, (_, corto, _t) in prods:
        lines.append(f"🛒 {corto}: {SITE}{p['handle']['es']}/")
    lines += ["", "📍 Local 12, Paseo Alta Italia, Maipú, Mendoza. Lunes a jueves 18 a 21 h, viernes hasta las 23 h, "
              "sábados 10 a 23 h. Domingo cerrado.", "", "¿Cuál te llevás primero? 👇", ".", ".", ".",
              "#juegosdemesa #guaridadeltroll #mendoza #maipu #juegosdemesamendoza #boardgames"
              + (" #pokemontcg #pokemon" if "pokemon" in g["titulo"][1].lower() or "POKÉMON" in g["titulo"][1] else "")]
    return "\n".join(lines)


def build():
    cat = {p["name"]["es"]: p for p in tiendanube.products()}
    OUT.mkdir(parents=True, exist_ok=True)
    resumen = {}
    for key, g in GRUPOS.items():
        folder = OUT / key
        folder.mkdir(exist_ok=True)
        prods = [(cat[n], it) for it in g["items"] for n in [it[0]]]
        cover(g, len(prods)).save(folder / "slide_01.jpg", "JPEG", quality=92)
        for i, (p, (_, corto, txt)) in enumerate(prods, 2):
            slide(g, p, corto, txt).save(folder / f"slide_{i:02d}.jpg", "JPEG", quality=92)
        (folder / "caption.txt").write_text(caption(g, prods), encoding="utf-8")
        resumen[key] = len(prods) + 1
    return resumen


if __name__ == "__main__":
    print(json.dumps(build()))

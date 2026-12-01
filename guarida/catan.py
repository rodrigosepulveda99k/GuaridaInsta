"""Carrusel de la familia Catan (fotos de Devir; marca lo que está en la tienda y lo que es bajo encargo).

  python -m guarida.catan            # genera las láminas en data/img/catan_N.jpg
  python -m guarida.catan --publish  # sube y publica el carrusel (una sola vez)
"""
import argparse
import io

from PIL import Image, ImageDraw

from guarida import images, instagram
from guarida.common import session
from guarida.images import (CAROUSEL, CAVE, CAVE_DARK, CREAM, IMPACT, INK, ORANGE, TROLL, TROLL_DARK, BOLD,
                            blend, font, gradient, logo, tile, title, wrap)

DEVIR = "https://devirinvestments.s3.eu-west-1.amazonaws.com/img/catalog/product/{}-1200-face3d.jpg"
STORE = "https://www.guaridadeltroll.com.ar/productos/"

# clave: (nombre, código Devir, slug en la tienda o None si es bajo encargo)
GAMES = {
    "base": ("Catan", "8436017220100", "catan-4tax5"),
    "amp": ("Ampliación 5-6 jugadores", "8436017220063", "catan-amp-5-6-jug-1ei6y"),
    "mercaderes": ("Mercaderes y Bárbaros", "8436017220131", "catan-mercaderes-y-barbaros-7zy4t"),
    "navegantes": ("Navegantes", "8436017220056", None),
    "ciudades": ("Ciudades y Caballeros", "8436017220124", None),
    "piratas": ("Piratas y Exploradores", "8436017221190", None),
    "duelo": ("El Duelo", "8436017227239", "catan-el-duelo-eras-oscuras-er-1rh6k"),
    "junior": ("Catan Junior", "8436017228175", None),
    "viajeros": ("Viajeros de las Estrellas", "8436017229325", None),
}
_cache = {}


def photo(key):
    if key not in _cache:
        r = session().get(DEVIR.format(GAMES[key][1]), timeout=60)
        r.raise_for_status()
        _cache[key] = Image.open(io.BytesIO(r.content)).convert("RGBA")
    return _cache[key]


def card(img, d, key, box, size, name_size=42):
    """Producto + nombre, centrados en box=(x, y, w)."""
    x, y, w = box
    name = GAMES[key][0]
    blend(img, tile(photo(key), size), x + (w - size) // 2, y)
    fnt = font(IMPACT, name_size)
    ly = y + size + 5
    for line in wrap(d, name.upper(), fnt, w - 20)[:2]:
        tw = d.textlength(line, font=fnt)
        d.text((x + (w - tw) / 2, ly), line, font=fnt, fill=CREAM, stroke_width=6, stroke_fill=INK)
        ly += name_size + 6


def slides():
    out = []

    img = gradient(CAROUSEL, TROLL, TROLL_DARK)
    d = ImageDraw.Draw(img)
    y = logo(img, 40, 380)
    y = title(d, "CATAN", y + 10, 230, CREAM, INK, 12)
    title(d, "TODA LA FAMILIA Y SUS EXPANSIONES", y - 20, 52, "#f2d58a", INK, 7)
    spots = [("mercaderes", 10, 520, 380), ("navegantes", 350, 500, 380), ("piratas", 690, 520, 380),
             ("ciudades", 120, 840, 420), ("base", 540, 840, 420)]
    for key, sx, sy, size in spots:
        blend(img, tile(photo(key), size), sx, sy)
    title(d, "DESLIZÁ PARA VER TODO →", 1275, 44, CREAM, INK, 6)
    out.append(img)

    img = gradient(CAROUSEL, CAVE, CAVE_DARK)
    d = ImageDraw.Draw(img)
    logo(img, 40, 380)
    title(d, "EL JUEGO BASE", 140, 90, CREAM, INK, 8)
    card(img, d, "base", (30, 300, 510), 480)
    card(img, d, "amp", (540, 300, 510), 480)
    title(d, "PARA JUGAR HASTA 6", 1000, 70, "#f2d58a", INK, 7)
    title(d, "con la ampliación 5-6 jugadores", 1100, 46, CREAM, INK, 6)
    out.append(img)

    img = gradient(CAROUSEL, TROLL, TROLL_DARK)
    d = ImageDraw.Draw(img)
    logo(img, 30, 340)
    title(d, "EXPANSIONES", 120, 80, CREAM, INK, 8)
    for i, key in enumerate(("mercaderes", "navegantes", "ciudades", "piratas")):
        card(img, d, key, (20 + (i % 2) * 530, 230 + (i // 2) * 560, 510), 400, 38)
    out.append(img)

    img = gradient(CAROUSEL, CAVE, CAVE_DARK)
    d = ImageDraw.Draw(img)
    logo(img, 40, 380)
    title(d, "Y TAMBIÉN", 140, 90, CREAM, INK, 8)
    for i, key in enumerate(("duelo", "junior", "viajeros")):
        card(img, d, key, (20 + i * 350, 400, 340), 330, 36)
    title(d, "Consultanos también por las", 960, 44, "#f2d58a", INK, 6)
    title(d, "ampliaciones para 5-6 jugadores", 1020, 44, "#f2d58a", INK, 6)
    out.append(img)

    img = gradient(CAROUSEL, TROLL, TROLL_DARK)
    d = ImageDraw.Draw(img)
    y = logo(img, 190, 760)
    y = title(d, "¿CUÁL ES TU CATAN?", y + 80, 120, CREAM, INK, 10)
    y = title(d, "TODA LA FAMILIA CATAN", y + 20, 54, "#f2d58a", INK, 7)
    y = title(d, "ENVÍOS A TODO EL PAÍS", y + 70, 60, CREAM, INK, 7)
    title(d, "LINK EN LA BIO · @GUARIDADELTROLL", y + 40, 42, "#f2d58a", INK, 6)
    out.append(img)
    return out


def caption():
    links = "\n".join(f"• {n}: {STORE}{s}/" for n, _, s in GAMES.values() if s)
    return (
        "¿Sos del equipo que construye caminos o del que bloquea al resto? 🏝️\n\n"
        "Catan es el clásico que arrancó todo: comerciás, construís y negociás hasta quedarte con la isla. "
        "Y tiene una familia enorme de expansiones para no jugar nunca dos veces igual.\n\n"
        f"🛒 Comprá acá:\n{links}\n\n"
        "💬 Escribinos para consultar por toda la familia Catan y sus ampliaciones 5-6 jugadores.\n\n"
        "💸 10% OFF por transferencia o efectivo\n"
        "💳 3 cuotas sin interés con tarjeta de crédito\n"
        "🚚 Envíos a todo el país\n"
        "📍 Abrimos local el 12/12 en Paseo Alta Italia, local 12\n\n"
        "¿Cuál es tu Catan favorito? ¡Los leemos! 👀\n"
        ".\n.\n.\n"
        "#catan #juegosdemesa #boardgames #guaridadeltroll #mendoza"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true")
    args = ap.parse_args()
    images.OUT.mkdir(parents=True, exist_ok=True)
    pages = slides()
    for i, s in enumerate(pages, 1):
        s.save(images.OUT / f"catan_{i}.jpg", "JPEG", quality=92)
    text = caption()
    print(f"{len(pages)} láminas en {images.OUT}\n\n{text}\n")
    if not args.publish:
        print("DRY-RUN: no se subió ni publicó nada. Usá --publish.")
        return
    urls = [images.upload(s, f"catan_{i}.jpg") for i, s in enumerate(pages, 1)]
    print("Publicado, id:", instagram.publish_carousel(urls, text, instagram.load_env()))


if __name__ == "__main__":
    main()

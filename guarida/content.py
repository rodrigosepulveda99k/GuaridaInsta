"""Plantillas de láminas y captions para el calendario de diciembre."""
import json
import re
import unicodedata

from PIL import Image, ImageDraw

from guarida import assets, flyer as flyer_mod, images
from guarida.images import (BOLD, CAROUSEL, CREAM, IMPACT, INK, ORANGE, THEMES, blend, font, gradient, load_photo, logo,
                            tile, title, wrap)

ROOT = images.OUT.parent.parent
STORE = "https://www.guaridadeltroll.com.ar"
PEACH = "#f2d58a"
EXTRA = [{
    "name": "Coffee Rush Invierno", "url": f"{STORE}/productos/coffee-rush-invierno-ooluv/", "in_stock": True,
    "description": "Coffee Rush Invierno: nueva versión de Coffee Rush que nos transporta a una cafetería invernal. "
                   "Tablero modular y bebidas de temporada.",
}]
_catalog = None


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def find(name):
    global _catalog
    if _catalog is None:
        _catalog = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8")) + EXTRA
    key = norm(name)
    exact = [p for p in _catalog if norm(p["name"]) == key]
    part = [p for p in _catalog if key in norm(p["name"])]
    hits = exact or part
    if not hits:
        raise KeyError(name)
    return hits[0]


def specs(product):
    d = product["description"] or ""
    out = []
    m = re.search(r"(\d+)\s*(?:a|-)\s*(\d+)\s*jugadores", d)
    if m:
        out.append(f"{m.group(1)}-{m.group(2)} JUGADORES")
    m = re.search(r"desde\s*(\d+)\s*a", d)
    if m:
        out.append(f"+{m.group(1)} AÑOS")
    m = re.search(r"(\d+)\s*min", d)
    if m:
        out.append(f"{m.group(1)} MIN")
    return out


def money(value):
    """'20000' -> '$20.000' (formato argentino)."""
    return "$" + f"{int(float(value)):,}".replace(",", ".")


def price_chip(product):
    """Precio de lista y precio con 10% off por transferencia/efectivo, o '' si no hay precio."""
    if not product.get("price"):
        return ""
    price = float(product["price"])
    return f"{money(price)} · {money(round(price * 0.9))} transf."


def blurb(product, limit=170):
    sentences = re.split(r"(?<=[.!?])\s+", (product["description"] or "").replace("\n", " "))
    sentences = [s for s in sentences if not re.search(r"(?i)compr[aá] online|env[ií]os|buscó en la web|stock|unidad|muestra|precio especial|oferta|promo|descuento", s)]
    text = ""
    for s in sentences:
        if text and len(text) + len(s) > limit:
            break
        text = (text + " " + s).strip()
    return text[:limit + 40]


_theme = "clasico"


def bg(idx):
    return gradient(CAROUSEL, *THEMES[_theme][idx % 2])


def outlined(d, text, y, size, fill=CREAM, sw=8, face=IMPACT, width=1000):
    fnt = font(face, size)
    for line in wrap(d, text, fnt, width):
        tw = d.textlength(line, font=fnt)
        d.text(((CAROUSEL[0] - tw) / 2, y), line, font=fnt, fill=fill, stroke_width=sw, stroke_fill=INK)
        y += int(size * 1.12)
    return y


def extra_photo(product):
    folder = assets.DEST / assets.slug(product["url"])
    files = sorted(folder.glob("*.webp"), key=lambda f: int(f.stem)) if folder.exists() else []
    return Image.open(files[-1]).convert("RGB") if len(files) > 1 else None


def rounded_card(photo, box=(900, 640)):
    photo = photo.copy()
    photo.thumbnail(box, Image.LANCZOS)
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *photo.size), radius=36, fill=255)
    card = Image.new("RGBA", (photo.width + 16, photo.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, *card.size), radius=44, fill=CREAM)
    card.paste(photo, (8, 8), mask)
    return card


def cover(hook, products, idx, labels=None):
    img = bg(idx)
    d = ImageDraw.Draw(img)
    logo(img, 40, 360)
    size = 104 if len(hook) <= 18 else 88 if len(hook) <= 34 else 72
    y = outlined(d, hook.upper(), 150, size, width=960) + 10
    photos = [load_photo(p) for p in products]
    n = len(photos)
    area = 1240 - y
    if n == 1:
        s = min(area, 900)
        blend(img, tile(photos[0], s), (CAROUSEL[0] - s) // 2, y + (area - s) // 2)
    elif n == 2:
        s = min(area, 540)
        top = y + (area - s) // 2 - (50 if labels else 0)
        for i, ph in enumerate(photos):
            blend(img, tile(ph, s), 10 + i * 530, top)
        if labels:
            cx = CAROUSEL[0] // 2
            d.ellipse((cx - 62, top + s // 2 - 62, cx + 62, top + s // 2 + 62), fill=ORANGE, outline=INK, width=7)
            fnt = font(IMPACT, 66)
            d.text((cx - d.textlength("VS", font=fnt) / 2, top + s // 2 - 44), "VS", font=fnt, fill=CREAM)
            for i, lab in enumerate(labels):
                fnt = font(IMPACT, 46)
                tw = d.textlength(lab, font=fnt)
                mx = 10 + i * 530 + s / 2
                d.rounded_rectangle((mx - tw / 2 - 28, top + s + 6, mx + tw / 2 + 28, top + s + 78), radius=36, fill=CREAM, outline=INK, width=5)
                d.text((mx - tw / 2, top + s + 10), lab, font=fnt, fill=INK)
    elif n == 3:
        s = min((area - 10) // 2, 440)
        top = y + (area - (2 * s - 10)) // 2
        for ph, (sx, sy) in zip(photos, [(100, top), (540, top), (320, top + s - 10)]):
            blend(img, tile(ph, s), sx, sy)
    else:
        s = min((area - 20) // 2, 400)
        spots = [(10, y), (350, y), (690, y), (170, y + s - 10), (510, y + s - 10)]
        for ph, (sx, sy) in zip(photos, spots):
            blend(img, tile(ph, s), sx, sy)
    title(d, "DESLIZÁ →", 1270, 46, CREAM, INK, 6)
    return img


def detail(product, idx, number=None):
    img = bg(idx + 1)
    d = ImageDraw.Draw(img)
    logo(img, 36, 300)
    if number:
        d.ellipse((50, 40, 150, 140), fill=ORANGE, outline=INK, width=6)
        fnt = font(IMPACT, 70)
        tw = d.textlength(str(number), font=fnt)
        d.text((100 - tw / 2, 50), str(number), font=fnt, fill=CREAM)
    y = outlined(d, product["name"].upper(), 120, 72, width=980)
    chips = specs(product)
    if chips:
        y = outlined(d, "  ·  ".join(chips), y + 6, 38, PEACH, 6, BOLD, 1000)
    extra = extra_photo(product)
    if extra is not None:
        card = rounded_card(extra, (940, 800))
        blend(img, card, (CAROUSEL[0] - card.width) // 2, y + 25)
        y += 25 + card.height
    else:
        s = 640
        blend(img, tile(load_photo(product), s), (CAROUSEL[0] - s) // 2, y)
        y += s
    text = blurb(product)
    if text:
        outlined(d, text, y + 25, 38, CREAM, 5, BOLD, 960)
    return img


def info(heading, bullets, product, idx):
    img = bg(idx + 1)
    d = ImageDraw.Draw(img)
    logo(img, 36, 300)
    y = outlined(d, heading.upper(), 120, 76, width=980)
    extra = extra_photo(product)
    if extra is not None:
        card = rounded_card(extra, (760, 420))
        blend(img, card, (CAROUSEL[0] - card.width) // 2, y + 10)
        y += 20 + card.height
    else:
        blend(img, tile(load_photo(product), 460), (CAROUSEL[0] - 460) // 2, y)
        y += 460
    fnt = font(BOLD, 40)
    for b in bullets:
        for i, line in enumerate(wrap(d, b, fnt, 880)):
            d.text((100 if i == 0 else 140, y + 12), ("•  " if i == 0 else "") + line, font=fnt, fill=CREAM,
                   stroke_width=3, stroke_fill=INK)
            y += 52
        y += 10
    return img


def end(kind, question, opened):
    if kind == "flyer":
        return flyer_mod.flyer(opened)
    img = gradient(CAROUSEL, *THEMES[_theme][1])
    d = ImageDraw.Draw(img)
    y = logo(img, 190, 760)
    y = outlined(d, question.upper(), y + 80, 104, width=960) + 20
    y = outlined(d, "ENVÍOS A TODO EL PAÍS", y + 40, 56)
    outlined(d, "LINK EN LA BIO · @GUARIDADELTROLL", y + 30, 42, PEACH, 6)
    return img


INFO_PHOTOS = {
    "Original vs Invierno": ["assets/products/coffee-rush/1.webp", "assets/products/coffee-rush-invierno-ooluv/1.webp"],
    "Lo nuevo de Invierno": ["assets/products/coffee-rush-invierno-ooluv/1.webp"],
    "Qué trae la caja de Invierno": ["assets/products/coffee-rush/3.webp"],
}


def _inner(name, p, mode, idx, number=None):
    """Lámina con fotos reales y datos verificados; si faltan datos usa la ficha de la tienda."""
    from guarida import slides
    return slides.game_slide(name, mode, _theme, number, 1 if mode == "how" else 0, p) or detail(p, idx, number)


def build_slides(entry, opened):
    global _theme
    _theme = entry.get("theme", "clasico")
    kind = entry["kind"]
    names = entry["products"]
    prods = [find(n) for n in names]
    last = end(entry.get("end", "cta"), entry["question"], opened)
    if kind == "producto":
        return [cover(entry["hook"], prods, 0), _inner(names[0], prods[0], "box", 0),
                _inner(names[0], prods[0], "how", 0), last]
    if kind == "lista":
        singles = [_inner(n, p, "box", i, i + 1) for i, (n, p) in enumerate(zip(names[:3], prods[:3]))]
        return [cover(entry["hook"], prods, 0), *singles, last]
    if kind == "versus":
        return [cover(entry["hook"], prods, 0), _inner(names[0], prods[0], "box", 0),
                _inner(names[1], prods[1], "box", 1), last]
    if kind == "info":
        from guarida import slides
        panels = [slides.info_slide(h, b, names, i, _theme, INFO_PHOTOS.get(h)) or info(h, b, prods[-1], i)
                  for i, (h, b) in enumerate(entry["panels"])]
        return [cover(entry["hook"], prods, 0, entry.get("labels")), *panels, last]
    if kind == "cierre":
        return [cover(entry["hook"], prods, 0), last]
    raise ValueError(kind)


def local_line(date):
    return "📍 Local 12, Paseo Alta Italia, Maipú\n🕕 Lunes a jueves de 18 a 21 h · Viernes hasta las 23 h · Sábados de 10 a 23 h · Domingo cerrado"


def product_line(p):
    """Línea de caption por producto: nombre, ficha (jugadores/edad/minutos) y link. Sin precios en los posts."""
    facts = " · ".join(s.lower() if s.startswith("+") else s.capitalize() for s in specs(p))
    line = f"🛒 {p['name']}: {p['url']}"
    return f"{line}\n   👥 {facts}" if facts else line


def caption(entry, date):
    prods = [find(n) for n in entry["products"]]
    links = "\n".join(product_line(p) for p in prods[:4])
    tags = " ".join(["#juegosdemesa", "#guaridadeltroll", *entry.get("tags", [])])
    return (
        f"{entry['hook']}\n\n{entry['intro']}\n\n{links}\n\n"
        "💸 10% OFF por transferencia o efectivo\n"
        "💳 3 cuotas sin interés con tarjeta de crédito\n"
        "🚚 Envíos a todo el país\n"
        f"{local_line(date)}\n\n"
        f"{entry['question']} 👀\n.\n.\n.\n{tags}"
    )

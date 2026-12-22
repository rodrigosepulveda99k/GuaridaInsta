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
_pal_product = None
_pal = THEMES["clasico"]
_accent = PEACH


def bg(idx):
    return gradient(CAROUSEL, *_pal[idx % 2])


def cover_file(product):
    """Archivo que usa la portada (mismo criterio que images.load_photo), para no repetirlo en el interior."""
    folder = assets.DEST / assets.slug(product["url"])
    files = sorted(folder.glob("*.webp"), key=lambda f: int(f.stem))
    for f in files:
        if Image.open(f).convert("RGBA").getchannel("A").getextrema()[0] < 250:
            return f.relative_to(ROOT).as_posix()
    return files[0].relative_to(ROOT).as_posix() if files else ""


def outlined(d, text, y, size, fill=CREAM, sw=8, face=IMPACT, width=1000):
    from guarida.slides import balanced
    fnt = font(face, size)
    for line in balanced(d, text, fnt, width):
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


def _vs(d, cx, cy):
    d.ellipse((cx - 66, cy - 66, cx + 66, cy + 66), fill=ORANGE, outline=INK, width=7)
    fnt = font(IMPACT, 70)
    d.text((cx - d.textlength("VS", font=fnt) / 2, cy - 46), "VS", font=fnt, fill=CREAM)


def cover(hook, products, idx, labels=None, versus=False):
    from guarida.slides import _festive
    img = bg(idx)
    _festive(img, hook)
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
    elif n == 2 and not labels and area >= 900:
        # Dos cajas grandes en diagonal: llenan la lámina en vez de quedar chicas en el medio.
        s = min(area // 2 + 150, 620)
        top = y + (area - (2 * s - 240)) // 2
        blend(img, tile(photos[0], s), 40, top)
        blend(img, tile(photos[1], s), CAROUSEL[0] - 40 - s, top + s - 240)
        if versus:
            _vs(d, CAROUSEL[0] // 2, top + s - 120)
    elif n == 2:
        s = min(area, 540)
        top = y + (area - s) // 2 - (50 if labels else 0)
        for i, ph in enumerate(photos):
            blend(img, tile(ph, s), 10 + i * 530, top)
        if labels or versus:
            _vs(d, CAROUSEL[0] // 2, top + s // 2)
        if labels:
            for i, lab in enumerate(labels):
                fnt = font(IMPACT, 46)
                tw = d.textlength(lab, font=fnt)
                mx = 10 + i * 530 + s / 2
                d.rounded_rectangle((mx - tw / 2 - 28, top + s + 6, mx + tw / 2 + 28, top + s + 78), radius=36, fill=CREAM, outline=INK, width=5)
                d.text((mx - tw / 2, top + s + 10), lab, font=fnt, fill=INK)
    elif n == 3:
        s = min((area + 40) // 2, 480)
        top = y + (area - (2 * s - 40)) // 2
        for ph, (sx, sy) in zip(photos, [(60, top), (CAROUSEL[0] - 60 - s, top), ((CAROUSEL[0] - s) // 2, top + s - 40)]):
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
    from guarida.slides import _festive
    img = gradient(CAROUSEL, *_pal[0])
    _festive(img, question)
    d = ImageDraw.Draw(img)
    y = logo(img, 230, 760)
    y = outlined(d, question.upper(), y + 110, 120, width=960) + 10
    y = outlined(d, "TE LEEMOS EN LOS COMENTARIOS", y + 20, 48, _accent, 6, BOLD)
    d.line((300, y + 50, 780, y + 50), fill=_accent, width=4)
    y = outlined(d, "ENVÍOS A TODO EL PAÍS", y + 100, 60)
    y = outlined(d, "LINK EN LA BIO · @GUARIDADELTROLL", y + 20, 42, _accent, 6)
    outlined(d, "LOCAL 12 · PASEO ALTA ITALIA · MAIPÚ", y + 20, 40, CREAM, 6, BOLD)
    return img


INFO_PHOTOS = {
    "Original vs Invierno": ["assets/products/coffee-rush/1.webp", "assets/products/coffee-rush-invierno-ooluv/1.webp"],
    "Lo nuevo de Invierno": ["assets/products/coffee-rush-invierno-ooluv/1.webp"],
    # La tienda no tiene foto de los componentes de Invierno (las de galería son de la edición coreana): va sin foto.
    "Qué trae la caja de Invierno": [],
}


def short_name(name):
    """'Rompecabezas Eibsee Lake - 1000 piezas' -> 'Eibsee Lake'."""
    n = re.sub(r"(?i)^rompecabezas\s*-?\s*", "", name)
    n = re.sub(r"\s*[-–]\s*\d+\s*piezas$", "", n).strip()
    return SHORT.get(n.lower(), n)


SHORT = {"a sunday afternoon on the island of la grand jatte": "La Grande Jatte (Seurat)"}


def showcase(heading, prods, idx):
    """Vidriera: hasta 4 productos por lámina con su foto y su nombre (sin explicar cómo se juega)."""
    from guarida.slides import _festive
    img = bg(idx + 1)
    _festive(img, heading)
    d = ImageDraw.Draw(img)
    logo(img, 36, 300)
    y = outlined(d, heading.upper(), 120, 76, width=980) + 20
    s, label_h, gap = 440, 96, 24
    rows = [prods[i:i + 2] for i in range(0, len(prods), 2)]
    top = y + max(0, (1300 - y - len(rows) * (s + label_h) - gap * (len(rows) - 1)) // 2)
    fnt = font(BOLD, 38)
    for r, row in enumerate(rows):
        ry = top + r * (s + label_h + gap)
        x0 = (CAROUSEL[0] - len(row) * s - (len(row) - 1) * 40) // 2
        for c, p in enumerate(row):
            x = x0 + c * (s + 40)
            blend(img, tile(load_photo(p), s), x, ry)
            d = ImageDraw.Draw(img)
            for k, line in enumerate(wrap(d, short_name(p["name"]), fnt, s)[:2]):
                tw = d.textlength(line, font=fnt)
                d.text((x + (s - tw) / 2, ry + s + 4 + k * 44), line, font=fnt, fill=CREAM, stroke_width=4, stroke_fill=INK)
    return img


def single_showcase(p, idx, sub=None):
    """Una lámina, una foto: nombre, cantidad de piezas (o subtítulo) y la foto grande en tarjeta (sin mezclar estilos)."""
    from guarida.slides import _festive, _photo
    img = bg(idx + 1)
    _festive(img, p["name"])
    d = ImageDraw.Draw(img)
    logo(img, 36, 300)
    y = outlined(d, short_name(p["name"]).upper(), 120, 76, width=980)
    m = re.search(r"(\d+)\s*piezas", p["name"], re.I)
    if m or sub:
        y = outlined(d, sub.upper() if sub else f"{m.group(1)} PIEZAS", y + 6, 46, _accent, 6, BOLD)
    card = _photo(cover_file(p), (900, min(900, 1290 - y - 60)), grow=True)
    blend(img, card, (CAROUSEL[0] - card.width) // 2, y + 20 + max(0, (1290 - y - 20 - card.height) // 2))
    return img


def _inner(name, p, mode, idx, number=None, used=None):
    """Lámina con fotos reales y datos verificados; si faltan datos usa la ficha de la tienda.
    used: fotos ya mostradas en el carrusel (portada incluida); se suma la que use esta lámina."""
    from guarida import slides
    used = used if used is not None else set()
    avoid = set(used)
    img = slides.game_slide(name, mode, _theme, number, 0, _pal_product, avoid)
    left = [x for x in (slides.facts(name) or {}).get("photos", []) if x not in avoid]
    if left:
        used.add(left[0])
    return img or detail(p, idx, number)


def build_slides(entry, opened):
    global _theme, _pal, _accent, _pal_product
    from guarida import slides
    _theme = entry.get("theme", "clasico")
    kind = entry["kind"]
    names = entry["products"]
    prods = [find(n) for n in names]
    _pal_product = prods[0] if prods else None
    _pal, _accent = slides.palette(_theme, _pal_product)
    slides.FESTIVE = bool(entry.get("xmas"))
    used = {cover_file(p) for p in prods}
    last = end(entry.get("end", "cta"), entry["question"], opened)
    modes = entry.get("modes", ["play"] * len(names))
    if kind == "producto":
        m1, m2 = entry.get("modes", ["play", "wow"])
        return [cover(entry["hook"], prods, 0), _inner(names[0], prods[0], m1, 0, used=used),
                _inner(names[0], prods[0], m2, 0, used=used), last]
    if kind == "lista":
        singles = [_inner(n, p, m, i, i + 1, used) for i, (n, p, m) in enumerate(zip(names[:3], prods[:3], modes))]
        return [cover(entry["hook"], prods, 0), *singles, last]
    if kind == "versus":
        return [cover(entry["hook"], prods, 0, entry.get("labels"), versus=True),
                _inner(names[0], prods[0], modes[0], 0, used=used), _inner(names[1], prods[1], modes[1], 1, used=used),
                last]
    if kind == "info":
        from guarida import slides
        panels = [slides.info_slide(h, b, names, i, _theme, INFO_PHOTOS.get(h)) or info(h, b, prods[-1], i)
                  for i, (h, b) in enumerate(entry["panels"])]
        return [cover(entry["hook"], prods, 0, entry.get("labels")), *panels, last]
    if kind == "galeria":
        by = {n: p for n, p in zip(names, prods)}
        subs = entry.get("subs", {})
        panels = [single_showcase(by[n], i, subs.get(n)) for i, n in enumerate(entry["singles"])]
        return [cover(entry["hook"], [by[n] for n in entry["cover"]], 0), *panels, last]
    if kind == "cierre":
        return [cover(entry["hook"], prods, 0), last]
    raise ValueError(kind)


def local_line(date):
    if date.year == 2026 and date.month == 12 and 24 <= date.day <= 31:
        # Horario de fiestas (confirmado el 22/12/2026).
        return "📍 Local 12, Paseo Alta Italia, Maipú\n🕕 Del 24 al 31 de diciembre: local de 10 a 13 h · pedidos online hasta las 18 h"
    return "📍 Local 12, Paseo Alta Italia, Maipú\n🕕 Lunes a jueves de 18 a 21 h · Viernes hasta las 23 h · Sábados de 10 a 23 h · Domingo cerrado"


def product_line(p):
    """Línea de caption por producto: nombre, ficha (jugadores/edad/minutos) y link. Sin precios en los posts."""
    facts = " · ".join(s.lower() if s.startswith("+") else s.capitalize() for s in specs(p))
    line = f"🛒 {p['name']}: {p['url']}"
    return f"{line}\n   👥 {facts}" if facts else line


# Cuadernillo de asesoría: 5 a 12 hashtags específicos del rubro, uno propio de marca, y variar.
BASE_TAGS = ["#juegosdemesa", "#guaridadeltroll", "#juegosdemesamendoza", "#mendoza", "#maipu",
             "#boardgames", "#juegosdemesaargentina"]
MAX_TAGS = 12

# Guardados y compartidos son lo que más pesa en el algoritmo: cada post los pide.
SAVE_CTA = {
    "versus": "🔖 Guardalo para cuando tengas que elegir y etiquetá a tu rival de mesa.",
    "lista": "🔖 Guardalo para tu próxima juntada y etiquetá a quien se suma.",
    "galeria": "🔖 Guardalo para tu próxima juntada y etiquetá a quien se suma.",
    "cierre": "🔖 Etiquetá a la persona con la que más jugaste este año.",
}
DEFAULT_SAVE_CTA = "🔖 Guardalo para tu próxima juntada y etiquetá a con quién lo jugarías."


def hashtags(entry):
    tags = list(dict.fromkeys([*BASE_TAGS, *entry.get("tags", [])]))
    return " ".join(tags[:MAX_TAGS])


def caption(entry, date):
    prods = [find(n) for n in entry["products"]]
    links = "\n".join(product_line(p) for p in prods[:4]) if entry["kind"] != "galeria" else \
        "\n".join(f"🛒 {short_name(p['name'])}: {p['url']}" for p in prods)
    # La pregunta va antes del bloque comercial para que se lea y genere comentarios.
    return (
        f"{entry['hook']}\n\n{entry['intro']}\n\n"
        f"{entry['question']} 👀\n{entry.get('save') or SAVE_CTA.get(entry['kind'], DEFAULT_SAVE_CTA)}\n\n"
        f"{links}\n\n"
        "💸 10% OFF por transferencia o efectivo\n"
        "💳 3 cuotas sin interés con tarjeta de crédito\n"
        "🚚 Envíos a todo el país\n"
        f"{local_line(date)}\n.\n.\n.\n{hashtags(entry)}"
    )

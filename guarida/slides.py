"""Láminas interiores con fotos reales de componentes y datos verificados (data/slide_facts/*.json)."""
import json

from PIL import Image, ImageDraw

from guarida import content
from guarida.images import BOLD, CAROUSEL, CREAM, IMPACT, INK, ORANGE, THEMES, blend, font, gradient, logo, wrap

ROOT = content.ROOT
GOLD = "#e6b450"
OLIVE_L, OLIVE_D, EARTH, CHARCOAL, STONE, WARM = "#A6A66B", "#53672C", "#986C45", "#241A12", "#5D5C59", "#F5F2E8"
# Paleta oficial de la marca para las láminas interiores (ver .github/copilot-instructions.md).
# Solo "noche" conserva la armonía violeta (Harmonies); el resto usa la gama de la marca.
BRAND = {"clasico": [(EARTH, CHARCOAL), (STONE, CHARCOAL)],
         "bosque": [(OLIVE_D, CHARCOAL), (EARTH, CHARCOAL)],
         "fuego": [(EARTH, CHARCOAL), (OLIVE_D, CHARCOAL)]}
# Gama de Navidad (diciembre): rojo, verde pino y dorado, mezclada con la de la marca.
# "noche" queda para el color propio de cada juego.
XMAS = {"fuego": [("#8E1B2B", "#2A0F12"), ("#6E1522", "#241A12")],
        "bosque": [("#1F5236", "#0F2418"), (OLIVE_D, "#142016")],
        "clasico": [(EARTH, CHARCOAL), ("#8E1B2B", CHARCOAL)]}
MARGIN = 70
# Juegos cuya caja y cartas son blanco y negro: se muestran monocromos aunque la caja tenga un detalle de color.
MONO = {"H.D.P": True, "HDP Dibujame": True}
_facts = None


def facts(name):
    global _facts
    if _facts is None:
        _facts = {}
        for f in sorted((ROOT / "data" / "slide_facts").glob("*.json")):
            for k, v in json.loads(f.read_text(encoding="utf-8")).items():
                _facts[k] = {**_facts.get(k, {}), **v}
    return _facts.get(name)


def _photo(path, box):
    im = Image.open(ROOT / path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    im.thumbnail(box, Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *im.size), radius=30, fill=255)
    card = Image.new("RGBA", (im.width + 28, im.height + 28), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, *card.size), radius=44, fill=OLIVE_L)
    cd.rounded_rectangle((7, 7, card.width - 8, card.height - 8), radius=38, fill=WARM)
    card.paste(im, (14, 14), mask)
    return card


def _centered(d, text, y, size, fill, face=IMPACT, width=940, stroke=0):
    fnt = font(face, size)
    for line in wrap(d, text, fnt, width):
        tw = d.textlength(line, font=fnt)
        d.text(((CAROUSEL[0] - tw) / 2, y), line, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=INK)
        y += int(size * 1.15)
    return y


def _bullets(d, items, y, size=40, width=840, accent=GOLD):
    fnt = font(BOLD, size)
    for item in items:
        lines = wrap(d, item, fnt, width)
        d.ellipse((MARGIN + 6, y + size * 0.42, MARGIN + 22, y + size * 0.42 + 16), fill=accent)
        for line in lines:
            d.text((MARGIN + 44, y), line, font=fnt, fill=WARM)
            y += int(size * 1.28)
        y += 12
    return y


def _festive(img, seed):
    """Nieve suave y marco dorado fino; no tapa foto ni texto."""
    import random
    rnd = random.Random(seed)
    ov = Image.new("RGBA", CAROUSEL, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(46):
        x, y, r = rnd.randint(0, CAROUSEL[0]), rnd.randint(0, CAROUSEL[1]), rnd.choice((3, 4, 5, 7))
        od.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(50, 110)))
    od.rounded_rectangle((16, 16, CAROUSEL[0] - 16, CAROUSEL[1] - 16), radius=30, outline=(230, 180, 80, 200), width=3)
    img.paste(ov, (0, 0), ov)


def game_palette(product):
    """Colores de la caja: (fondo claro, fondo oscuro, acento). Juegos en blanco y negro -> monocromo."""
    import colorsys
    from guarida.images import load_photo
    ph = load_photo(product).convert("RGBA")
    ph.thumbnail((120, 120))
    px = [(r, g, b) for r, g, b, a in ph.get_flattened_data() if a > 200] if hasattr(ph, "get_flattened_data") else \
        [(r, g, b) for r, g, b, a in ph.getdata() if a > 200]
    sat = []
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > 0.3 and 0.2 < v < 1:
            sat.append((round(h * 18) % 18, r, g, b))
    if MONO.get(product["name"]) or len(sat) < 0.1 * max(1, len(px)):
        return "#3a3a3a", "#0d0d0d", "#f5f2e8"
    from collections import Counter
    top = Counter(k[0] for k in sat).most_common(1)[0][0]
    rs = [k[1:] for k in sat if k[0] == top]
    r, g, b = (sum(c[i] for c in rs) // len(rs) for i in range(3))
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    hexc = lambda hh, ss, vv: "#%02x%02x%02x" % tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hh, ss, vv))
    return hexc(h, min(s, 0.75), 0.42), hexc(h, min(s, 0.7), 0.14), hexc(h, 0.45, 0.92)


def game_slide(name, mode, theme, number=None, photo_index=0, product=None):
    """mode 'box' = qué trae la caja; mode 'how' = cómo se juega. Devuelve None si faltan datos verificados."""
    f = facts(name)
    if not f or not f.get("photos"):
        return None
    c1, c2 = {**THEMES, **BRAND, **XMAS}[theme][1 if mode == "how" else 0]
    accent = GOLD if theme in XMAS or theme == "noche" else OLIVE_L
    if theme == "noche" and product is not None:
        g1, g2, accent = game_palette(product)
        c1, c2 = (g1, g2) if mode == "box" else (g2, CHARCOAL)
    img = gradient(CAROUSEL, c1, c2)
    _festive(img, name)
    d = ImageDraw.Draw(img)
    logo(img, 36, 280)
    if number:
        d.ellipse((50, 36, 140, 126), fill=OLIVE_D, outline=OLIVE_L, width=6)
        fnt = font(IMPACT, 62)
        tw = d.textlength(str(number), font=fnt)
        d.text((95 - tw / 2, 42), str(number), font=fnt, fill=WARM)
    y = _centered(d, name.upper(), 118, 66, WARM, stroke=6)
    chips = [f"{f['players']} jugadores" if f.get("players") else "", f"{f['minutes']} min" if f.get("minutes") else "",
             f"+{f['age']} años" if f.get("age") else ""]
    chips = "  ·  ".join(c for c in chips if c)
    if chips:
        y = _centered(d, chips, y + 4, 38, accent, BOLD, stroke=0)
    items = f["components"] if mode == "box" else f["how"]
    heading = "QUÉ TRAE LA CAJA" if mode == "box" else "CÓMO SE JUEGA"
    # Texto primero para saber cuánto alto le queda a la foto.
    probe = Image.new("RGB", CAROUSEL)
    pd = ImageDraw.Draw(probe)
    tip_h = len(wrap(pd, f["tip"], font(BOLD, 36), 900)) * 42 + 10 if mode == "how" and f.get("tip") else 0
    text_h = _bullets(pd, items, 0) + tip_h + 70
    photo_h = max(380, min(640, 1280 - (y + 20) - text_h - 30))
    path = f["photos"][min(photo_index, len(f["photos"]) - 1)]
    card = _photo(path, (920, photo_h))
    blend(img, card, (CAROUSEL[0] - card.width) // 2, y + 20)
    y += 20 + card.height + 20
    panel = Image.new("RGBA", CAROUSEL, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((44, y, CAROUSEL[0] - 44, 1318), radius=36, fill=(36, 26, 18, 190),
                                            outline=OLIVE_L, width=3)
    img.paste(panel, (0, 0), panel)
    d = ImageDraw.Draw(img)
    d.text((MARGIN, y + 18), heading, font=font(IMPACT, 44), fill=accent)
    y = _bullets(d, items, y + 78, accent=accent)
    if mode == "how" and f.get("tip"):
        _centered(d, f["tip"], y + 2, 36, WARM, BOLD, width=900)
    return img


def info_slide(heading, items, names, panel_index, theme, paths=None):
    """Panel informativo con fotos reales: en el primero se comparan las fotos de cada juego, en los otros la de la última."""
    fs = [facts(n) for n in names]
    if not paths and not all(f and f.get("photos") for f in fs):
        return None
    paths = paths or ([f["photos"][0] for f in fs] if panel_index == 0 and len(fs) > 1 else
                      [fs[-1]["photos"][min(panel_index, len(fs[-1]["photos"]) - 1)]])
    c1, c2 = {**THEMES, **BRAND, **XMAS}[theme][panel_index % 2]
    img = gradient(CAROUSEL, c1, c2)
    _festive(img, heading)
    d = ImageDraw.Draw(img)
    logo(img, 36, 280)
    y = _centered(d, heading.upper(), 118, 62, WARM, stroke=6)
    probe = ImageDraw.Draw(Image.new("RGB", CAROUSEL))
    text_h = _bullets(probe, items, 0, size=38) + 70
    photo_h = max(380, min(860, 1280 - (y + 20) - text_h - 30))
    cards = [_photo(p, (920 if len(paths) == 1 else 440, photo_h)) for p in paths]
    gap = 24
    x = (CAROUSEL[0] - sum(c.width for c in cards) - gap * (len(cards) - 1)) // 2
    for c in cards:
        blend(img, c, x, y + 20)
        x += c.width + gap
    y += 20 + max(c.height for c in cards) + 20
    panel = Image.new("RGBA", CAROUSEL, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((44, y, CAROUSEL[0] - 44, 1318), radius=36, fill=(36, 26, 18, 190),
                                            outline=OLIVE_L, width=3)
    img.paste(panel, (0, 0), panel)
    d = ImageDraw.Draw(img)
    _bullets(d, items, y + 34, size=38, accent=GOLD)
    return img

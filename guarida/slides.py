"""Láminas interiores con fotos reales de componentes y datos verificados (data/slide_facts/*.json)."""
import json

from PIL import ImageChops, Image, ImageDraw

from guarida import content
from guarida.images import BOLD, CAROUSEL, IMPACT, INK, blend, font, gradient, logo, wrap

ROOT = content.ROOT
GOLD = "#e6b450"
OLIVE_L, OLIVE_D, EARTH, CHARCOAL, STONE, WARM = "#A6A66B", "#53672C", "#986C45", "#241A12", "#5D5C59", "#F5F2E8"
# Paleta oficial de la marca (ver .github/copilot-instructions.md): cada carrusel usa UN solo color de fondo,
# con una variante apenas más oscura para alternar láminas. Nada de azules, violetas ni bordó.
def _minutes(m):
    """'30' -> '30 min'; '30 por jugador' -> '30 min por jugador'."""
    m = str(m)
    if "min" in m:
        return m
    num, _, rest = m.partition(" ")
    return f"{num} min {rest}".strip()


def _shade(hexc, k=0.82):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * k), int(g * k), int(b * k))


BRAND = {t: [(c, CHARCOAL), (_shade(c), CHARCOAL)] for t, c in
         {"clasico": EARTH, "noche": STONE, "fuego": OLIVE_L, "bosque": OLIVE_D}.items()}
# Toque navideño (nieve suave y marco dorado) solo en los días que lo piden; content.build_slides lo activa.
FESTIVE = False
MARGIN = 70
_facts = None


def facts(name):
    global _facts
    if _facts is None:
        _facts = {}
        for f in sorted((ROOT / "data" / "slide_facts").glob("*.json")):
            for k, v in json.loads(f.read_text(encoding="utf-8")).items():
                _facts[k] = {**_facts.get(k, {}), **v}
    return _facts.get(name)


def _trim_white(im, pad=0.05):
    """Saca el margen blanco de las fotos de caja para que todas ocupen lo mismo en la tarjeta."""
    diff = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L").point(lambda v: 255 if v > 18 else 0)
    box = diff.getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    if (x1 - x0) * (y1 - y0) > 0.9 * im.width * im.height:
        return im
    m = int(max(x1 - x0, y1 - y0) * pad)
    return im.crop((max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m)))


def _photo(path, box, canvas=None, grow=False):
    im = Image.open(ROOT / path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = bg
    im = _trim_white(im.convert("RGB"))
    k = min(box[0] / im.width, box[1] / im.height)
    if canvas or grow or k < 1:  # en comparaciones también se agranda, así las cajas quedan del mismo tamaño
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    if canvas:  # misma medida para todas las fotos de una comparación
        bg = Image.new("RGB", canvas, "white")
        bg.paste(im, ((canvas[0] - im.width) // 2, (canvas[1] - im.height) // 2))
        im = bg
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
    for line in balanced(d, text, fnt, width):
        tw = d.textlength(line, font=fnt)
        d.text(((CAROUSEL[0] - tw) / 2, y), line, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=INK)
        y += int(size * 1.15)
    return y


def balanced(d, text, fnt, width):
    """Corta el texto en líneas parejas: prefiere cortar después de ':' o '?' y nunca deja una palabra suelta."""
    lines = wrap(d, text, fnt, width)
    if len(lines) != 2:
        return lines
    words = text.split()
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        wa, wb = d.textlength(a, font=fnt), d.textlength(b, font=fnt)
        if wa > width or wb > width:
            continue
        score = max(wa, wb) - (400 if a.endswith((":", "?", ",")) else 0)
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1] if best else lines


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
    if not FESTIVE:
        return
    import random
    rnd = random.Random(seed)
    ov = Image.new("RGBA", CAROUSEL, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(46):
        x, y, r = rnd.randint(0, CAROUSEL[0]), rnd.randint(0, CAROUSEL[1]), rnd.choice((3, 4, 5, 7))
        od.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(50, 110)))
    od.rounded_rectangle((16, 16, CAROUSEL[0] - 16, CAROUSEL[1] - 16), radius=30, outline=(230, 180, 80, 200), width=3)
    img.paste(ov, (0, 0), ov)


def palette(theme, product=None):
    """Dos degradés del MISMO color de marca y un acento dorado para todo el carrusel (portada, interiores y cierre)."""
    return BRAND.get(theme, BRAND["clasico"]), GOLD


def _panel(img, top, bottom):
    panel = Image.new("RGBA", CAROUSEL, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((44, top, CAROUSEL[0] - 44, bottom), radius=36, fill=(36, 26, 18, 200),
                                            outline=OLIVE_L, width=3)
    img.paste(panel, (0, 0), panel)


def _header(img, name, theme, number, f, accent):
    d = ImageDraw.Draw(img)
    logo(img, 36, 280)
    if number:
        d.ellipse((50, 36, 140, 126), fill=OLIVE_D, outline=OLIVE_L, width=6)
        fnt = font(IMPACT, 62)
        tw = d.textlength(str(number), font=fnt)
        d.text((95 - tw / 2, 42), str(number), font=fnt, fill=WARM)
    y = _centered(d, name.upper(), 118, 66, WARM, stroke=6, width=760 if number else 940)
    chips = [f"{f['players']} jugadores" if f.get("players") else "", _minutes(f['minutes']) if f.get("minutes") else "",
             f"+{f['age']} años" if f.get("age") else ""]
    chips = "  ·  ".join(c for c in chips if c)
    if chips:
        y = _centered(d, chips, y + 4, 38, accent, BOLD, stroke=0)
    return y


BOTTOM = 1300
HEADINGS = {"box": "QUÉ TRAE LA CAJA", "how": "CÓMO SE JUEGA", "play": "CÓMO SE JUEGA", "score": "CÓMO SE GANAN PUNTOS",
            "wow": "LO MÁS LLAMATIVO"}
WOW_LABEL = "LO MÁS LLAMATIVO"


def _steps(img, d, items, tip, y, accent, heading="CÓMO SE JUEGA"):
    """Lámina sin foto: ítems numerados grandes (para no repetir la foto de la caja ni usar la de otro juego)."""
    fnt = font(BOLD, 46)
    probe = ImageDraw.Draw(Image.new("RGB", CAROUSEL))
    blocks = [wrap(probe, it, fnt, 760) for it in items]
    tip_lines = wrap(probe, tip, font(BOLD, 40), 880) if tip else []
    h = 90 + sum(max(110, len(b) * 60 + 30) for b in blocks) + (len(tip_lines) * 52 + 40 if tip_lines else 0)
    top = y + 30 + max(0, (BOTTOM - y - 30 - h) // 2)
    _panel(img, top, top + h)
    d = ImageDraw.Draw(img)
    d.text((MARGIN + 20, top + 24), heading, font=font(IMPACT, 52), fill=accent)
    yy = top + 100
    for i, lines in enumerate(blocks, 1):
        d.ellipse((MARGIN + 20, yy, MARGIN + 100, yy + 80), fill=OLIVE_D, outline=accent, width=5)
        n = font(IMPACT, 54)
        d.text((MARGIN + 60 - d.textlength(str(i), font=n) / 2, yy + 6), str(i), font=n, fill=WARM)
        ty = yy + max(0, (80 - len(lines) * 60) // 2) + 4
        for line in lines:
            d.text((MARGIN + 130, ty), line, font=fnt, fill=WARM)
            ty += 60
        yy += max(110, len(lines) * 60 + 30)
    if tip_lines:
        d.line((MARGIN + 60, yy + 6, CAROUSEL[0] - MARGIN - 60, yy + 6), fill=OLIVE_L, width=3)
        _centered(d, tip, yy + 24, 40, accent, BOLD, width=880)


def game_slide(name, mode, theme, number=None, photo_index=0, product=None, avoid=()):
    """mode 'play' = cómo se juega + lo más llamativo (foto del juego armado en la mesa); 'wow' = lo más llamativo;
    'how' = cómo se juega; 'score' = puntaje; 'box' = qué trae la caja (ya no se usa). Devuelve None si faltan datos.
    avoid: fotos ya usadas en el carrusel (portada incluida); si no queda otra, la lámina va sin foto."""
    f = facts(name)
    if not f or not f.get("photos"):
        return None
    pals, accent = palette(theme, product)
    c1, c2 = pals[0 if mode in ("box", "play") else 1]
    img = gradient(CAROUSEL, c1, c2)
    _festive(img, name)
    y = _header(img, name, theme, number, f, accent)
    d = ImageDraw.Draw(img)
    items = {"box": f.get("components"), "how": f.get("how"), "play": f.get("how"), "score": f.get("score"),
             "wow": f.get("highlights")}[mode]
    if not items:
        return None
    tip = {"how": f.get("tip"), "score": f.get("score_tip"), "wow": f.get("wow_tip"),
           "play": f.get("highlight") or f.get("tip")}.get(mode)
    label = WOW_LABEL if mode == "play" and f.get("highlight") else None
    puzzle = name.lower().startswith("rompecabezas")
    photos = [p for p in f["photos"] if p not in avoid]
    if not photos:
        _steps(img, d, items, tip, y, accent, "CÓMO SE ARMA" if puzzle and mode == "play" else HEADINGS[mode])
        return img
    path = (photos or f["photos"])[min(photo_index, len(photos or f["photos"]) - 1)]
    heading = "CÓMO SE ARMA" if puzzle and mode == "play" else HEADINGS[mode]
    probe = ImageDraw.Draw(Image.new("RGB", CAROUSEL))
    tip_h = len(wrap(probe, tip, font(BOLD, 36), 900)) * 42 + 16 if tip else 0
    if label:
        tip_h += 60
    text_h = 78 + _bullets(probe, items, 0) + tip_h + 24
    card = _photo(path, (960, max(300, min(800, BOTTOM - y - 40 - text_h - 24))))
    top = y + 20 + max(0, (BOTTOM - y - 20 - card.height - 24 - text_h) // 2)
    blend(img, card, (CAROUSEL[0] - card.width) // 2, top)
    py = top + card.height + 24
    _panel(img, py, py + text_h)
    d = ImageDraw.Draw(img)
    d.text((MARGIN, py + 18), heading, font=font(IMPACT, 44), fill=accent)
    yy = _bullets(d, items, py + 78, accent=accent)
    if label:
        d.line((MARGIN + 40, yy + 4, CAROUSEL[0] - MARGIN - 40, yy + 4), fill=OLIVE_L, width=3)
        _centered(d, label, yy + 14, 34, WARM, IMPACT, width=900)
        yy += 60
    if tip:
        _centered(d, tip, yy + 2, 36, accent, BOLD, width=900)
    return img


def info_slide(heading, items, names, panel_index, theme, paths=None):
    """Panel informativo con fotos reales: en el primero se comparan las fotos de cada juego, en los otros la de la última."""
    fs = [facts(n) for n in names]
    if paths == []:  # sin foto propia: solo el texto, centrado
        pals, accent = palette(theme)
        img = gradient(CAROUSEL, *pals[panel_index % 2])
        _festive(img, heading)
        d = ImageDraw.Draw(img)
        logo(img, 36, 280)
        y = _centered(d, heading.upper(), 118, 62, WARM, stroke=6)
        _steps(img, d, items, None, y, accent, "EN LA CAJA")
        return img
    if not paths and not all(f and f.get("photos") for f in fs):
        return None
    paths = paths or ([f["photos"][0] for f in fs] if panel_index == 0 and len(fs) > 1 else
                      [fs[-1]["photos"][min(panel_index, len(fs[-1]["photos"]) - 1)]])
    pals, accent = palette(theme)
    c1, c2 = pals[panel_index % 2]
    img = gradient(CAROUSEL, c1, c2)
    _festive(img, heading)
    d = ImageDraw.Draw(img)
    logo(img, 36, 280)
    y = _centered(d, heading.upper(), 118, 62, WARM, stroke=6)
    probe = ImageDraw.Draw(Image.new("RGB", CAROUSEL))
    text_h = _bullets(probe, items, 0, size=38) + 60
    box = (960 if len(paths) == 1 else 460, max(380, min(820, BOTTOM - y - 40 - text_h - 24)))
    cards = [_photo(p, box) for p in paths]
    if len(cards) > 1:
        same = (max(c.width for c in cards) - 28, max(c.height for c in cards) - 28)
        cards = [_photo(p, box, same) for p in paths]
    ch = max(c.height for c in cards)
    top = y + 20 + max(0, (BOTTOM - y - 20 - ch - 24 - text_h) // 2)
    gap = 24
    x = (CAROUSEL[0] - sum(c.width for c in cards) - gap * (len(cards) - 1)) // 2
    for c in cards:
        blend(img, c, x, top + (ch - c.height) // 2)
        x += c.width + gap
    py = top + ch + 24
    _panel(img, py, py + text_h)
    d = ImageDraw.Draw(img)
    _bullets(d, items, py + 34, size=38, accent=accent)
    return img

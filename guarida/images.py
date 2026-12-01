"""Genera imágenes de marca (historias y carruseles) y las sube a catbox.moe.

Las imágenes se guardan en data/img/ y devuelven URLs públicas para Instagram.
"""
import io

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from guarida.common import session
from guarida.config import DATA, ROOT

OUT = DATA / "img"
BG, CARD, ACCENT, TEXT = "#1c1230", "#2a1d47", "#f5a524", "#ffffff"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
IMPACT = r"C:\Windows\Fonts\impact.ttf"


def title(draw, text, y, size, fill=TEXT, stroke="#1c1230", sw=10, width=1080, margin=60):
    """Título grueso con contorno, estilo sticker."""
    fnt = font(IMPACT, size)
    for line in wrap(draw, text, fnt, width - 2 * margin):
        tw = draw.textlength(line, font=fnt)
        draw.text(((width - tw) / 2, y), line, font=fnt, fill=fill, stroke_width=sw, stroke_fill=stroke)
        y += int(size * 1.15)
    return y


def sticker(img, px=14):
    """Agrega un borde blanco alrededor del recorte."""
    pad = px * 2
    big = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    big.paste(img, (pad, pad))
    alpha = big.getchannel("A").filter(ImageFilter.MaxFilter(px * 2 + 1))
    outline = Image.new("RGBA", big.size, (255, 255, 255, 0))
    outline.putalpha(alpha)
    outline = Image.composite(Image.new("RGBA", big.size, (255, 255, 255, 255)), outline, alpha)
    outline.alpha_composite(big)
    return outline
REG = r"C:\Windows\Fonts\segoeui.ttf"
CAROUSEL = (1080, 1350)
STORY = (1080, 1920)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def draw_text(draw, text, y, size, color=TEXT, bold=True, size_w=1080, margin=80):
    fnt = font(BOLD if bold else REG, size)
    for line in wrap(draw, text, fnt, size_w - 2 * margin):
        w = draw.textlength(line, font=fnt)
        draw.text(((size_w - w) / 2, y), line, font=fnt, fill=color)
        y += int(size * 1.25)
    return y


def fetch_photo(url):
    r = session().get(url.replace("-480-0", "-1024-1024"), timeout=60)
    r.raise_for_status()
    img = Image.open(io.BytesIO(r.content)).convert("RGBA")
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    return Image.alpha_composite(white, img).convert("RGB")


# Marca: marrón de la cueva, verde del troll, crema y naranja (colores de la tienda)
CAVE, CAVE_DARK = "#906643", "#5a3d24"
TROLL, TROLL_DARK = "#5d6e36", "#38441f"
CREAM, INK, ORANGE = "#f7f4ec", "#2a2820", "#d96a3f"
PALETTE = [(CAVE, CAVE_DARK), (TROLL, TROLL_DARK)]
# Temas de diseño: cada uno alterna dos degradés entre láminas. El plan rota entre ellos y las métricas dicen cuál rinde.
THEMES = {
    "clasico": PALETTE,
    "noche": [("#4a3a8a", "#1c1230"), ("#1f5a8a", "#0e2a45")],
    "fuego": [("#c2512d", "#7a2a12"), ("#8c2f39", "#4a1219")],
    "bosque": [("#2f8a78", "#164a40"), (TROLL, TROLL_DARK)],
}
LOGO = ROOT / "assets" / "logo.png"


def logo(img, y, width=520):
    """Logo blanco de la tienda centrado arriba."""
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((width, int(lg.height * width / lg.width)), Image.LANCZOS)
    img.paste(lg, ((img.width - lg.width) // 2, y), lg)
    return y + lg.height
_cutouts = {}


def gradient(size, c1, c2):
    w, h = size
    horiz = Image.linear_gradient("L").rotate(90, expand=True).resize(size)
    vert = Image.linear_gradient("L").resize(size)
    mask = ImageChops.add(horiz, vert, scale=2)
    return Image.composite(Image.new("RGB", size, c2), Image.new("RGB", size, c1), mask)


def cutout(photo):
    """Quita el fondo liso (blanco/negro) conectado a las esquinas."""
    key = id(photo)
    if key in _cutouts:
        return _cutouts[key]
    marker = (255, 0, 255)
    work = photo.copy()
    w, h = work.size
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(work, corner, marker, thresh=22)
    r, g, b = ImageChops.difference(work, Image.new("RGB", work.size, marker)).split()
    alpha = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)
    if sum(alpha.histogram()[255:]) < 0.15 * w * h:  # falló el recorte: usar la foto completa
        alpha = Image.new("L", work.size, 255)
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    rgba = photo.convert("RGBA")
    rgba.putalpha(alpha)
    rgba = rgba.crop(alpha.getbbox() or (0, 0, w, h))
    _cutouts[key] = rgba
    return rgba


def strip_badge(im):
    """Borra el cartel rosa ("NUEVO") que traen algunas fotos en la esquina superior."""
    px = im.load()
    w, h = im.size
    pts = [(x, y) for y in range(0, h // 4, 2) for x in range(0, w, 2)
           if px[x, y][3] > 200 and px[x, y][0] > 200 and px[x, y][1] < 30 and 80 < px[x, y][2] < 140]
    if len(pts) < 200:
        return im
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    if not (x1 - x0 < w * 0.35 and y1 - y0 < h * 0.2):
        return im
    im = im.copy()
    im.paste((0, 0, 0, 0), (x0 - 2, y0 - 2, x1 + 3, y1 + 3))
    return im


def load_photo(product):
    """Foto local del producto (assets/products/<slug>/). Prefiere la que tiene transparencia real."""
    return strip_badge(_load_photo(product))


def _load_photo(product):
    from guarida import assets
    folder = assets.DEST / assets.slug(product["url"])
    if not any(folder.glob("*.webp")):
        assets.download(product)
    files = sorted(folder.glob("*.webp"), key=lambda f: int(f.stem))
    best = None
    for f in files:
        im = Image.open(f).convert("RGBA")
        if im.getchannel("A").getextrema()[0] < 250:
            best = im
            break
    return best or Image.open(files[0]).convert("RGBA")


def _white_to_alpha(photo, erode=5):
    """Quita el fondo blanco exterior (y come el borde para evitar halos), respetando la transparencia previa."""
    rgb = Image.alpha_composite(Image.new("RGBA", photo.size, (255, 255, 255, 255)), photo).convert("RGB")
    marker = (255, 0, 255)
    work = rgb.copy()
    w, h = work.size
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(work, corner, marker, thresh=14)
    r, g, b = ImageChops.difference(work, Image.new("RGB", work.size, marker)).split()
    alpha = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)
    if erode == 5 and sum(alpha.histogram()[255:]) < 0.15 * w * h:
        alpha = Image.new("L", work.size, 255)
    alpha = alpha.filter(ImageFilter.MinFilter(erode)).filter(ImageFilter.GaussianBlur(1))
    out = photo.copy()
    out.putalpha(ImageChops.multiply(alpha, photo.getchannel("A")))
    return out


def tighten(photo, margin=0.04):
    """Producto sin fondo, recortado a su contorno y centrado en un cuadrado transparente."""
    has_alpha = photo.getchannel("A").getextrema()[0] < 250
    photo = _white_to_alpha(photo, 3 if has_alpha else 5)
    box = photo.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox() or (0, 0, *photo.size)
    photo = photo.crop(box)
    side = int(max(photo.size) * (1 + 2 * margin))
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(photo, ((side - photo.width) // 2, (side - photo.height) // 2))
    return sq


def tile(photo, size, angle=0):
    """Producto recortado y cuadrado (RGBA), listo para pegar sobre el fondo."""
    ph = tighten(photo).resize((size, size), Image.LANCZOS)
    if angle:
        ph = ph.rotate(angle, expand=True, resample=Image.BICUBIC)
    return ph


def blend(canvas, ph, x, y):
    canvas.paste(ph, (x, y), ph)


def photo_box(canvas, photo, box, idx=0):
    x, y, w, h = box
    size = min(w, h)
    ph = tile(photo, size, (-2, 2, -1.5, 2.5)[idx % 4])
    blend(canvas, ph, x + (w - ph.width) // 2, y + (h - ph.height) // 2)


def base(size):
    img = Image.new("RGB", size, BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, size[0], 14), fill=ACCENT)
    return img, d


def brand(d, size, y):
    draw_text(d, "LA GUARIDA DEL TROLL", y, 34, ACCENT, size_w=size[0])


def carousel_slides(name, photo):
    slides = []
    w, h = CAROUSEL

    img, d = base(CAROUSEL)
    brand(d, CAROUSEL, 60)
    photo_box(img, photo, (140, 150, 800, 800))
    y = draw_text(d, name, 880, 62)
    draw_text(d, "Deslizá para ver más 👉".replace(" 👉", " →"), y + 20, 38, ACCENT, False)
    slides.append(img)

    img, d = base(CAROUSEL)
    brand(d, CAROUSEL, 60)
    draw_text(d, "¿Plan para el finde?", 330, 80, ACCENT)
    draw_text(d, "Mesa + amigos + " + name, 470, 70)
    draw_text(d, "Tu noche de juegos, resuelta.", 800, 46, TEXT, False)
    slides.append(img)

    img, d = base(CAROUSEL)
    brand(d, CAROUSEL, 60)
    draw_text(d, "10% OFF", 330, 190, ACCENT)
    draw_text(d, "pagando por transferencia o en efectivo", 600, 54)
    draw_text(d, "Un regalito del troll 😈".replace(" 😈", ""), 880, 44, TEXT, False)
    slides.append(img)

    img, d = base(CAROUSEL)
    brand(d, CAROUSEL, 60)
    draw_text(d, "3 CUOTAS", 330, 170, ACCENT)
    draw_text(d, "sin interés con tarjeta de crédito", 580, 54)
    draw_text(d, "(el 10% off es solo por transferencia o efectivo)", 800, 36, TEXT, False)
    slides.append(img)

    img, d = base(CAROUSEL)
    brand(d, CAROUSEL, 60)
    photo_box(img, photo, (240, 150, 600, 600))
    y = draw_text(d, "Envíos a todo el país", 800, 62, ACCENT)
    y = draw_text(d, "Retiro en Maipú, Mendoza", y + 10, 44, TEXT, False)
    draw_text(d, "Link en la bio · @guaridadeltroll", y + 30, 44)
    slides.append(img)
    return slides


def draw_text_in(draw, text, x, y, w, size, color=TEXT):
    fnt = font(BOLD, size)
    for line in wrap(draw, text, fnt, w)[:2]:
        tw = draw.textlength(line, font=fnt)
        draw.text((x + (w - tw) / 2, y), line, font=fnt, fill=color)
        y += int(size * 1.2)


def single_slide(name, photo, idx=0):
    """Un juego por lámina: producto grande sobre marrón (cueva) o verde (troll), alternando."""
    c1, c2 = PALETTE[idx % len(PALETTE)]
    img = gradient(CAROUSEL, c1, c2)
    d = ImageDraw.Draw(img)
    logo(img, 40, 380)
    blend(img, tile(photo, 960), 60, 150)
    fnt = font(IMPACT, 74)
    lines = wrap(d, name.upper(), fnt, 960)[:2]
    y = 1290 - 82 * len(lines)
    for line in lines:
        tw = d.textlength(line, font=fnt)
        d.text(((CAROUSEL[0] - tw) / 2, y), line, font=fnt, fill=CREAM, stroke_width=8, stroke_fill=INK)
        y += 82
    return img


def party_slides(products):
    """Carrusel de varios juegos: portada, láminas de 4 juegos, pagos y cierre."""
    w, h = CAROUSEL
    photos = [load_photo(p) for p in products]
    slides = []

    img = gradient(CAROUSEL, TROLL, TROLL_DARK)
    d = ImageDraw.Draw(img)
    y = logo(img, 40, 380)
    y = title(d, "PARTY GAMES", y + 20, 150, CREAM, INK, 10)
    title(d, "¿CUÁL ES TU FAVORITO?", y, 66, "#ffb98f", INK, 8)
    spots = [(10, 440, 380), (350, 420, 380), (690, 440, 380), (110, 800, 440), (530, 800, 440)]
    for ph, (sx, sy, size) in zip(photos[:5], spots):
        blend(img, tile(ph, size), sx, sy)
    title(d, "DESLIZÁ PARA VER MÁS →", 1265, 50, CREAM, INK, 7)
    slides.append(img)

    for i, (p, ph) in enumerate(zip(products[:3], photos[:3])):
        slides.append(single_slide(p["name"], ph, i))

    slides.extend(carousel_slides_tail(photos[0]))
    return slides


def carousel_slides_tail(photo):
    out = []
    img = gradient(CAROUSEL, CAVE, CAVE_DARK)
    d = ImageDraw.Draw(img)
    y = logo(img, 200, 760)
    y = title(d, "¿CUÁL ES TU FAVORITO?", y + 90, 120, CREAM, INK, 10)
    y = title(d, "CONTANOS EN COMENTARIOS", y + 20, 58, "#ffb98f", INK, 7)
    y = title(d, "ENVÍOS A TODO EL PAÍS", y + 80, 62, CREAM, INK, 7)
    title(d, "LINK EN LA BIO · @GUARIDADELTROLL", y + 50, 44, "#ffb98f", INK, 6)
    out.append(img)
    return out


def story_image(name, photo):
    img, d = base(STORY)
    brand(d, STORY, 150)
    draw_text(d, "¿Qué jugamos hoy?", 260, 90, ACCENT, size_w=STORY[0])
    photo_box(img, photo, (110, 480, 860, 860))
    y = draw_text(d, name, 1400, 70, size_w=STORY[0])
    draw_text(d, "10% OFF por transferencia o efectivo", y + 30, 44, ACCENT, False, STORY[0])
    draw_text(d, "Link en la bio", 1740, 52, TEXT, True, STORY[0])
    return img


def upload(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    img.save(path, "JPEG", quality=92)
    with open(path, "rb") as f:
        r = session().post(
            "https://catbox.moe/user/api.php",
            data={"reqtype": "fileupload"},
            files={"fileToUpload": (name, f, "image/jpeg")},
            timeout=120,
        )
    r.raise_for_status()
    url = r.text.strip()
    if not url.startswith("https://"):
        raise RuntimeError(f"catbox: {url}")
    return url

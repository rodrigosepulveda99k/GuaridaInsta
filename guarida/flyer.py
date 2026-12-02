"""Flyer del local para cerrar publicaciones o pegar en comentarios.

  python -m guarida.flyer   # genera data/img/flyer_local.jpg
"""
from PIL import Image, ImageDraw

from guarida import images
from guarida.images import CAROUSEL, CAVE, CAVE_DARK, CREAM, INK, ORANGE, TROLL, TROLL_DARK, font, IMPACT, BOLD


def centered(d, text, y, size, fill=CREAM, stroke=INK, sw=8, face=IMPACT):
    fnt = font(face, size)
    tw = d.textlength(text, font=fnt)
    d.text(((CAROUSEL[0] - tw) / 2, y), text, font=fnt, fill=fill, stroke_width=sw if stroke else 0, stroke_fill=stroke)
    return y + int(size * 1.2)


def flyer(opened=False):
    img = images.gradient(CAROUSEL, CAVE, CAVE_DARK)
    d = ImageDraw.Draw(img)
    # entrada de cueva: arco oscuro con borde verde
    arch = (110, 330, 970, 1300)
    d.rounded_rectangle((arch[0] - 16, arch[1] - 16, arch[2] + 16, 1800), radius=446, fill=TROLL)
    d.rounded_rectangle((arch[0], arch[1], arch[2], 1800), radius=430, fill="#2a1a0e")
    images.logo(img, 70, 640)
    if opened:
        y = centered(d, "YA ABRIMOS", 410, 110)
        y = centered(d, "NUEVO", y - 5, 220, ORANGE, INK, 12)
        y = centered(d, "LOCAL", y - 45, 220, ORANGE, INK, 12)
        y -= 40
    else:
        y = centered(d, "ABRIMOS EL", 420, 90)
        y = centered(d, "12/12", y - 10, 280, ORANGE, INK, 12)
        y = centered(d, "NUEVO LOCAL", y + 5, 80, CREAM)
    d.line((300, y + 25, 780, y + 25), fill=TROLL, width=8)
    if opened:
        y = centered(d, "Paseo Alta Italia · Local 12", y + 50, 50, CREAM, None, face=BOLD)
        y = centered(d, "Lun a jue 18 a 21 h · Vie hasta 23 h", y + 4, 36, "#f2d58a", None, face=BOLD)
        centered(d, "Sáb 10 a 23 h · Dom cerrado", y - 6, 36, "#f2d58a", None, face=BOLD)
    else:
        y = centered(d, "Paseo Alta Italia", y + 55, 62, CREAM, None, face=BOLD)
        y = centered(d, "Local 12", y - 5, 62, CREAM, None, face=BOLD)
    centered(d, "@guaridadeltroll", 1235, 46, "#f2d58a", None, face=BOLD)
    return img


if __name__ == "__main__":
    images.OUT.mkdir(parents=True, exist_ok=True)
    flyer().save(images.OUT / "flyer_local.jpg", "JPEG", quality=92)
    print(images.OUT / "flyer_local.jpg")

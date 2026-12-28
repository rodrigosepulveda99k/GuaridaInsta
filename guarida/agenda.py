"""Agenda semanal de la tarde de juegos (enero 2027): borrador de láminas + caption.

  python -m guarida.agenda   # genera data/eventos/agenda-enero-2027/
Los diseños de Python son base: lo que se publica es lo diseñado y aprobado en Canva.
"""
import datetime as dt

from PIL import Image, ImageDraw

from guarida import images
from guarida.content import local_line
from guarida.images import CAROUSEL, STORY, BOLD, IMPACT, font
from guarida.slides import CHARCOAL, GOLD, OLIVE_D, OLIVE_L, WARM

OUT = images.DATA / "eventos" / "agenda-enero-2027"

PRICE = "$5.000 por persona"
DIAS = [
    ("LUN", "19 h", "Aprendemos a jugar Flip 7", "2x1"),
    ("MAR", "19 h", "Póquer de Bichos", ""),
    ("MIÉ", "", "Miércoles libre", "gratis"),
    ("JUE", "19 h", "Carcassonne", ""),
    ("VIE", "20 h", "Euro Catan", ""),
]

CAPTION = f"""🎲 ¡Una semana de juegos en la Guarida! 🎲

Cada semana tenemos una mesa armada para que vengas, aprendas y juegues.

🔹 Lunes, 19 h: aprendemos a jugar Flip 7. Y los lunes es 2x1.
🔹 Martes, 19 h: Póquer de Bichos. Mentir está permitido 🐛
🔹 Miércoles libre: elegí lo que quieras de la ludoteca. Es gratis.
🔹 Jueves, 19 h: Carcassonne. Armá el mapa y conquistá ciudades.
🔹 Viernes, 20 h: Euro Catan.

🎮 Tenés acceso a toda nuestra ludoteca y consumición (gaseosas y snacks).
👥 Podés venir solo o con amigos
🚪 Sin reserva: por orden de llegada. ¡Lugares limitados!
💸 Desde enero, {PRICE} (lunes 2x1 · miércoles gratis).

{local_line(dt.date(2027, 1, 4))}

¿Qué día te copa más? Contanos y etiquetá a quien se suma 👇
.
.
.
#juegosdemesa #guaridadeltroll #juegosdemesamendoza #mendoza #maipu #boardgames #juegosdemesaargentina #flip7 #carcassonne #catan
"""


def _c(d, text, y, size, fill, face=IMPACT, w=1080):
    f = font(face, size)
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    return y + int(size * 1.2)


def cover():
    img = Image.new("RGB", CAROUSEL, OLIVE_D)
    d = ImageDraw.Draw(img)
    images.logo(img, 150, 460)
    y = _c(d, "TARDE DE", 560, 120, WARM)
    y = _c(d, "JUEGOS", y - 30, 190, GOLD)
    y = _c(d, "Agenda semanal de enero", y + 20, 54, WARM, BOLD)
    d.line((340, y + 20, 740, y + 20), fill=OLIVE_L, width=6)
    _c(d, "Sin reserva · por orden de llegada", y + 60, 40, WARM, BOLD)
    return img


def agenda():
    img = Image.new("RGB", CAROUSEL, CHARCOAL)
    d = ImageDraw.Draw(img)
    y = _c(d, "CADA SEMANA EN LA GUARIDA", 90, 62, GOLD)
    y += 30
    for dia, hora, juego, tag in DIAS:
        d.rounded_rectangle((70, y, 1010, y + 150), radius=26, fill=OLIVE_D)
        d.text((100, y + 22), dia, font=font(IMPACT, 64), fill=GOLD)
        d.text((100, y + 92), hora or "todo el día", font=font(BOLD, 34), fill=WARM)
        d.text((290, y + 28), juego, font=font(BOLD, 44 if len(juego) < 20 else 38), fill=WARM)
        if tag:
            tw = d.textlength(tag.upper(), font=font(IMPACT, 40))
            d.rounded_rectangle((290, y + 92, 290 + tw + 36, y + 138), radius=22, fill=GOLD)
            d.text((308, y + 92), tag.upper(), font=font(IMPACT, 40), fill=CHARCOAL)
        y += 170
    _c(d, f"Desde enero: {PRICE}", y + 10, 40, WARM, BOLD)
    _c(d, "Lunes 2x1 · Miércoles gratis", y + 62, 36, OLIVE_L, BOLD)
    _c(d, "Local 12 · Paseo Alta Italia · @guaridadeltroll", 1260, 32, WARM, BOLD)
    return img


DETALLE = {
    "LUN": ("LUNES", "Aprendemos a jugar", "FLIP 7", "Te lo explicamos en la mesa", "Lunes 2x1"),
    "MAR": ("MARTES", "Esta noche", "PÓQUER DE BICHOS", "Mentir está permitido", ""),
    "MIÉ": ("MIÉRCOLES", "Miércoles libre", "ELEGÍ VOS", "Cualquier juego de la ludoteca", "Gratis"),
    "JUE": ("JUEVES", "Armamos el mapa", "CARCASSONNE", "Colocá fichas y conquistá", ""),
    "VIE": ("VIERNES", "Cierre de semana", "EURO CATAN", "Comerciá, construí y ganá", ""),
}


def dia(i):
    d_, hora, juego, tag = DIAS[i]
    nombre, arriba, grande, abajo, extra = DETALLE[d_]
    img = Image.new("RGB", CAROUSEL, OLIVE_D if i % 2 == 0 else CHARCOAL)
    d = ImageDraw.Draw(img)
    images.logo(img, 150, 460)
    _c(d, nombre, 330, 150, GOLD)
    y = _c(d, arriba, 540, 52, WARM, BOLD)
    size = 120 if len(grande) < 10 else 86 if len(grande) < 14 else 70
    y = _c(d, grande, y + 10, size, WARM)
    y = _c(d, abajo, y + 20, 42, OLIVE_L, BOLD)
    hora_txt = f"{hora}" if hora else "Todo el día"
    pill = f"{hora_txt}" + (f" · {extra}" if extra else "")
    f = font(IMPACT, 54)
    tw = d.textlength(pill, font=f)
    d.rounded_rectangle(((1080 - tw) / 2 - 40, y + 50, (1080 + tw) / 2 + 40, y + 150), radius=50, fill=GOLD)
    d.text(((1080 - tw) / 2, y + 62), pill, font=f, fill=CHARCOAL)
    _c(d, "Sin reserva · por orden de llegada", y + 200, 38, WARM, BOLD)
    _c(d, "Local 12 · Paseo Alta Italia · @guaridadeltroll", 1230, 32, WARM, BOLD)
    return img


def story():
    img = Image.new("RGB", STORY, OLIVE_D)
    d = ImageDraw.Draw(img)
    y = _c(d, "TARDE DE JUEGOS", 330, 110, GOLD)
    y += 40
    for dia, hora, juego, tag in DIAS:
        txt = f"{dia} {hora}".strip()
        _c(d, txt, y, 54, GOLD, IMPACT)
        y = _c(d, juego + (f" · {tag}" if tag else ""), y + 62, 40, WARM, BOLD) + 24
    _c(d, "Sin reserva · por orden de llegada", y + 20, 38, WARM, BOLD)
    _c(d, "Local 12, Paseo Alta Italia", 1420 - 90, 38, GOLD, BOLD)
    return img


GANCHOS = [
    "🎲 ¡Una semana de juegos en la Guarida! 🎲",
    "📅 ¿Ya tenés plan para esta semana?",
    "🃏 Lunes de Flip 7, martes de Póquer de Bichos…",
    "🏰 ¿Un jueves de Carcassonne?",
    "🎯 Todas las semanas hay mesa en la Guarida",
    "🐛 Mentir está permitido: Póquer de Bichos los martes",
    "🔥 Lunes 2x1 y miércoles gratis",
    "🧩 Aprendé un juego nuevo cada semana",
    "🌟 Tu semana de juegos empieza acá",
    "🎉 Viernes de Catan con amigos",
    "👋 Venís solo o con amigos, siempre hay mesa",
]


def extras():
    """Carrusel de la agenda cada 3 días en enero de 2027 (calendar_extras.json); los otros posts siguen igual."""
    import json
    out = []
    rel = OUT.relative_to(images.ROOT).as_posix() + "/canva"
    for i, g in enumerate(GANCHOS):
        d = dt.date(2027, 1, 1) + dt.timedelta(days=3 * i)
        out.append({"date": d.isoformat(), "slot": "agenda", "kind": "agenda",
                    "caption": CAPTION.replace(CAPTION.split("\n", 1)[0], g, 1),
                    "slides": [f"{rel}/slide_1.jpg", f"{rel}/slide_2.jpg"]})
    (images.DATA / "calendar_extras.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cover().save(OUT / "slide_1.jpg", "JPEG", quality=92)
    agenda().save(OUT / "slide_2.jpg", "JPEG", quality=92)
    story().save(OUT / "story_1.jpg", "JPEG", quality=92)
    for i in range(len(DIAS)):
        dia(i).save(OUT / f"dia_{i + 1}_{DIAS[i][0].lower()}.jpg", "JPEG", quality=92)
    (OUT / "caption.txt").write_text(CAPTION, encoding="utf-8")
    extras()
    print(OUT)

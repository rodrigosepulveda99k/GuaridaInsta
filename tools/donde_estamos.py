from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "img" / "donde-estamos.jpg"
BG, CREAM, ACCENT = "#53672C", "#F5F2E8", "#A6A66B"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
REG = r"C:\Windows\Fonts\segoeui.ttf"


def center(d, text, y, size, color, bold=True):
    f = ImageFont.truetype(BOLD if bold else REG, size)
    d.text(((1080 - d.textlength(text, font=f)) / 2, y), text, font=f, fill=color)


img = Image.new("RGB", (1080, 1350), BG)
d = ImageDraw.Draw(img)

logo = Image.open(ROOT / "assets" / "logo.png").convert("RGBA")
w = 460
logo = logo.resize((w, int(logo.height * w / logo.width)))
img.paste(logo, ((1080 - w) // 2, 230), logo)

center(d, "¿DÓNDE ESTAMOS?", 520, 84, CREAM)
d.rounded_rectangle((340, 685, 740, 693), 4, fill=ACCENT)
center(d, "LOCAL 12", 740, 120, ACCENT)
center(d, "Paseo Alta Italia", 900, 64, CREAM)
center(d, "Maipú, Mendoza", 985, 52, CREAM, bold=False)
center(d, "Cómo llegar:", 1110, 44, ACCENT)
center(d, "maps.app.goo.gl/QnMw251cChDjv7zm7", 1175, 40, CREAM, bold=False)

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, quality=95)
print(OUT, img.size)


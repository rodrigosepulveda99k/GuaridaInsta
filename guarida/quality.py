"""Validador de calidad de una publicación antes de salir a Instagram.

Chequeos determinísticos (formato, imágenes, precio y stock vigentes, textos desactualizados).
Los errores bloquean la publicación; los avisos solo se informan.

  python -m guarida.quality --date 2026-12-05 [--live]
  python -m guarida.quality --all
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date as Date

from PIL import Image

from guarida.common import get_logger
from guarida.config import DATA, ROOT

CAL = DATA / "calendar.json"
MAX_CAPTION, MAX_TAGS, MAX_BYTES, SIZE = 2200, 30, 8 * 1024 * 1024, (1080, 1350)
LINE = re.compile(r"🛒 (.+?)(?: – \$([\d.]+))?: (https?://\S+)")
BAD_TEXT = re.compile(r"\bNone\b|\bnan\b|\{|\}|undefined", re.I)
# Colores que desentonan con la marca (verde/marrón/dorado); ver ERRORES.md
OFF_PALETTE = {"durazno/rosado #ffb98f": (255, 185, 143), "bordó #8E1B2B": (142, 27, 43), "bordó #6E1522": (110, 21, 34),
               "rojo #8c2f39": (140, 47, 57), "naranja fuerte #c2512d": (194, 81, 45), "azul #1f5a8a": (31, 90, 138),
               "violeta #4a3a8a": (74, 58, 138), "verde agua #2f8a78": (47, 138, 120), "verde pino #1F5236": (31, 82, 54)}
GENERIC = re.compile(r"(?i)una gran opci[oó]n|ideal para|perfecto para|pasar un buen rato|no te lo pierdas|"
                     r"para toda la familia y amigos|divertido para todos")
MIN_INTRO = 90  # caracteres del párrafo que cuenta qué es el juego
log = get_logger("quality", DATA / "quality.log").info


def off_palette(im: Image.Image, tol: int = 4, min_px: int = 200) -> list[str]:
    """Colores prohibidos presentes en la lámina (reducida sin mezclar colores). Tolerancia baja: el texto de la
    plantilla usa el color exacto, mientras que las fotos de producto solo rozan algún píxel parecido."""
    data = im.convert("RGB").resize((SIZE[0] // 2, SIZE[1] // 2), Image.NEAREST).tobytes()
    reds, greens, blues = data[0::3], data[1::3], data[2::3]
    found = []
    for name, (r, g, b) in OFF_PALETTE.items():
        hits = sum(1 for x, y, z in zip(reds, greens, blues) if abs(x - r) <= tol and abs(y - g) <= tol and abs(z - b) <= tol)
        if hits >= min_px:
            found.append(name)
    return found


def check_copy(cap: str) -> list[tuple[str, str]]:
    """Narración: debe contar algo concreto y con energía, no frases de relleno."""
    out: list[tuple[str, str]] = []
    paras = [p.strip() for p in cap.split("\n\n") if p.strip()]
    intro = paras[1] if len(paras) > 1 else ""
    if intro and len(intro) < MIN_INTRO:
        out.append(("error", f"la narración es muy corta ({len(intro)} caracteres, mínimo {MIN_INTRO})"))
    if intro and not re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", intro):
        out.append(("aviso", "la narración no tiene ningún emoji (queda fría)"))
    if GENERIC.search(cap):
        out.append(("aviso", f"frase genérica: «{GENERIC.search(cap).group(0)}»"))
    return out


def check_static(entry: dict, calendar: list[dict] | None = None) -> list[tuple[str, str]]:
    """Lista de (nivel, mensaje); nivel 'error' o 'aviso'."""
    out: list[tuple[str, str]] = []
    cap, slides = entry.get("caption") or "", entry.get("slides") or []
    if not cap.strip():
        out.append(("error", "caption vacío"))
    if len(cap) > MAX_CAPTION:
        out.append(("error", f"caption de {len(cap)} caracteres (máx {MAX_CAPTION})"))
    if len(re.findall(r"#\w+", cap)) > MAX_TAGS:
        out.append(("error", f"más de {MAX_TAGS} hashtags"))
    if BAD_TEXT.search(cap):
        out.append(("error", "el caption tiene texto sin resolver (None/nan/llaves)"))
    if not 2 <= len(slides) <= 10:
        out.append(("error", f"{len(slides)} láminas (Instagram permite 2 a 10)"))
    for rel in slides:
        p = ROOT / rel
        if not p.exists():
            out.append(("error", f"falta la lámina {rel}"))
            continue
        if p.stat().st_size > MAX_BYTES:
            out.append(("error", f"{rel} pesa más de 8 MB"))
        with Image.open(p) as im:
            if im.size != SIZE:
                out.append(("error", f"{rel} mide {im.size}, esperado {SIZE}"))
            else:
                for name in off_palette(im):
                    out.append(("error", f"{rel} usa un color fuera de la paleta: {name}"))
    try:
        day = Date.fromisoformat(entry["date"])
    except (KeyError, ValueError):
        day = None
    if day:
        before = day < Date(day.year, 12, 12)
        if "Abrimos local el 12/12" in cap and not before:
            out.append(("error", "el caption dice que el local abre el 12/12 pero esa fecha ya pasó"))
        if "Ya estamos en Paseo Alta Italia" in cap and before:
            out.append(("aviso", "el caption dice 'ya estamos' antes de la apertura"))
    if entry.get("kind") not in ("catan", "agenda") and not LINE.search(cap):
        out.append(("aviso", "el caption no tiene links de producto"))
    if entry.get("kind") not in ("catan", "agenda"):
        out += check_copy(cap)
    if calendar and any(o.get("date") != entry.get("date") and o.get("caption") == cap for o in calendar):
        out.append(("aviso", "caption repetido en otro día"))
    return out


def check_live(entry: dict, fetch=None) -> list[tuple[str, str]]:
    """Compara precio y stock del caption con la tienda en este momento."""
    if fetch is None:
        from guarida.catalog import parse_product as fetch
    out: list[tuple[str, str]] = []
    for name, price, url in LINE.findall(entry.get("caption") or ""):
        url = url.rstrip(".,")
        try:
            p = fetch(url)
        except Exception as e:
            out.append(("aviso", f"no pude consultar «{name}» ({url}): {e}"))
            continue
        if not p.get("in_stock"):
            # Sin stock igual se puede promocionar (se encarga o se repone): solo se avisa.
            out.append(("aviso", f"«{name}» está sin stock en la tienda ({url})"))
        if p.get("price") and price:
            now = f"{int(float(p['price'])):,}".replace(",", ".")
            if now != price:
                out.append(("error", f"«{name}» tiene el precio desactualizado: el post dice ${price} y la tienda "
                                     f"${now} ({url})"))
    return out


def validate(entry: dict, calendar: list[dict] | None = None, live: bool = False, fetch=None):
    issues = check_static(entry, calendar)
    if live:
        issues += check_live(entry, fetch)
    return issues


def foreign_photos() -> list[str]:
    """Fotos de láminas que vienen de la carpeta de OTRO juego (ej. el Coffee Rush original en Invierno); ver ERRORES.md."""
    from guarida import content, slides
    slides.facts("")  # carga las fichas
    out = []
    for name, f in sorted((slides._facts or {}).items()):
        try:
            slug = re.search(r"/productos/([^/]+)/", content.find(name)["url"]).group(1)
        except (KeyError, AttributeError):
            continue
        for ph in f.get("photos", []):
            parts = ph.split("/")
            if len(parts) > 2 and parts[1] in ("products", "gallery") and parts[2] != slug:
                out.append(f"{name}: usa {ph}, que es de otro juego")
    return out


def photo_style(product) -> str:
    """'recorte' si la foto tiene fondo liso (caja sola) o 'escena' si es una foto con fondo (arte suelto, ambiente)."""
    from guarida import images
    ph = images.load_photo(product)
    alpha = images._white_to_alpha(ph, 3 if ph.getchannel("A").getextrema()[0] < 250 else 5).getchannel("A")
    removed = sum(alpha.point(lambda v: 255 if v < 128 else 0).histogram()[255:]) / (alpha.width * alpha.height)
    return "recorte" if removed >= 0.02 else "escena"


def mixed_covers(dates: set[str]) -> list[str]:
    """Portadas con varias fotos que mezclan cajas recortadas con fotos con fondo: se ven desprolijas (ERRORES.md)."""
    from guarida import content, plan
    out = []
    for e in plan.ENTRIES:
        d = f"{plan.YEAR}-12-{e['day']:02d}"
        names = e.get("cover") or e["products"]
        if d not in dates or e["kind"] == "catan" or len(names) < 2:
            continue
        styles = {n: photo_style(content.find(n)) for n in names}
        if len(set(styles.values())) > 1:
            odd = [n for n, st in styles.items() if st == "escena"]
            out.append(f"{d}: la portada mezcla cajas recortadas con fotos con fondo ({', '.join(odd)})")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--live", action="store_true", help="también compara precio y stock con la tienda")
    args = ap.parse_args(argv)
    cal = json.loads(CAL.read_text(encoding="utf-8"))
    entries = cal if args.all else [e for e in cal if e["date"] == (args.date or Date.today().isoformat())]
    errors = 0
    for msg in foreign_photos():
        print(f"fichas [error] {msg}")
        errors += 1
    for msg in mixed_covers({e["date"] for e in entries}):
        print(f"portada [error] {msg}")
        errors += 1
    for e in entries:
        for level, msg in validate(e, cal, args.live):
            print(f"{e['date']} [{level}] {msg}")
            errors += level == "error"
    print(f"{len(entries)} publicaciones revisadas, {errors} errores")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

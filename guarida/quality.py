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
LINE = re.compile(r"🛒 .+? – \$([\d.]+): (https?://\S+)")
BAD_TEXT = re.compile(r"\bNone\b|\bnan\b|\{|\}|undefined", re.I)
log = get_logger("quality", DATA / "quality.log").info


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
    if entry.get("kind") != "catan" and not LINE.search(cap):
        out.append(("aviso", "el caption no tiene links de producto con precio"))
    if calendar and any(o.get("date") != entry.get("date") and o.get("caption") == cap for o in calendar):
        out.append(("aviso", "caption repetido en otro día"))
    return out


def check_live(entry: dict, fetch=None) -> list[tuple[str, str]]:
    """Compara precio y stock del caption con la tienda en este momento."""
    if fetch is None:
        from guarida.catalog import parse_product as fetch
    out: list[tuple[str, str]] = []
    for price, url in LINE.findall(entry.get("caption") or ""):
        url = url.rstrip(".,")
        try:
            p = fetch(url)
        except Exception as e:
            out.append(("aviso", f"no pude consultar {url} ({e})"))
            continue
        if not p.get("in_stock"):
            out.append(("error", f"sin stock: {p.get('name') or url}"))
        if p.get("price") and f"{int(float(p['price'])):,}".replace(",", ".") != price:
            out.append(("error", f"precio desactualizado de {p.get('name')}: caption ${price}, tienda ${float(p['price']):,.0f}"))
    return out


def validate(entry: dict, calendar: list[dict] | None = None, live: bool = False, fetch=None):
    issues = check_static(entry, calendar)
    if live:
        issues += check_live(entry, fetch)
    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--live", action="store_true", help="también compara precio y stock con la tienda")
    args = ap.parse_args(argv)
    cal = json.loads(CAL.read_text(encoding="utf-8"))
    entries = cal if args.all else [e for e in cal if e["date"] == (args.date or Date.today().isoformat())]
    errors = 0
    for e in entries:
        for level, msg in validate(e, cal, args.live):
            print(f"{e['date']} [{level}] {msg}")
            errors += level == "error"
    print(f"{len(entries)} publicaciones revisadas, {errors} errores")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

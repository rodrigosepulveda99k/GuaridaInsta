"""Completa la planilla de carga masiva de Mercado Libre con el catálogo de Tienda Nube.

  python -m guarida.meli_sheet "C:\\ruta\\Publicar-....xlsx" [--out salida.xlsx] [--skip Salem]

El precio se calcula para recibir el precio de la tienda después de un cargo del 15%: precio / 0.85, redondeado hacia
arriba a los $100. No toca la hoja de ayuda ni las columnas de fórmulas.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from difflib import SequenceMatcher
from pathlib import Path

from guarida.config import DATA, ROOT
from guarida.suppliers import STATE, norm

FEE = 0.15
SHEET = "Juegos de Mesa y Cartas"
FIRST_ROW = 7
URL = re.compile(r"https?://\S+|www\.\S+")
EMOJI = re.compile("[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]")
# Esta planilla es solo de "Juegos de Mesa y Cartas"; los rompecabezas van en la planilla de su propia categoría
OTHER_CATEGORY = re.compile(r"(?i)rompecabezas")
SAMPLE_NOTE = re.compile(r"\s*Unidad de muestra[^.]*\.?", re.I)
ENGLISH = {"7 wonders edicion estandar"}
# Marca real del producto; lo que no figura acá se completa con la editorial de las listas de proveedores o "Genérico"
BRAND_RULES = [
    (r"7 wonders", "Repos Production"), (r"agricola|patchwork", "Lookout Games"), (r"akropolis|quoridor|take time", "Gigamic"),
    (r"alhambra", "Queen Games"), (r"ark nova", "Capstone Games"), (r"aventureros al tren|heat", "Days of Wonder"),
    (r"azul|evergreen", "Next Move Games"), (r"brass", "Roxley Games"), (r"brick like this", "LEGO"),
    (r"carcassonne", "Hans im Glück"), (r"^catan", "Catan"), (r"codigo secreto", "Czech Games Edition"),
    (r"dixit|harmonies", "Libellud"), (r"splendor", "Space Cowboys"), (r"exploding kittens|zombie kittens", "Exploding Kittens"),
    (r"unstable unicorns", "Unstable Games"), (r"unmatched", "Restoration Games"), (r"wingspan|wyrmspan", "Stonemaier Games"),
    (r"sagrada", "Floodgate Games"), (r"hanabi", "Abacusspiele"), (r"hive", "Gen42 Games"), (r"king of tok", "IELLO"),
    (r"skull king", "Grandpa Beck's Games"), (r"sushi go", "Gamewright"), (r"magic maze", "Sit Down!"),
    (r"flip 7|hues and cues", "The OP Games"), (r"terraforming mars", "FryxGames"), (r"mansiones de la locura", "Fantasy Flight Games"),
    (r"guerra del anillo", "Ares Games"), (r"zombicide", "CMON"), (r"one night ultimate", "Bézier Games"),
    (r"everdell", "Starling Games"), (r"doomlings", "Doomlings"),
]
SAMPLE_NOTE = re.compile(r"\s*Unidad de muestra[^.]*\.?", re.I)
ENGLISH = {"7 wonders edicion estandar"}
# Marca real del producto; lo que no figura acá se completa con la editorial de las listas de proveedores o "Genérico"
BRAND_RULES = [
    (r"7 wonders", "Repos Production"), (r"agricola|patchwork", "Lookout Games"), (r"akropolis|quoridor|take time", "Gigamic"),
    (r"alhambra", "Queen Games"), (r"ark nova", "Capstone Games"), (r"aventureros al tren|heat", "Days of Wonder"),
    (r"azul|evergreen", "Next Move Games"), (r"brass", "Roxley Games"), (r"brick like this", "LEGO"),
    (r"carcassonne", "Hans im Glück"), (r"^catan|^catan ", "Catan"), (r"codigo secreto", "Czech Games Edition"),
    (r"dixit|harmonies", "Libellud"), (r"splendor", "Space Cowboys"), (r"exploding kittens|zombie kittens", "Exploding Kittens"),
    (r"unstable unicorns", "Unstable Games"), (r"unmatched", "Restoration Games"), (r"wingspan|wyrmspan", "Stonemaier Games"),
    (r"sagrada", "Floodgate Games"), (r"hanabi", "Abacusspiele"), (r"hive", "Gen42 Games"), (r"king of tok", "IELLO"),
    (r"skull king", "Grandpa Beck's Games"), (r"sushi go", "Gamewright"), (r"magic maze", "Sit Down!"),
    (r"flip 7|hues and cues", "The OP Games"), (r"terraforming mars", "FryxGames"), (r"mansiones de la locura", "Fantasy Flight Games"),
    (r"guerra del anillo", "Ares Games"), (r"zombicide", "CMON"), (r"one night ultimate", "Bézier Games"),
    (r"everdell", "Starling Games"), (r"doomlings", "Doomlings"),
]


def ml_price(price: float, fee: float = FEE) -> int:
    return math.ceil(price / (1 - fee) / 100) * 100


def title(name: str) -> str:
    name = re.sub(r"\s*\(Muestra\)", "", name, flags=re.I)
    english = norm(name) in ENGLISH
    if english:
        name = "7 Wonders"
    t = f"{name.strip()} Juego De Mesa" + (" En Inglés" if english else "")
    return t if len(t) <= 60 else name.strip()[:60].rstrip()


def photo(url: str | None) -> str:
    return re.sub(r"-\d+-\d+\.webp$|-\d+-0\.webp$", "-1024-1024.webp", url or "")


def description(p: dict) -> str:
    text = EMOJI.sub("", URL.sub("", p.get("description") or "")).strip()
    text = re.sub(r"\s*Env[ií]os a todo el pa[ií]s\.?", "", text, flags=re.I).strip()
    text = SAMPLE_NOTE.sub("", text).strip()
    base = text or f"{p['name']}: juego de mesa."
    if norm(p["name"]) in ENGLISH:
        base += " Edición en inglés."
    return f"{base}\n\nProducto nuevo. Consultanos por cualquier duda antes de comprar."


def brands() -> list[tuple[str, str]]:
    if not STATE.exists():
        return []
    state = json.loads(STATE.read_text(encoding="utf-8"))
    return [(norm(x["name"]), x["publisher"]) for s in state.values() for x in s["products"].values()
            if x.get("publisher") and norm(x["publisher"]) not in {"novedad", "novedades"}]


def brand(name: str, known: list[tuple[str, str]]) -> str:
    n = norm(name)
    for pattern, b in BRAND_RULES:
        if re.search(pattern, n):
            return b
    best = max(((SequenceMatcher(None, n, k).ratio(), b) for k, b in known), default=(0, ""))
    return str(best[1]).title() if best[0] >= 0.88 else "Genérico"


def columns(ws) -> dict[str, str]:
    """Letra de columna por encabezado (la planilla cambia de columnas según la versión)."""
    return {norm(str(c.value).splitlines()[0]): c.column_letter for c in ws[3] if c.value}


def first_row(ws) -> int:
    merged = {r for rng in ws.merged_cells.ranges for r in range(rng.min_row, rng.max_row + 1)}
    return next((r for r in range(4, 20) if r not in merged and r > max((m for m in merged if m < 20), default=3)), FIRST_ROW)


def fill(src: Path, dst: Path, skip: set[str]) -> list[dict]:
    import openpyxl
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    items = [p for p in catalog if p.get("price") and p.get("in_stock") and norm(p["name"]) not in skip
             and not OTHER_CATEGORY.match(p["name"])]
    known = brands()
    wb = openpyxl.load_workbook(src)
    ws = wb[SHEET]
    cols, start = columns(ws), first_row(ws)
    rows = []
    for i, p in enumerate(items):
        r = start + i
        row = {"name": p["name"], "title": title(p["name"]), "store": float(p["price"]), "price": ml_price(float(p["price"])),
               "brand": brand(p["name"], known)}
        values = {"titulo": row["title"], "condicion": "Nuevo", "codigo universal de producto": "El producto no tiene código registrado",
                  "fotos": photo(p.get("image")), "stock": 1, "precio": row["price"], "formato de venta": "Unidad",
                  "descripcion": description(p), "cuotas": "No agregar cuotas",
                  "forma de envio": "Costos según zonas o región del país", "costo de envio": "Acordá con el comprador",
                  "retiro en persona": "No acepto", "tipo de garantia": "Sin garantía", "marca": row["brand"]}
        for key, v in values.items():
            col = next((c for h, c in cols.items() if h.startswith(key)), None)
            if col:
                ws[f"{col}{r}"] = v
        rows.append(row)
    wb.save(dst)
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out")
    ap.add_argument("--skip", nargs="*", default=["Salem"])
    args = ap.parse_args(argv)
    src = Path(args.src)
    dst = Path(args.out) if args.out else src.with_name(src.stem + "-completo.xlsx")
    rows = fill(src, dst, {norm(s) for s in args.skip})
    print(f"{len(rows)} productos -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


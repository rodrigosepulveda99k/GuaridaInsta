"""Referencia de precios de productos Pokémon TCG en TCG Fans (https://tcg.fans), como complemento de Cazagangas.

TCG Fans es un marketplace: la ficha muestra el precio más bajo publicado ("desde") y la cantidad de publicaciones.

  python -m guarida.tcgfans                      # compara los productos Pokémon del catálogo -> precios/TCGFANS.md
  python -m guarida.tcgfans "Poke Ball Tin" ...  # consulta puntual por nombre
"""
from __future__ import annotations

import argparse
import json
import re
import time
from datetime import date

from bs4 import BeautifulSoup

from guarida.common import session, write_json_atomic, write_text_atomic
from guarida.config import DATA, ROOT
from guarida.suppliers import money, norm

BASE = "https://tcg.fans"
CACHE = ROOT / "precios" / "tcgfans.json"
REPORT = ROOT / "precios" / "TCGFANS.md"
TOL = 0.05
IGNORE = {"pokemon", "tcg", "de", "la", "el", "y", "x", "un", "una", "unidades", "premium", "collection"}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}


def tokens(name: str) -> set[str]:
    return {t for t in norm(name).split() if t not in IGNORE and not t.isdigit()}


def parse_search(html: str) -> list[tuple[str, str]]:
    """(ruta, título) de los productos de la búsqueda (se descartan sets y cartas sueltas)."""
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for a in soup.select('div.result a[href^="/pokemon/products/"]'):
        title = a.select_one(".card-details div")
        if title:
            out.append((a["href"], title.get_text(strip=True)))
    return out


def best_match(name: str, results: list[tuple[str, str]]) -> str | None:
    want = tokens(name)
    if not want:
        return None
    scored = []
    for path, title in results:
        have = tokens(title)
        hit = len(want & have) / len(want)
        if hit >= 0.8:
            scored.append((hit, -len(have), path))
    return max(scored)[2] if scored else None


def parse_product(html: str) -> dict | None:
    """Precio mínimo y cantidad de publicaciones de la ficha (JSON-LD y meta description)."""
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            continue
        if data.get("@type") == "Product" and data.get("offers", {}).get("price"):
            listings = re.search(r"(\d+) publicaciones? desde", data.get("description", ""))
            return {"min": float(data["offers"]["price"]), "listings": int(listings.group(1)) if listings else 1,
                    "title": data.get("name")}
    return None


def lookup(name: str, cache: dict) -> dict:
    s = session()
    entry = cache.get(name, {})
    if "path" not in entry:
        query = re.sub(r"^pok[eé]mon( tcg)?:?\s*", "", name, flags=re.I)
        r = s.get(f"{BASE}/pokemon/ajax/search", params={"query": query}, headers=UA, timeout=(10, 60))
        r.raise_for_status()
        entry = {"path": best_match(name, parse_search(r.text))}
        time.sleep(0.4)
    info = None
    if entry["path"]:
        r = s.get(BASE + entry["path"], headers=UA, timeout=(10, 60))
        r.raise_for_status()
        info = parse_product(r.text)
        time.sleep(0.4)
    entry.update(info or {"min": None, "listings": 0, "title": None})
    entry["date"] = date.today().isoformat()
    return entry


def verdict(own: float, low: float) -> str:
    gap = own / low - 1
    return "barato" if gap < -TOL else "caro" if gap > TOL else "en línea"


def render(rows: list[dict], today: date) -> str:
    done = [r for r in rows if r.get("min")]
    out = ["# Referencia de precios en TCG Fans", "",
           f"Actualizado: {today:%d/%m/%Y}. Se compara nuestro precio con el más bajo publicado en [TCG Fans]({BASE}) "
           f"(marketplace; es el \"desde\" de la ficha). \"En línea\" = dentro de ±{TOL:.0%}.", "",
           "| Producto | Nuestro precio | Desde en TCG Fans | Publicaciones | Diferencia | |", "|---|---:|---:|---:|---:|---|"]
    for r in sorted(done, key=lambda r: -(r["price"] / r["min"])):
        out.append(f"| [{r['name']}]({BASE}{r['path']}) | {money(r['price'])} | {money(r['min'])} | {r['listings']} | "
                   f"{r['price'] / r['min'] - 1:+.0%} | {verdict(r['price'], r['min'])} |")
    missing = [r["name"] for r in rows if not r.get("min")]
    out += ["", f"## Sin datos en TCG Fans ({len(missing)})", "", ", ".join(missing) or "-", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*", help="nombres a consultar (si no, los productos Pokémon del catálogo)")
    args = ap.parse_args(argv)
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if args.names:
        items = [{"name": n, "price": 0} for n in args.names]
    else:
        items = [p for p in json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
                 if p.get("price") and p.get("in_stock") and "pok" in norm(p["name"])]
    rows = []
    for p in items:
        try:
            cache[p["name"]] = entry = lookup(p["name"], cache)
        except Exception as e:
            print("sin datos:", p["name"], e)
            entry = cache.get(p["name"], {"path": None, "min": None})
        rows.append({"name": p["name"], "price": float(p["price"]), **{k: entry.get(k) for k in ("path", "min", "listings")}})
    write_json_atomic(CACHE, cache)
    if args.names:
        for r in rows:
            print(r["name"], "->", r["path"], money(r["min"]) if r["min"] else "sin datos", f"({r['listings']} publ.)")
        return 0
    write_text_atomic(REPORT, render(rows, date.today()))
    print(f"{sum(bool(r['min']) for r in rows)}/{len(rows)} con datos -> {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

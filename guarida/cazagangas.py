"""Compara nuestros precios de Tienda Nube con los de las demás tiendas en Cazagangas.

  python -m guarida.cazagangas            # genera precios/CAZAGANGAS.md (cachea precios/cazagangas.json)
  python -m guarida.cazagangas --limit 10 # solo los primeros N juegos (prueba)
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import time
from datetime import date
from difflib import SequenceMatcher
from urllib.parse import quote

from bs4 import BeautifulSoup

from guarida.common import session, write_json_atomic, write_text_atomic
from guarida.config import DATA, ROOT
from guarida.suppliers import money, norm

BASE = "https://www.cazagangas.com.ar"
CACHE = ROOT / "precios" / "cazagangas.json"
REPORT = ROOT / "precios" / "CAZAGANGAS.md"
OWN = "guarida"
TOL = 0.05  # +-5% de la mediana se considera "en línea"


def pesos(text: str) -> int | None:
    digits = re.sub(r"\D", "", text or "")
    return int(digits) if digits else None


def parse_search(html: str) -> list[tuple[str, str]]:
    """(slug, título) de cada juego de la lista de resultados."""
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for a in soup.select("a.game-list-element"):
        m = re.match(r"/juego/([^/?#]+)$", a.get("href", ""))
        title = a.select_one(".game-list-element-title")
        if m and title:
            out.append((m.group(1), title.get_text(strip=True)))
    return out


def parse_game(html: str) -> list[dict]:
    """Ofertas por tienda de la ficha de un juego."""
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for row in soup.select("a.game-price-table-row"):
        seller, price = row.select_one(".seller-name"), row.select_one(".store-game-price-text")
        if seller and price and pesos(price.get_text()):
            rows.append({"store": seller.get_text(strip=True), "price": pesos(price.get_text()),
                         "url": BASE + row["href"] if row.get("href", "").startswith("/") else row.get("href")})
    return rows


def best_slug(name: str, results: list[tuple[str, str]]) -> str | None:
    n = norm(name)
    scored = [(SequenceMatcher(None, n, norm(t)).ratio(), s) for s, t in results]
    scored = [x for x in scored if x[0] >= 0.88]
    return max(scored)[1] if scored else None


def compare(own_price: float, offers: list[dict]) -> dict | None:
    """Posición de nuestro precio frente a las otras tiendas (sin contarnos si ya figuramos)."""
    others = [o["price"] for o in offers if OWN not in norm(o["store"])]
    if not others or not own_price:
        return None
    med, low = statistics.median(others), min(others)
    gap = own_price / med - 1
    verdict = "barato" if gap < -TOL else "caro" if gap > TOL else "en línea"
    return {"min": low, "median": med, "max": max(others), "stores": len(others), "gap": gap, "verdict": verdict,
            "vs_min": own_price / low - 1, "rank": 1 + sum(p < own_price for p in others)}


def fetch(path: str) -> str:
    r = session().get(BASE + path, timeout=(10, 60))
    r.raise_for_status()
    return r.text


def lookup(name: str, cache: dict) -> dict:
    entry = cache.get(name, {})
    if "slug" not in entry:
        slug = best_slug(name, parse_search(fetch(f"/juegos?titulo={quote(name)}")))
        entry = {"slug": slug}
        time.sleep(0.4)
    entry["offers"] = parse_game(fetch(f"/juego/{entry['slug']}")) if entry["slug"] else []
    entry["date"] = date.today().isoformat()
    time.sleep(0.4)
    return entry


def render(rows: list[dict], today: date) -> str:
    done = [r for r in rows if r.get("cmp")]
    cnt = {v: sum(r["cmp"]["verdict"] == v for r in done) for v in ("barato", "en línea", "caro")}
    out = ["# Comparador de precios vs Cazagangas", "",
           f"Actualizado: {today:%d/%m/%Y}. Se compara el precio de nuestra tienda con la mediana de las otras tiendas "
           f"que figuran en [Cazagangas]({BASE}). \"En línea\" = dentro de ±{TOL:.0%} de la mediana.", "",
           f"- Comparados: **{len(done)}** de {len(rows)} juegos (el resto no figura en Cazagangas)",
           f"- Baratos: **{cnt['barato']}** · En línea: **{cnt['en línea']}** · Caros: **{cnt['caro']}**", ""]
    for title, verdict, sign in (("Más caros que el mercado", "caro", True), ("Más baratos que el mercado", "barato", False)):
        sel = sorted((r for r in done if r["cmp"]["verdict"] == verdict), key=lambda r: -r["cmp"]["gap"] if sign else r["cmp"]["gap"])
        out += [f"## {title} ({len(sel)})", "", "| Juego | Nuestro precio | Mínimo | Mediana | Tiendas | Vs mediana | Vs mínimo | Puesto |",
                "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in sel:
            c = r["cmp"]
            out.append(f"| [{r['name']}]({BASE}/juego/{r['slug']}) | {money(r['price'])} | {money(c['min'])} | {money(c['median'])} | "
                       f"{c['stores']} | {c['gap']:+.0%} | {c['vs_min']:+.0%} | {c['rank']}° |")
        out.append("")
    inline = [r for r in done if r["cmp"]["verdict"] == "en línea"]
    out += [f"## En línea ({len(inline)})", "", ", ".join(r["name"] for r in inline) or "-", ""]
    missing = [r["name"] for r in rows if not r.get("cmp")]
    out += [f"## Sin datos en Cazagangas ({len(missing)})", "", ", ".join(missing) or "-", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    args = ap.parse_args(argv)
    catalog = [p for p in json.loads((DATA / "catalog.json").read_text(encoding="utf-8")) if p.get("price") and p.get("in_stock")]
    catalog = catalog[: args.limit] if args.limit else catalog
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    rows = []
    for p in catalog:
        try:
            cache[p["name"]] = entry = lookup(p["name"], cache)
        except Exception as e:
            print("sin datos:", p["name"], e)
            entry = cache.get(p["name"], {"slug": None, "offers": []})
        price = float(p["price"])
        rows.append({"name": p["name"], "price": price, "slug": entry.get("slug"), "cmp": compare(price, entry.get("offers", []))})
    write_json_atomic(CACHE, cache)
    write_text_atomic(REPORT, render(rows, date.today()))
    print(f"{sum(bool(r['cmp']) for r in rows)}/{len(rows)} comparados -> {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Productos nuevos en las listas de proveedores (Excel en Descargas) y cuáles todavía no están en la tienda.

Lee las listas de Invictvs y Maldon desde la carpeta Descargas (o GUARIDA_DOWNLOADS). Compara las versiones
guardadas por fecha para detectar qué apareció, cruza con data/catalog.json y sugiere posts.

  python -m guarida.suppliers          # genera proveedores/NUEVOS.md y actualiza proveedores/productos.json
  python -m guarida.suppliers --days 60
"""
from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path

from guarida.common import write_json_atomic, write_text_atomic
from guarida.config import DATA, ROOT

DIR = ROOT / "proveedores"
STATE = DIR / "productos.json"
REPORT = DIR / "NUEVOS.md"
IVA = 1.21
SKIP_CATEGORY = re.compile(r"(?i)accesor|sleeve|protector|dado|merch")


def downloads() -> Path:
    return Path(os.environ.get("GUARIDA_DOWNLOADS") or Path.home() / "Downloads")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def number(v) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def parse_invictvs(rows: list[tuple]) -> list[dict]:
    """Hoja 'POR MARCA': Editorial, Categoría, SKU, Nombre, PVP, Precio mayorista sin IVA, ..., Detalles (col. K)."""
    out = []
    for r in rows:
        r = list(r) + [None] * 12
        name, pvp, cost = r[3], number(r[4]), number(r[5])
        if not isinstance(name, str) or pvp is None or cost is None:
            continue
        out.append({"name": name.strip(), "publisher": r[0], "category": r[1] or "", "sku": r[2], "pvp": pvp,
                    "cost": cost, "flag": str(r[10] or "").strip()})
    return out


def parse_maldon(rows: list[tuple]) -> list[dict]:
    """Nombre, precio de lista, descuento, precio con descuento, PVP, ..., Categoría (col. N)."""
    out = []
    for r in rows:
        r = list(r) + [None] * 14
        name, cost, pvp = r[0], number(r[3]), number(r[4])
        if not isinstance(name, str) or cost is None or pvp is None:
            continue
        flag = "SIN STOCK" if isinstance(r[6], str) and "stock" in r[6].lower() else ""
        out.append({"name": name.strip(), "publisher": "Maldón", "category": r[13] or "", "sku": r[10], "pvp": pvp,
                    "cost": cost, "flag": flag})
    return out


SUPPLIERS = {
    "Invictvs": {"glob": "*Invictvs*.xlsx", "sheet": "POR MARCA", "parse": parse_invictvs,
                 "novelty": lambda p: "NOVEDAD" in p["flag"].upper()},
    "Maldon": {"glob": "*MALD*.xlsx", "sheet": None, "parse": parse_maldon, "novelty": lambda p: False},
}


def read_file(path: Path, cfg: dict) -> list[dict]:
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[cfg["sheet"]] if cfg["sheet"] in wb.sheetnames else wb.worksheets[0]
    return cfg["parse"](list(ws.iter_rows(values_only=True)))


def merge(sup: dict, current: dict[str, dict], day: str, stamp: str, label: str, novelty=lambda p: False) -> None:
    """Suma una versión de la lista de un proveedor y registra cuándo apareció cada producto."""
    first_version = not sup["files"]
    for key, p in current.items():
        old = sup["products"].get(key)
        if old is None:
            # En la primera versión no sabemos qué es nuevo, salvo que el proveedor lo marque como novedad
            p["first_seen"] = day if (not first_version or novelty(p)) else None
            p["baseline"] = first_version
            sup["products"][key] = p
        else:
            p["first_seen"], p["baseline"] = old.get("first_seen"), old.get("baseline", False)
            if novelty(p) and not p["first_seen"]:
                p["first_seen"] = day
            fresh = {k: v for k, v in p.items() if v is not None and not (k == "name" and old.get("enriched"))}
            sup["products"][key] = {**old, **fresh}
    for key, old in sup["products"].items():
        old["available"] = key in current
    sup["files"].append(stamp)
    sup["last_file"], sup["last_date"] = label, day


def update(state: dict, supplier: str, cfg: dict, folder: Path) -> dict:
    """Procesa las versiones del Excel de más vieja a más nueva."""
    files = sorted(folder.glob(cfg["glob"]), key=lambda f: f.stat().st_mtime)
    sup = state.setdefault(supplier, {"products": {}, "files": []})
    seen_files = set(sup["files"])
    for f in files:
        stamp = f"{f.name}|{int(f.stat().st_mtime)}"
        if stamp in seen_files:
            continue
        day = datetime.fromtimestamp(f.stat().st_mtime).date().isoformat()
        current = {norm(p["name"]): p for p in read_file(f, cfg)}
        merge(sup, current, day, stamp, f.name, cfg["novelty"])
    return sup


def fetch_tiendanube(base: str) -> list[dict]:
    """Productos publicados según sitemap.xml (nombre sacado del link; el precio se completa si el producto es nuevo)."""
    from guarida.common import session
    r = session().get(f"{base}/sitemap.xml", timeout=30)
    r.raise_for_status()
    urls = sorted(set(re.findall(r"<loc>\s*(https?://[^<\s]+/productos/[^<\s/?]+/?)\s*</loc>", r.text)))
    return [{"name": u.rstrip("/").rsplit("/", 1)[1].replace("-", " ").title(), "url": u, "publisher": "",
             "category": "", "sku": None, "pvp": None, "cost": None, "flag": "", "currency": "ARS"} for u in urls]


def fetch_woocommerce(base: str) -> list[dict]:
    """Catálogo vía la API pública de WooCommerce (precios en la moneda de la tienda)."""
    import html
    from guarida.common import session
    out, page = [], 1
    while page <= 40:
        r = session().get(f"{base}/wp-json/wc/store/v1/products", params={"per_page": 100, "page": page}, timeout=60)
        r.raise_for_status()
        batch = r.json()
        for it in batch:
            prices = it.get("prices") or {}
            minor = int(prices.get("currency_minor_unit", 0))
            price = float(prices.get("price") or 0) / 10 ** minor
            cats = it.get("categories") or []
            out.append({"name": html.unescape(it["name"]).strip(), "url": it.get("permalink"), "publisher": "",
                        "category": html.unescape(cats[0]["name"]) if cats else "", "sku": it.get("sku"),
                        "pvp": price or None, "cost": None, "currency": prices.get("currency_code", ""),
                        "flag": "" if it.get("is_in_stock", True) else "SIN STOCK"})
        if len(batch) < 100:
            break
        page += 1
    return out


WEB_SUPPLIERS = {
    "Bureau de Juegos": lambda: fetch_tiendanube("https://www.bureaudejuegos.com"),
    "Arken Games": lambda: fetch_tiendanube("https://tienda.arkengames.com.ar"),
    "Gato Arcano": lambda: fetch_woocommerce("https://gatoarcano.cl"),
}


def update_web(state: dict, supplier: str, products: list[dict], today: date) -> dict:
    """Una versión por día; la primera es la base y lo que aparezca después cuenta como nuevo."""
    sup = state.setdefault(supplier, {"products": {}, "files": []})
    stamp = f"web|{today.isoformat()}"
    if stamp in sup["files"] or not products:
        return sup
    current = {norm(p["name"]): p for p in products}
    merge(sup, current, today.isoformat(), stamp, "web", lambda p: False)
    return sup


def enrich_new(sup: dict, since: str) -> None:
    """Completa precio y nombre real de los productos nuevos de Tienda Nube (una sola vez por producto)."""
    from guarida.catalog import parse_product
    for p in sup["products"].values():
        if p.get("first_seen") and p["first_seen"] >= since and not p.get("enriched") and p.get("url") and p.get("pvp") is None:
            try:
                d = parse_product(p["url"])
            except Exception as e:
                print("sin detalle:", p["url"], e)
                continue
            p["pvp"] = float(d["price"]) if d.get("price") else None
            p["image"] = d.get("image")
            p["flag"] = "" if d.get("in_stock") else "SIN STOCK"
            if d.get("name"):
                p["name"] = d["name"]
            p["enriched"] = True


def in_store(name: str, store_names: list[str]) -> str | None:
    """Coincidencia exacta o casi exacta; variantes y expansiones (nombre más largo) cuentan como productos distintos."""
    n = norm(name)
    for s in store_names:
        sn = norm(s)
        if n == sn or SequenceMatcher(None, n, sn).ratio() >= 0.88:
            return s
    return None


def margin(p: dict) -> float | None:
    return 1 - p["cost"] * IVA / p["pvp"] if p.get("cost") and p.get("pvp") else None


def money(v: float, currency: str = "ARS") -> str:
    s = "$" + f"{v:,.0f}".replace(",", ".")
    return s if currency in ("", "ARS") else f"{currency} {s}"


def costs(r: dict) -> tuple[str, str, str]:
    """Costo, PVP y margen para la tabla; los proveedores web solo tienen precio público."""
    cur = r.get("currency", "ARS")
    cost = money(r["cost"] * IVA) if r.get("cost") else "-"
    pvp = money(r["pvp"], cur) if r.get("pvp") else "-"
    m = margin(r)
    return cost, pvp, f"{m:.0%}" if m is not None else "-"


def collect_new(state: dict, store_names: list[str], days: int, today: date) -> list[dict]:
    since = (today - timedelta(days=days)).isoformat()
    rows = []
    for supplier, sup in state.items():
        for p in sup["products"].values():
            if not p.get("first_seen") or p["first_seen"] < since or not p.get("available", True):
                continue
            rows.append({**p, "supplier": supplier, "in_store": in_store(p["name"], store_names)})
    return sorted(rows, key=lambda r: (r["in_store"] is not None, r["category"], r["name"]))


IDEAS = {
    "party": "¿Se animan? Party game para la juntada",
    "familiar": "Para jugar en familia: fácil de explicar",
    "estrategia": "Para los que juegan en serio",
    "cultura general": "¿Cuánto sabés realmente?",
}


def render(rows: list[dict], state: dict, days: int, today: date) -> str:
    out = ["# Productos nuevos de proveedores", "",
           f"Actualizado: {today:%d/%m/%Y}. Muestra lo que apareció en los últimos {days} días en las listas guardadas.", ""]
    for s, sup in state.items():
        out.append(f"- **{s}**: {len(sup['products'])} productos, última lista `{sup.get('last_file', '-')}` "
                   f"({sup.get('last_date', '-')})")
    missing = [r for r in rows if not r["in_store"]]
    have = [r for r in rows if r["in_store"]]
    out += ["", f"## Nuevos que todavía NO tenés en la tienda ({len(missing)})", "",
            "| Proveedor | Juego | Categoría | Costo c/IVA | PVP lista | Margen s/PVP | Visto | Aviso |",
            "|---|---|---|---:|---:|---:|---|---|"]
    for r in missing:
        cost, pvp, mg = costs(r)
        name = f"[{r['name']}]({r['url']})" if r.get("url") else r["name"]
        out.append(f"| {r['supplier']} | {name} | {r['category']} | {cost} | {pvp} | {mg} | {r['first_seen']} | {r['flag']} |")
    out += ["", "## Ideas de posts", ""]
    groups: dict[str, list[dict]] = {}
    for r in missing:
        if not SKIP_CATEGORY.search(r["category"]) and "AGOTADO" not in r["flag"].upper() and "SIN STOCK" not in r["flag"].upper():
            groups.setdefault(r["category"] or "Varios", []).append(r)
    if not groups:
        out.append("Sin novedades para sugerir.")
    for cat, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        gancho = IDEAS.get(cat.lower(), "Lo nuevo que llega a la Guarida")
        if len(items) >= 3:
            names = ", ".join(i["name"] for i in items[:3])
            out.append(f"- **Lista ({cat})**: «{gancho}» → {names}")
        for i in items[:3] if len(items) < 3 else []:
            out.append(f"- **Producto ({cat})**: «{gancho}» → {i['name']}")
    if have:
        out += ["", f"## Nuevos que ya tenés en la tienda ({len(have)})", "",
                "| Proveedor | Juego | En tu tienda como | Visto |", "|---|---|---|---|"]
        out += [f"| {r['supplier']} | {r['name']} | {r['in_store']} | {r['first_seen']} |" for r in have]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=45)
    ap.add_argument("--no-web", action="store_true", help="no consultar las tiendas web")
    args = ap.parse_args(argv)
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    folder = downloads()
    for name, cfg in SUPPLIERS.items():
        update(state, name, cfg, folder)
    today = date.today()
    if not args.no_web:
        since = (today - timedelta(days=args.days)).isoformat()
        for name, fetch in WEB_SUPPLIERS.items():
            try:
                update_web(state, name, fetch(), today)
                enrich_new(state[name], since)
            except Exception as e:
                print(f"{name}: no se pudo leer la tienda ({e})")
    write_json_atomic(STATE, state)
    catalog = DATA / "catalog.json"
    store = [p["name"] for p in json.loads(catalog.read_text(encoding="utf-8"))] if catalog.exists() else []
    rows = collect_new(state, store, args.days, today)
    write_text_atomic(REPORT, render(rows, state, args.days, today))
    print(f"{len(rows)} productos nuevos -> {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

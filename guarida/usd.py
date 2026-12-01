"""Precios en USD (dólar oficial, compra) y aviso si el valor en dólares de un producto cae 35% o más.

El precio de la tienda está en pesos, así que si sube el dólar y no se actualizan los precios, cada producto
vale menos dólares. Se guarda un snapshot base y cada día se compara contra él.

  python -m guarida.usd --check              # compara con el snapshot (lo crea si no existe)
  python -m guarida.usd --check --refresh    # antes actualiza el catálogo desde la tienda
  python -m guarida.usd --reset              # toma un snapshot nuevo con el dólar de hoy

Salida: precios/baseline.json (snapshot) y precios/PRECIOS_USD.md (tabla legible). Si alguna caída llega al
umbral termina con código 1 (en GitHub Actions el workflow queda en rojo y llega un mail).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date

from guarida.common import get_logger, session, write_json_atomic, write_text_atomic
from guarida.config import BLUE_URL, DATA, PRICES_DIR, USD_DROP_ALERT

BASELINE = PRICES_DIR / "baseline.json"
REPORT = PRICES_DIR / "PRECIOS_USD.md"
log = get_logger("usd", DATA / "usd.log").info


def parse_ars(text: str) -> float:
    """'$1.645,00' -> 1645.0 (formato argentino)."""
    return float(text.replace("$", "").strip().replace(".", "").replace(",", "."))


def parse_blue(html: str) -> dict[str, float]:
    """Cotización del dólar oficial en dolarhoy -> {'compra': x, 'venta': y}."""
    m = re.search(
        r"D[óo]lar Oficial</div>.*?Compra</div><div class=\"value\">([^<]+)</div>.*?"
        r"Venta</div><div class=\"value\">([^<]+)</div>", html, re.S)
    if not m:
        raise RuntimeError("No pude leer el dólar oficial de dolarhoy.com (¿cambió la página?)")
    return {"compra": parse_ars(m.group(1)), "venta": parse_ars(m.group(2))}


def fetch_blue() -> dict[str, float]:
    r = session().get(BLUE_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    r.raise_for_status()
    return parse_blue(r.text)


def snapshot(catalog: list[dict], rate: float) -> dict[str, dict]:
    """Precio en pesos y en USD por producto (clave: url)."""
    return {p["url"]: {"name": p["name"], "ars": float(p["price"]), "usd": round(float(p["price"]) / rate, 2),
                       "in_stock": bool(p.get("in_stock"))}
            for p in catalog if p.get("price") and p.get("name")}


def compare(base: dict[str, dict], now: dict[str, dict], threshold: float = USD_DROP_ALERT) -> list[dict]:
    """Una fila por producto de la base que sigue en el catálogo, con la variación del precio en USD."""
    rows = []
    for url, b in base.items():
        if url not in now:
            continue
        change = now[url]["usd"] / b["usd"] - 1 if b["usd"] else 0.0
        rows.append({"url": url, "name": b["name"], "ars_base": b["ars"], "ars_now": now[url]["ars"],
                     "usd_base": b["usd"], "usd_now": now[url]["usd"], "change": change,
                     "alert": change <= -threshold})
    return sorted(rows, key=lambda r: r["change"])


def fmt_ars(v: float) -> str:
    return "$" + f"{v:,.0f}".replace(",", ".")


def render_md(rate: dict, base: dict, rows: list[dict], new: int, missing: int) -> str:
    alerts = [r for r in rows if r["alert"]]
    out = [
        "# Precios en USD (dólar oficial)", "",
        f"- Hoy ({date.today():%d/%m/%Y}): oficial compra **{fmt_ars(rate['compra'])}** / venta {fmt_ars(rate['venta'])}",
        f"- Snapshot base: {base['date']} con oficial compra {fmt_ars(base['rate'])}",
        f"- Dólar hoy vs. base: **{rate['compra'] / base['rate'] - 1:+.1%}**",
        f"- Productos en la base: {len(base['products'])} (nuevos hoy: {new}, ya no están en la tienda: {missing})",
        f"- Umbral de alerta: caída de {USD_DROP_ALERT:.0%} o más en USD",
        f"- **Productos en alerta: {len(alerts)}**", "",
        "| Producto | ARS base | ARS hoy | USD base | USD hoy | Variación | Estado |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        out.append(f"| {r['name']} | {fmt_ars(r['ars_base'])} | {fmt_ars(r['ars_now'])} | US$ {r['usd_base']:.2f} | "
                   f"US$ {r['usd_now']:.2f} | {r['change']:+.1%} | {'⚠️ ALERTA' if r['alert'] else 'ok'} |")
    return "\n".join(out) + "\n"


def build_base(catalog: list[dict], rate: dict) -> dict:
    return {"date": date.today().isoformat(), "rate": rate["compra"], "products": snapshot(catalog, rate["compra"])}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--reset", action="store_true", help="tomar un snapshot nuevo con el dólar de hoy")
    ap.add_argument("--refresh", action="store_true", help="actualizar el catálogo desde la tienda antes")
    args = ap.parse_args(argv)
    if not (args.check or args.reset):
        ap.error("indicá --check o --reset")

    if args.refresh:
        from guarida import catalog as store
        store.main()
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    rate = fetch_blue()
    now = snapshot(catalog, rate["compra"])

    if args.reset or not BASELINE.exists():
        base = build_base(catalog, rate)
        write_json_atomic(BASELINE, base)
        log(f"snapshot base creado: {len(base['products'])} productos, oficial compra {rate['compra']}")
    else:
        base = json.loads(BASELINE.read_text(encoding="utf-8"))

    new = {u: v for u, v in now.items() if u not in base["products"]}
    if new:
        base["products"].update(new)  # los productos nuevos entran a la base con el valor de hoy
        write_json_atomic(BASELINE, base)
    missing = sum(1 for u in base["products"] if u not in now)
    rows = compare(base["products"], now)
    write_text_atomic(REPORT, render_md(rate, base, rows, len(new), missing))

    alerts = [r for r in rows if r["alert"]]
    log(f"oficial compra {rate['compra']} ({rate['compra'] / base['rate'] - 1:+.1%} vs base); "
        f"{len(alerts)} productos con caída >= {USD_DROP_ALERT:.0%} en USD")
    for r in alerts[:15]:
        log(f"ALERTA {r['name']}: US$ {r['usd_base']:.2f} -> US$ {r['usd_now']:.2f} ({r['change']:+.1%})")
    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())


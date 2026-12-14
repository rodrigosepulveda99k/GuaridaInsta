"""Ganancia por producto: precio de la tienda contra el costo de compra.

Los costos están en proveedores/costos.json y el reporte sale en proveedores/MARGENES.md. Las dos cosas quedan
solo en la PC: proveedores/ no se sube porque el repo es público.

Conversión: CLP -> USD con el dólar observado del Banco Central de Chile (vía mindicador.cl, porque bcentral.cl
bloquea las consultas automáticas) y USD -> ARS con el dólar blue venta de dolarito.ar.

  python -m guarida.margenes
  python -m guarida.margenes --blue 1680 --clp 1029.09   # cotizaciones a mano
  python -m guarida.margenes --amazon     # suma el precio de Amazon EE.UU. de lo que no tiene costo
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
from datetime import date

from guarida.common import session, write_text_atomic
from guarida.config import DATA, ROOT

COSTS = ROOT / "proveedores" / "costos.json"
REPORT = ROOT / "proveedores" / "MARGENES.md"
IVA = 0.21
LOW = 30  # margen (%) sobre el precio con 10% off por debajo del cual se avisa


def blue_sell() -> float:
    html = session().get("https://www.dolarito.ar/", timeout=30).text
    m = re.search(r'blue\\?"\s*,\s*\\?"buy\\?"\s*:\s*([\d.]+)\s*,\s*\\?"sell\\?"\s*:\s*([\d.]+)', html)
    if not m:
        raise RuntimeError("No pude leer el dólar blue de dolarito.ar: pasalo con --blue")
    return float(m.group(2))


def clp_per_usd() -> float:
    return float(session().get("https://mindicador.cl/api/dolar", timeout=30).json()["serie"][0]["valor"])



def match(name: str, catalog: list[dict]) -> dict | None:
    from guarida.content import norm as n
    key = " ".join(re.sub(r"[^a-z0-9]", " ", n(name)).split())
    names = {" ".join(re.sub(r"[^a-z0-9]", " ", n(p["name"])).split()): p for p in catalog}
    if key in names:
        return names[key]
    # Solo diferencias de tipeo: misma cantidad de palabras y mismos números (si no, "vol. 2" cae en "vol. 1"
    # o "The White Castle" en "The White Castle Duel").
    same = [k for k in names if len(k.split()) == len(key.split()) and re.findall(r"\d+", k) == re.findall(r"\d+", key)]
    best = difflib.get_close_matches(key, same, n=1, cutoff=0.9)
    return names[best[0]] if best else None


AMAZON_CACHE = ROOT / "proveedores" / "amazon_ref.json"
# Títulos en castellano -> nombre en inglés para buscar en Amazon.
ENGLISH = {"aventureros al tren": "Ticket to Ride", "codigo secreto": "Codenames", "fantasma blitz": "Ghost Blitz",
           "la guerra del anillo": "War of the Ring Second Edition", "el jardin de alicia": "Alice's Garden", "pradera": "Meadow",
           "pistas cruzadas": "Cross Clues", "oveja oveja": "Herd Mentality", "taco gato cabra queso pizza":
           "Taco Cat Goat Cheese Pizza", "experimento 626": "The Fix for 626", "llamagedon": "Llamageddon",
           "azul pabellon de verano mini": "Azul Summer Pavilion Mini", "catan": "Catan base game"}
STOP = {"de", "del", "la", "el", "los", "las", "y", "the", "of", "a", "edicion", "juego", "board", "game"}


def _key(s: str) -> str:
    from guarida.content import norm as n
    return " ".join(re.sub(r"[^a-z0-9]", " ", n(s)).split())


# Palabras que indican otro producto (expansión, accesorio, versión de bolsillo, otro mapa...).
REJECT = {"expansion", "pieces", "mat", "sleeves", "pocket", "accessory", "accessories", "organizer", "insert",
          "upgrade", "promo", "memory", "deluxe", "europe", "spin", "catalog", "canopy", "warriors", "americana",
          "refresh", "playmat", "coin", "coins", "token", "tokens", "pack", "legacy", "junior", "kids", "mini",
          "travel", "duel", "kings", "lords"}
FOREIGN = re.compile(r"\((DE|FR|IT|ES|NL)\)|\bFR/NL\b|deutsch|german|french|dutch|französisch|spanish language|version espanol", re.I)


def amazon_ok(query: str, title_key: str, raw: str) -> bool:
    """El título tiene que nombrar el juego tal cual (frase completa) y no traer palabras de otro producto."""
    q = _key(query)
    phrase = " ".join(w for w in q.split() if w not in {"board", "game", "base"})
    if FOREIGN.search(raw) or not re.search(rf"(^|\b){re.escape(phrase)}(\b|$)", title_key):
        return False
    return not any(w in title_key.split() and w not in q.split() for w in REJECT)


def amazon_price(name: str) -> dict | None:
    """Primer resultado no patrocinado de amazon.com cuyo título tenga todas las palabras del juego (precio en USD)."""
    import requests
    from bs4 import BeautifulSoup
    from guarida.puzzles import H
    query = ENGLISH.get(_key(name), name)
    words = [w for w in _key(query).split() if w not in STOP]
    r = requests.get("https://www.amazon.com/s", params={"k": f"{query} board game"},
                     headers={**H, "Cookie": "i18n-prefs=USD; lc-main=en_US"}, timeout=40)
    for it in BeautifulSoup(r.text, "html.parser").select('div[data-component-type="s-search-result"]'):
        title, price = it.select_one("h2"), it.select_one("span.a-price span.a-offscreen")
        if not title or not price or it.select_one(".puis-sponsored-label-text"):
            continue
        raw = title.get_text(" ", strip=True)
        t = _key(raw)
        if amazon_ok(query, t, raw):
            usd = float(price.get_text().replace("$", "").replace(",", ""))
            return {"usd": usd, "titulo": title.get_text(" ", strip=True)[:120], "asin": it.get("data-asin"),
                    "fecha": date.today().isoformat()}
    return None


def refresh_amazon(names: list[str]) -> dict:
    import time
    cache = json.loads(AMAZON_CACHE.read_text(encoding="utf-8")) if AMAZON_CACHE.exists() else {}
    for n in names:
        if n in cache and (cache[n] or {}).get("fecha", cache.get("_misses", {}).get(n)) == date.today().isoformat():
            continue
        try:
            cache[n] = amazon_price(n)
        except Exception as e:  # una búsqueda que falla no frena el resto
            print("amazon:", n, e)
            continue
        if cache[n] is None:
            cache.setdefault("_misses", {})[n] = date.today().isoformat()
        print("amazon:", n, "->", cache[n] and cache[n]["usd"])
        AMAZON_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(2)
    return cache


# Listas mayoristas en proveedores/: (patrón del archivo, hoja, fila de encabezado contiene, col. nombre, col. costo, ¿sin IVA?)
LISTS = {
    "Devir (lista)": ("Lista_de_Precios_Devir_*.xlsx", None, "Descripci", 3, 4, True),
    "Invictvs (lista)": ("*Invictvs*.xlsx", "POR MARCA", "Nombre", 3, 6, True),
    "Maldón (lista)": ("Guarida del Troll - Dic.xlsx", None, "Precio con descuento", 0, 3, True),
    "Arken (pedido nov.)": ("pedido Arken Games*.xlsx", None, "Precio Mayorista Final", 1, 4, False),
}


# Nombre en la lista del proveedor -> nombre en la tienda (después de sacar prefijos y aclaraciones).
LIST_ALIAS = {"aventureros al tren america": "Aventureros al Tren", "el jardin de alicia": "El Jardin de Alicia",
              "bitoku": "Bitoku + Expansión", "alhambra ed 2020": "Alhambra", "guerra del anillo": "La Guerra del Anillo",
              "las mansiones de la locura 2a edicion base": "Las Mansiones de la Locura 2ª Edición",
              "white castle duel": "The White Castle Duel", "king of tokyo duel": "King of Tokio - Duel",
              "terraforming mars el juego d dados mi": "Terraforming mars: El juego de dados",
              "catan el duelo eras oscuras er": "Catan El Duelo: Eras Oscuras, Eras Doradas",
              "catan mercaderes y barbaros": "Catan: expansión Mercaderes y Barbaros",
              "catan navegantes": "Catan: expansión Navegantes", "catan piratas y explor": "Catan: Piratas y Exploradores",
              "catan el duelo": "Catan: El Duelo", "7 wonders nueva edicion": "7 Wonders edición Estándar"}
LIST_PREFIX = re.compile(r"^(FM|FP|EX|GDA)\s+")
LIST_NOISE = re.compile(r"\((linea|línea) exploding kittens\)|\*nueva edicion\*|\bbase$", re.I)


def list_name(raw: str, catalog: list[dict]) -> dict | None:
    name = LIST_NOISE.sub("", LIST_PREFIX.sub("", raw.replace("\n", " ").strip())).strip()
    alias = LIST_ALIAS.get(_key(name))
    if alias:
        return next((p for p in catalog if p["name"] == alias), None)
    return match(name, catalog)


def list_costs(catalog: list[dict]) -> dict[str, tuple[str, float]]:
    """Costo con IVA más bajo de las listas mayoristas (la versión más nueva de cada una), por producto de la tienda."""
    import openpyxl
    best: dict[str, tuple[str, float]] = {}
    for sup, (pattern, sheet, header, ci_name, ci_cost, no_iva) in LISTS.items():
        files = sorted((ROOT / "proveedores").glob(pattern), key=lambda f: f.stat().st_mtime)
        if not files:
            continue
        wb = openpyxl.load_workbook(files[-1], read_only=True, data_only=True)
        started = False
        for row in wb[sheet or wb.sheetnames[0]].iter_rows(values_only=True):
            row = list(row) + [None] * 10
            if not started:
                started = any(isinstance(c, str) and header in c for c in row)
                continue
            name, cost = row[ci_name], row[ci_cost]
            if not isinstance(name, str) or not isinstance(cost, (int, float)) or cost <= 0:
                continue
            p = list_name(name, catalog)
            if not p:
                continue
            cost = cost * (1 + IVA) if no_iva else cost
            if p["name"] not in best or cost < best[p["name"]][1]:
                best[p["name"]] = (sup, cost)
    return best


def money(v: float) -> str:
    return ("-" if v < 0 else "") + "$" + f"{abs(round(v)):,}".replace(",", ".")


def build(blue: float, clp: float) -> str:
    data = json.loads(COSTS.read_text(encoding="utf-8"))
    items = data["items"]
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    # Impuestos y envío de una compra: se reparten entre sus productos según el precio de cada uno.
    extra = {}
    for sup, c in data.get("compras", {}).items():
        total = sum(i["costo"] * i.get("cantidad", 1) for i in items if i["proveedor"] == sup)
        if total:
            extra[sup] = (c.get("impuestos_usd", 0) + c.get("envio_usd", 0)) / total
    amazon_extra = extra.get("Amazon EE.UU.", 0)
    rows, missing, by_name = [], [], {}
    for it in items:
        if it.get("reemplazado"):  # ya se compra en otro lado: solo cuenta para repartir los impuestos de su compra
            continue
        cost = it["costo"] * (1 + extra.get(it["proveedor"], 0))
        if it["moneda"] == "CLP":
            cost = cost / clp * blue
        elif it["moneda"] == "USD":
            cost = cost * blue
        if not it.get("iva", True):
            cost *= 1 + IVA
        p = match(it["nombre"], catalog)
        if not p or not p.get("price"):
            missing.append((it, cost))
            continue
        by_name.setdefault(p["name"], (p, []))[1].append((it["proveedor"], cost, it.get("cantidad", 1)))
    # Si un producto se compró más de una vez, costo promedio ponderado por unidades.
    for name, (p, buys) in by_name.items():
        units = sum(q for _, _, q in buys)
        cost = sum(c * q for _, c, q in buys) / units
        sup = " + ".join(dict.fromkeys(s for s, _, _ in buys))
        price = float(p["price"])
        transf = price * 0.9
        gain = transf - cost
        rows.append((gain / transf * 100, name, sup, price, transf, cost, gain, p.get("in_stock")))
    bought = {r[1] for r in rows}
    for name, (sup, cost) in list_costs(catalog).items():  # lo que no tiene una compra cargada
        p = next(x for x in catalog if x["name"] == name)
        if name in bought or not p.get("price"):
            continue
        transf = float(p["price"]) * 0.9
        rows.append(((transf - cost) / transf * 100, name, sup, float(p["price"]), transf, cost, transf - cost,
                     p.get("in_stock")))
    ludoteca = set(data.get("ludoteca", []))  # juegos de la ludoteca: no están a la venta
    rows = [r for r in rows if r[1] not in ludoteca]
    rows.sort()
    costed = {r[1] for r in rows}
    ref = []
    if AMAZON_CACHE.exists():
        cache = json.loads(AMAZON_CACHE.read_text(encoding="utf-8"))
        for p in catalog:
            hit = cache.get(p["name"])
            if p["name"] in costed or not hit or not p.get("price") or not p.get("in_stock"):
                continue
            cost = hit["usd"] * (1 + amazon_extra) * blue
            transf = float(p["price"]) * 0.9
            ref.append(((transf - cost) / transf * 100, p["name"], float(p["price"]), hit["usd"], cost, transf - cost,
                        hit["titulo"]))
        ref.sort()
    out = [f"# Márgenes ({date.today():%d/%m/%Y})", "",
           f"- Dólar blue venta (dolarito.ar): **${blue:,.0f}**".replace(",", "."),
           f"- Dólar observado Chile (Banco Central, vía mindicador.cl): **{clp:,.2f} CLP**",
           "- Costo con IVA (somos monotributistas: el IVA es costo). Buró, Maldón, Devir e Invictvs facturan sin IVA: se suma 21%. Entrejuegos (Chile) ya trae IVA.",
           "- Compras reales primero; lo que no tiene compra cargada usa la lista mayorista más barata (Devir, Invictvs, Maldón, Arken).",
           f"- Amazon EE.UU.: precio en USD al blue + impuestos de la compra repartidos ({amazon_extra:.0%} sobre el precio); envío gratis por superar US$100.",
           "- Margen = ganancia sobre el precio con 10% off (transferencia/efectivo), que es el peor caso.",
           f"- ⚠️ = margen menor a {LOW}% (no se marca en lo de Amazon: ahí solo importa no perder) · 🔴 = se pierde plata", "",
           "| Producto | Proveedor | Precio lista | Con 10% off | Costo | Ganancia | Margen | |",
           "|---|---|---:|---:|---:|---:|---:|---|"]
    for pct, name, sup, price, transf, cost, gain, stock in rows:
        # Amazon fue una compra puntual (ya hay distribuidor en Argentina): ahí solo importa no perder plata.
        flag = "🔴" if gain < 0 else "⚠️" if pct < LOW and not sup.startswith("Amazon") else ""
        out.append(f"| {name}{'' if stock else ' (sin stock)'} | {sup} | {money(price)} | {money(transf)} | "
                   f"{money(cost)} | {money(gain)} | {pct:.0f}% | {flag} |")
    if ref:
        out += ["", "## Referencia: si lo compráramos hoy en Amazon EE.UU. (no es lo que pagamos)", "",
                "Primer resultado de amazon.com con todas las palabras del nombre, en USD al blue, con el mismo % de impuestos que pagamos en la compra anterior.",
                "", "| Producto | Precio lista | Amazon | Costo | Ganancia | Margen | | Resultado de Amazon |",
                "|---|---:|---:|---:|---:|---:|---|---|"]
        for pct, name, price, usd, cost, gain, title in ref:
            flag = "🔴" if gain < 0 else ""  # Amazon: solo importa no perder plata
            out.append(f"| {name} | {money(price)} | US$ {usd:.2f} | {money(cost)} | {money(gain)} | {pct:.0f}% | {flag} | "
                       f"{title.replace('|', '/')} |")
    if missing:
        out += ["", "## Todavía no están en la tienda (pedidos en camino, sin publicar o con otro nombre)", "", "| Producto | Proveedor | Costo |", "|---|---|---:|"]
        out += [f"| {it['nombre']} | {it['proveedor']} | {money(c)} |" for it, c in missing]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blue", type=float, help="dólar blue venta en ARS")
    ap.add_argument("--clp", type=float, help="pesos chilenos por dólar")
    ap.add_argument("--amazon", action="store_true", help="busca en amazon.com el precio de lo que no tiene costo")
    a = ap.parse_args()
    if a.amazon:
        items = json.loads(COSTS.read_text(encoding="utf-8"))["items"]
        catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
        costed = {m["name"] for m in (match(it["nombre"], catalog) for it in items) if m}
        refresh_amazon([p["name"] for p in catalog if p.get("in_stock") and p["name"] not in costed])
    text = build(a.blue or blue_sell(), a.clp or clp_per_usd())
    write_text_atomic(REPORT, text)
    print(text)


if __name__ == "__main__":
    main()

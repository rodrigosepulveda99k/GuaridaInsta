"""Cliente de la API oficial de Tienda Nube (lectura/escritura real de stock).

Distinto de guarida/catalog.py, que scrapea la tienda pública (solo lectura). Acá se usa el token de
una "aplicación a medida" generado en el Administrador de la tienda (Aplicaciones > Aplicaciones a medida).

  python -m guarida.tiendanube --list              # productos con su stock actual
  python -m guarida.tiendanube --set "Dixit" 3      # fija el stock de ese producto en 3 unidades
  python -m guarida.tiendanube --price "Dixit" 99900  # fija el precio de lista
"""
from __future__ import annotations

import argparse
import unicodedata
from difflib import SequenceMatcher

from guarida.common import load_env, session

API = "https://api.tiendanube.com/v1"
UA = "GuaridaDelTroll StockSync (laguaridadeltroll16@gmail.com)"


def norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(s).lower()) if unicodedata.category(c) != "Mn")


def client(env: dict | None = None) -> tuple[str, dict]:
    env = env or load_env()
    store_id, token = env["TN_STORE_ID"], env["TN_ACCESS_TOKEN"]
    return store_id, {"Authentication": f"bearer {token}", "User-Agent": UA}


def products(env: dict | None = None) -> list[dict]:
    """Todos los productos publicados, con sus variantes y stock."""
    store_id, headers = client(env)
    out, page = [], 1
    while True:
        r = session().get(f"{API}/{store_id}/products", headers=headers, params={"per_page": 200, "page": page}, timeout=60)
        if r.status_code == 404:  # no hay más páginas
            return out
        r.raise_for_status()
        batch = r.json()
        if not batch:
            return out
        out.extend(batch)
        page += 1


def find(name: str, items: list[dict] | None = None, env: dict | None = None) -> dict:
    """Producto por nombre exacto o el más parecido (igual criterio que content.find)."""
    items = items if items is not None else products(env)
    key = norm(name)
    named = [(norm((p.get("name") or {}).get("es") or ""), p) for p in items]
    exact = [p for n, p in named if n == key]
    if exact:
        return exact[0]
    scored = sorted(named, key=lambda np: -SequenceMatcher(None, key, np[0]).ratio())
    best_ratio = SequenceMatcher(None, key, scored[0][0]).ratio() if scored else 0
    if best_ratio < 0.6:
        raise KeyError(name)
    return scored[0][1]


def stock_of(product: dict) -> int:
    """Stock total (suma de variantes)."""
    return sum(v.get("stock") or 0 for v in product.get("variants", []))


def set_stock(product: dict, stock: int, env: dict | None = None) -> dict:
    """Fija el stock de la primera variante (el 99% de nuestros productos tiene una sola)."""
    store_id, headers = client(env)
    variant = product["variants"][0]
    r = session().put(f"{API}/{store_id}/products/{product['id']}/variants/{variant['id']}", headers=headers,
                      json={"stock": stock}, timeout=30)
    r.raise_for_status()
    return r.json()


def set_price(product: dict, price: float, env: dict | None = None) -> dict:
    """Fija el precio de lista de la primera variante."""
    store_id, headers = client(env)
    variant = product["variants"][0]
    r = session().put(f"{API}/{store_id}/products/{product['id']}/variants/{variant['id']}", headers=headers,
                      json={"price": f"{price:.2f}"}, timeout=30)
    r.raise_for_status()
    return r.json()


def create_product(name: str, description: str, price: float, stock: int, weight_kg: float,
                   dims_cm: tuple[float, float, float], published: bool = False, env: dict | None = None) -> dict:
    """Crea un producto nuevo (por defecto sin publicar, para revisar antes de que se vea en la tienda)."""
    store_id, headers = client(env)
    width, height, depth = dims_cm
    body = {"name": {"es": name}, "description": {"es": description}, "published": published,
           "variants": [{"price": f"{price:.2f}", "stock": stock, "weight": f"{weight_kg:.3f}",
                         "width": f"{width:.1f}", "height": f"{height:.1f}", "depth": f"{depth:.1f}"}]}
    r = session().post(f"{API}/{store_id}/products", headers=headers, json=body, timeout=60)
    r.raise_for_status()
    return r.json()


def add_image_url(product_id: int, url: str, env: dict | None = None) -> dict:
    store_id, headers = client(env)
    r = session().post(f"{API}/{store_id}/products/{product_id}/images", headers=headers, json={"src": url}, timeout=60)
    r.raise_for_status()
    return r.json()


def add_image_file(product_id: int, path, env: dict | None = None) -> dict:
    import base64
    from pathlib import Path
    store_id, headers = client(env)
    data = base64.b64encode(Path(path).read_bytes()).decode()
    r = session().post(f"{API}/{store_id}/products/{product_id}/images", headers=headers,
                       json={"attachment": data, "filename": Path(path).name}, timeout=60)
    r.raise_for_status()
    return r.json()


def add_stock(name: str, delta: int, items: list[dict] | None = None, env: dict | None = None) -> dict:
    """Suma (o resta, con delta negativo) al stock actual de un producto. No baja de 0."""
    product = find(name, items, env)
    new_stock = max(0, stock_of(product) + delta)
    return set_stock(product, new_stock, env)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--set", nargs=2, metavar=("NOMBRE", "STOCK"))
    ap.add_argument("--add", nargs=2, metavar=("NOMBRE", "DELTA"))
    ap.add_argument("--price", nargs=2, metavar=("NOMBRE", "PRECIO"))
    args = ap.parse_args(argv)
    if args.list:
        for p in products():
            print(f"{stock_of(p):>3}  {(p.get('name') or {}).get('es')}")
        return 0
    if args.set:
        name, stock = args.set
        product = find(name)
        set_stock(product, int(stock))
        print(f"{(product.get('name') or {}).get('es')}: stock -> {stock}")
        return 0
    if args.add:
        name, delta = args.add
        result = add_stock(name, int(delta))
        print(f"{name}: stock -> {result['stock']}")
        return 0
    if args.price:
        name, price = args.price
        product = find(name)
        result = set_price(product, float(price))
        print(f"{(product.get('name') or {}).get('es')}: precio -> {result['price']}")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Lee el catálogo público de Tienda Nube (sin API) y lo guarda en data/catalog.json."""
import json
import re
import time

import requests
from bs4 import BeautifulSoup

from guarida.common import session
from guarida.config import DATA, HEADERS, STORE as BASE

OUT = DATA / "catalog.json"


def get(url):
    r = session().get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def sitemap_links():
    """Productos publicados según sitemap.xml (incluye los que no salen en el listado paginado)."""
    r = session().get(f"{BASE}/sitemap.xml", headers=HEADERS, timeout=30)
    r.raise_for_status()
    urls = re.findall(r"<loc>\s*(https?://[^<\s]+/productos/[^<\s/?]+/?)\s*</loc>", r.text)
    return sorted({u if u.endswith("/") else u + "/" for u in urls})


def listing_links():
    links, page = [], 1
    while True:
        soup = get(f"{BASE}/productos/?page={page}")
        found = {
            a["href"].split("?")[0]
            for a in soup.find_all("a", href=re.compile(r"/productos/[^/?]+/?(\?.*)?$"))
        }
        new = found - set(links)
        if not new:
            return links
        links.extend(sorted(new))
        page += 1
        time.sleep(0.5)


def product_links():
    """Unión del listado paginado y el sitemap, sin duplicados (con '/' final)."""
    try:
        extra = sitemap_links()
    except requests.RequestException as e:
        print("sitemap no disponible:", e)
        extra = []
    return sorted({u if u.endswith("/") else u + "/" for u in [*listing_links(), *extra]})
def parse_product(url):
    soup = get(url)
    product = {}
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if item.get("@type") == "Product":
                product = item
    offer = product.get("offers") or {}
    if isinstance(offer, list):
        offer = offer[0] if offer else {}

    def og(prop):
        tag = soup.find("meta", property=prop)
        return tag.get("content") if tag else None

    image = product.get("image") or og("og:image")
    if isinstance(image, list):
        image = image[0] if image else None
    return {
        "url": url,
        "name": product.get("name") or og("og:title"),
        "description": product.get("description") or og("og:description"),
        "price": offer.get("price"),
        "currency": offer.get("priceCurrency", "ARS"),
        "in_stock": "InStock" in str(offer.get("availability", "")),
        "image": image,
        "sku": product.get("sku"),
    }


def main():
    items = []
    for url in product_links():
        try:
            items.append(parse_product(url))
        except requests.RequestException as e:
            print("skip", url, e)
        time.sleep(0.5)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(items)} productos -> {OUT}")


if __name__ == "__main__":
    main()

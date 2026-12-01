"""Descarga todas las fotos de cada producto a assets/products/<slug>/ para poder editarlas.

Uso: python -m guarida.assets [party_games.json]
"""
import json
import re
import sys
from pathlib import Path

import requests
import truststore
from bs4 import BeautifulSoup

truststore.inject_into_ssl()

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "assets" / "products"
HEADERS = {"User-Agent": "Mozilla/5.0 (GuaridaMarketingBot)"}
IMG = re.compile(r"(?:https:)?//[^\"'\s\\()]*mitiendanube\.com/stores/[^\"'\s\\()]*?/products/[^\"'\s\\()]+?\.(?:webp|jpg|png)")


def slug(url):
    return url.rstrip("/").rsplit("/", 1)[-1]


def image_urls(html):
    """Fotos de la galería del producto (sin los productos relacionados), en la mayor resolución."""
    soup = BeautifulSoup(html, "html.parser")
    parts = [str(t) for t in soup.select("img.js-product-slide-img, .js-product-slide a, [data-fancybox]")]
    parts += [m.get("content", "") for m in soup.select('meta[property="og:image"]')]
    best = {}
    for u in IMG.findall(" ".join(parts)):
        u = "https:" + u if u.startswith("//") else u
        u = u.replace("http://", "https://")
        m = re.match(r"(.*)-(\d+)-(\d+)\.(\w+)$", u)
        key, size = (m.group(1), int(m.group(2))) if m else (u, 0)
        if key not in best or size > best[key][0]:
            best[key] = (size, u)
    return [u for _, u in best.values()]


def fetch(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=40)
            return r
        except requests.RequestException:
            if i == tries - 1:
                raise


def download(product):
    folder = DEST / slug(product["url"])
    if any(folder.glob("*.webp")):
        return folder, len(list(folder.glob("*.webp")))
    html = fetch(product["url"]).text
    urls = image_urls(html)
    folder.mkdir(parents=True, exist_ok=True)
    for i, u in enumerate(urls, 1):
        big = re.sub(r"-\d+-\d+\.", "-1024-1024.", u)
        r = fetch(big)
        if r.status_code != 200:
            r = fetch(u)
        r.raise_for_status()
        (folder / f"{i}.webp").write_bytes(r.content)
    return folder, len(urls)


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "party_games.json"
    for p in json.loads(src.read_text(encoding="utf-8")):
        try:
            folder, n = download(p)
            print(f"{n:2d} fotos  {folder.name}", flush=True)
        except Exception as e:
            print(f"ERROR {slug(p['url'])}: {type(e).__name__}", flush=True)

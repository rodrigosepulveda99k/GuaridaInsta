"""Fotos de los rompecabezas desde Amazon -> assets/gallery/<slug>/NN.jpg + sources.json

  python -m guarida.puzzles
"""
import json
import re
import time

import requests
import truststore
from bs4 import BeautifulSoup

from guarida import assets, content

truststore.inject_into_ssl()

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "en-US,en;q=0.9", "Accept": "text/html,application/xhtml+xml"}
DEST = content.ROOT / "assets" / "gallery"
MAX = 8

# producto de la tienda -> (búsqueda, palabras que debe tener el título)
PUZZLES = {
    "Rompecabezas - A sunday afternoon on the island of la grand jatte - 2000 piezas":
        ("La Grande Jatte jigsaw puzzle 2000 pieces Seurat", ["jatte"]),
    "Rompecabezas Eibsee Lake - 1000 piezas": ("Eibsee Lake 1000 piece jigsaw puzzle", ["eibsee", "1000"]),
    "Rompecabezas Disney - 2000 piezas": ("Disney 2000 piece jigsaw puzzle", ["disney", "2000"]),
    "Rompecabezas The Starry Night - 2000 piezas":
        ("RoseArt Kodak Masters Starry Night 2000 piece puzzle", ["starry", "2000"]),
    "Rompecabezas Bear Village - 2000 piezas": ("Nattork Bear Village 2000 piece puzzle", ["bear", "village"]),
    "Rompecabezas Color Cactus - 1000 piezas": ("Pickforu Color Cactus 1000 piece puzzle", ["cactus", "1000"]),
    "Rompecabezas Emerald Peacock - 1000 piezas":
        ("Cross & Glory Emerald Peacock 1000 piece puzzle", ["peacock", "1000"]),
    "Rompecabezas Mosaic Tree of Life - 1000 piezas":
        ("Pickforu Mosaic Tree of Life 1000 piece puzzle", ["tree of life", "1000"]),
    "Rompecabezas Petals & Pages - 1000 piezas": ("Petals & Pages 1000 piece jigsaw puzzle", ["petals", "pages"]),
    "Rompecabezas Poppies Panorama - 1000 piezas":
        ("Cross & Glory Poppies Panorama 1000 piece puzzle", ["poppies", "1000"]),
    "Rompecabezas Tree of Life - 1000 piezas": ("Tree of Life 1000 piece jigsaw puzzle", ["tree of life", "1000"]),
}


def search(query):
    r = requests.get("https://www.amazon.com/s", params={"k": query}, headers=H, timeout=40)
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for div in soup.select("div[data-asin]"):
        asin = div.get("data-asin")
        h2 = div.select_one("h2")
        if asin and h2:
            out.append((asin, h2.get_text(" ", strip=True)))
    return out


def images(asin):
    html = requests.get(f"https://www.amazon.com/dp/{asin}", headers=H, timeout=40).text
    urls = list(dict.fromkeys(re.findall(r'"hiRes":"(https://m\.media-amazon\.com/images/I/[^"]+)"', html)))
    if not urls:
        urls = list(dict.fromkeys(re.findall(r'"large":"(https://m\.media-amazon\.com/images/I/[^"]+)"', html)))
    return urls[:MAX]


def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower())


def main():
    for name, (query, words) in PUZZLES.items():
        product = content.find(re.sub(r"\s*[-–]\s*\d+ piezas$", "", name))
        folder = DEST / assets.slug(product["url"])
        if (folder / "sources.json").exists():
            print("ya estaba", folder.name)
            continue
        hit = next(((a, t) for a, t in search(query) if all(w in norm(t) for w in words)), None)
        time.sleep(2)
        if not hit:
            print(f" 0 fotos  {folder.name:50s} sin match en Amazon")
            continue
        urls = images(hit[0])
        folder.mkdir(parents=True, exist_ok=True)
        saved = []
        for i, u in enumerate(urls, 1):
            (folder / f"{i:02d}.jpg").write_bytes(requests.get(u, headers=H, timeout=60).content)
            saved.append({"file": f"{i:02d}.jpg", "url": u})
        (folder / "sources.json").write_text(json.dumps(
            {"tienda": product["name"], "fuente": "Amazon", "asin": hit[0], "titulo_amazon": hit[1],
             "pagina": f"https://www.amazon.com/dp/{hit[0]}", "imagenes": saved}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print(f"{len(saved):2d} fotos  {folder.name:50s} {hit[1][:70]}", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()

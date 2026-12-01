"""Biblioteca local de imágenes por juego: assets/gallery/<slug-de-la-tienda>/NN.jpg + sources.json

Fuente: galería de BoardGameGeek (fotos de la caja, componentes y partidas). Revisar el uso de cada imagen
antes de publicarla: son fotos de editoriales y de usuarios de BGG.

  python -m guarida.gallery                # todos los juegos del calendario
  python -m guarida.gallery "Harmonies"    # solo uno
"""
import json
import re
import sys
import time

import requests
import truststore

from guarida import assets, content, plan

truststore.inject_into_ssl()

DEST = content.ROOT / "assets" / "gallery"
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
PER_GAME = 10
# nombre en la tienda -> búsqueda en BGG (cuando el nombre local no coincide)
QUERY = {
    "Taco, gato, cabra, queso, pizza": "Taco Cat Goat Cheese Pizza",
    "Aventureros al Tren": "Ticket to Ride",
    "Código Secreto": "Codenames",
    "La Guerra del Anillo": "War of the Ring Second Edition",
    "El Jardin de Alicia": "Alice's Garden",
    "Experimento 626": "Experiment 626",
    "Pistas Cruzadas": "Cross Clues",
    "Experimento 626": "Stitch: Experimento 626",
    "Fantasma Blitz": "Ghost Blitz",
    "Llamagedón": "Llamageddon",
    "Pradera": "Meadow",
    "Oveja Oveja": "Oveja Oveja",
    "Sushi Go!": "Sushi Go!",
    "Coffee Rush Invierno": "Coffee Rush Winter",
    "Rompecabezas": None,
    "Salem": "Salem 1692",
    "H.D.P": None,
    "HDP Dibujame": None,
    "Amigos de Mierda": None,
    "Amigos de Mierda 2": None,
}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", content.norm(s)).strip()


def find_bgg(query):
    r = requests.get("https://boardgamegeek.com/search/boardgame", params={"q": query, "nosession": 1, "showcount": 8},
                     headers=H, timeout=30)
    r.raise_for_status()
    items = r.json().get("items", [])
    key = norm(query)
    exact = [i for i in items if norm(i["name"]) == key]
    close = [i for i in items if key in norm(i["name"]) or norm(i["name"]) in key]
    pick = exact or close
    return max(pick, key=lambda i: i.get("yearpublished") or 0) if exact else (pick[0] if pick else None)


def gallery(objectid, n):
    r = requests.get("https://api.geekdo.com/api/images", headers=H, timeout=30, params={
        "ajax": 1, "gallery": "all", "nosession": 1, "objecttype": "thing", "objectid": objectid,
        "pageid": 1, "showcount": n, "size": "thumb", "sort": "hot"})
    r.raise_for_status()
    return r.json().get("images", [])


def fetch_game(name):
    product = content.find(name)
    folder = DEST / assets.slug(product["url"])
    meta = folder / "sources.json"
    if meta.exists():
        return folder.name, "ya estaba", 0
    query = QUERY.get(name, name)
    if query is None:
        return folder.name, "sin equivalente en BGG (usar fotos de la tienda)", 0
    hit = find_bgg(query)
    if not hit:
        return folder.name, f"sin match para '{query}'", 0
    imgs = gallery(hit["objectid"], PER_GAME)
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, im in enumerate(imgs, 1):
        url = im.get("imageurl_lg") or im.get("imageurl")
        if not url:
            continue
        try:
            data = requests.get(url, headers=H, timeout=60).content
        except requests.RequestException:
            continue
        (folder / f"{i:02d}.jpg").write_bytes(data)
        saved.append({"file": f"{i:02d}.jpg", "url": url, "imageid": im.get("imageid"), "caption": im.get("caption"),
                      "bgg_page": f"https://boardgamegeek.com/boardgame/{hit['objectid']}"})
        time.sleep(0.3)
    meta.write_text(json.dumps({"tienda": product["name"], "bgg_name": hit["name"], "bgg_id": hit["objectid"],
                                "imagenes": saved}, ensure_ascii=False, indent=1), encoding="utf-8")
    return folder.name, f"BGG: {hit['name']} ({hit.get('yearpublished')})", len(saved)


def main():
    names = sys.argv[1:] or list(dict.fromkeys(n for e in plan.ENTRIES for n in e["products"]))
    if not sys.argv[1:]:
        names += ["Catan"] if "Catan" not in names else []
    for n in names:
        try:
            slug, info, k = fetch_game(n)
            print(f"{k:2d} fotos  {slug:40s} {info}", flush=True)
        except Exception as e:
            print(f"ERROR {n}: {type(e).__name__} {e}", flush=True)


if __name__ == "__main__":
    main()

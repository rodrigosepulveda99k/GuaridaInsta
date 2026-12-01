"""Carrusel de Party Games (varios juegos).

  python -m guarida.party            # genera las láminas en data/img/ (sin subir ni publicar)
  python -m guarida.party --publish  # sube a catbox.moe y publica el carrusel
"""
import argparse
import json
import random
from pathlib import Path

from guarida import images, instagram

ROOT = Path(__file__).resolve().parent.parent
CATEGORY_URL = "https://www.guaridadeltroll.com.ar/party-games-13hnv/"
SKIP = ("nsfw", "expansion", "taco cumple", "face change", "unstable")


def pick(count=5):
    games = json.loads((ROOT / "data" / "party_games.json").read_text(encoding="utf-8"))
    games = [g for g in games if not any(s in g["name"].lower() for s in SKIP)]
    random.Random(7).shuffle(games)
    return games[:count]


def caption(games):
    names = "\n".join(f"• {g['name']}" for g in games)
    return (
        "¿Cuál de estos party games ya jugaste? 🎉\n\n"
        "Elegí uno para tu próxima juntada y fijate quién se ríe más fuerte:\n\n"
        f"{names}\n\n"
        "💸 10% OFF por transferencia o efectivo\n"
        "💳 3 cuotas sin interés con tarjeta de crédito\n"
        "📦 Envíos a todo el país\n"
        "📍 Abrimos local el 12/12 en Paseo Alta Italia, local 12\n\n"
        f"🛒 Todos los party games: {CATEGORY_URL}\n"
        "(Copiá el link o entrá desde la bio)\n\n"
        "¿Cuál es tu favorito? ¡Los leemos! 👀\n"
        ".\n.\n.\n.\n.\n"
        + instagram_tags()
    )


def instagram_tags():
    return "#juegosdemesa #partygames #boardgames #guaridadeltroll #mendoza #noche_de_juegos"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true")
    args = ap.parse_args()

    games = pick()
    slides = images.party_slides(games)
    images.OUT.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(slides, 1):
        s.save(images.OUT / f"party_{i}.jpg", "JPEG", quality=92)
    text = caption(games)
    print(f"{len(slides)} láminas en {images.OUT}\n\n{text}\n")
    if not args.publish:
        print("DRY-RUN: no se subió ni publicó nada. Usá --publish.")
        return
    urls = [images.upload(s, f"party_{i}.jpg") for i, s in enumerate(slides, 1)]
    print("Publicado, id:", instagram.publish_carousel(urls, text, instagram.load_env()))


if __name__ == "__main__":
    main()

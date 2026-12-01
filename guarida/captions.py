"""Genera captions de Instagram a partir de data/catalog.json.

Uso: python -m guarida.captions [tipo] [cantidad]
Tipos: destacado, transferencia, cuotas, finde  (default: todos)
Salida: data/campaigns.json (lista de posts con imagen + caption).
"""
import json
import random
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
STORE = "https://www.guaridadeltroll.com.ar"
TAGS = "#juegosdemesa #boardgames #guaridadeltroll #mendoza #maipu #juegosdecartas #noche_de_juegos"


CTA = "🛒 {url}\n(Copiá el link o entrá desde la bio)"
TEMPLATES = {
    "destacado": [
        "¿Quién dijo que las juntadas con amigos eran aburridas? 🧌\n\n{name} llegó a la Guarida y va a arruinar amistades de la mejor manera 😈\n\n" + CTA,
        "Tu próxima noche de juegos tiene nombre: {name} 🎲\n\nTraelo a la mesa y fijate quién aguanta hasta la última ronda.\n\n" + CTA,
        "Spoiler: con {name} nadie se va temprano 🃏\n\nEl troll lo probó y lo recomienda.\n\n" + CTA,
    ],
    "transferencia": [
        "¿Sabías que pagando por transferencia o en efectivo tenés 10% de descuento? 💸\n\nAprovechalo con {name} y ahorrá para el próximo juego.\n\n" + CTA,
    ],
    "cuotas": [
        "¿Querés {name} pero no todo de golpe? 😏\n\nPagalo con tarjeta de crédito en 3 cuotas sin interés. (El 10% off es solo por transferencia o efectivo.)\n\n" + CTA,
    ],
    "finde": [
        "Se viene el finde y no tenés qué jugar 😱\n\n{name} soluciona eso. Enviamos a todo el país por Correo Argentino 📦\n\n" + CTA,
        "¿Plan para el finde? Mesa, amigos y {name} 🎲\n\nRetiro en Maipú o envío a todo el país.\n\n" + CTA,
    ],
}


def build(product, kind, rng):
    text = rng.choice(TEMPLATES[kind]).format(name=product["name"], url=product["url"])
    return {
        "kind": kind,
        "product": product["name"],
        "image": product["image"],
        "caption": f"{text}\n\n{TAGS}",
    }


def main():
    kind = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in TEMPLATES else None
    count = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 7
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    stock = [p for p in catalog if p["in_stock"] and p["price"] and p["image"]]
    rng = random.Random()
    posts = [
        build(p, kind or rng.choice(list(TEMPLATES)), rng)
        for p in rng.sample(stock, min(count, len(stock)))
    ]
    (DATA / "campaigns.json").write_text(
        json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"{len(posts)} posts -> data/campaigns.json\n")
    print(posts[0]["caption"])


if __name__ == "__main__":
    main()

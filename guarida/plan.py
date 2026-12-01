"""Calendario de diciembre: 1 publicación por día a las 13:00.

  python -m guarida.plan            # genera data/calendar/<fecha>/slide_N.jpg y data/calendar.json
  python -m guarida.plan --day 5    # solo ese día (para revisar)
"""
import argparse
from datetime import date

from guarida import catan, content
from guarida.common import write_json_atomic
from guarida.images import THEMES

YEAR = 2026
FLYER_DAYS = {3, 6, 9, 11, 12, 15, 18, 21, 24, 27, 30}


def E(day, kind, products, hook, intro, question, **kw):
    return {"day": day, "kind": kind, "products": products, "hook": hook, "intro": intro, "question": question, **kw}


ENTRIES = [
    E(1, "catan", [], "", "", ""),
    E(2, "info", ["Coffee Rush", "Coffee Rush Invierno"], "Coffee Rush vs Coffee Rush Invierno: ¿qué cambia?",
      "La cafetería más caótica de la mesa ahora tiene versión invernal. Te contamos qué es distinto.", "¿CUÁL ELEGÍS?",
      panels=[("Qué cambia", ["Tablero modular: armalo al azar o como quieras",
                              "Bebidas de temporada en el menú",
                              "Naranjas como ingrediente nuevo y hielos con forma de muñeco de nieve"]),
              ("Más estrategia", ["Mejoras: elegís 4 de 6 en cada partida",
                                  "Puntaje renovado: +2 por cada carta de 'me gusta', +5 por cada mejora activada y -1 por cada 'no me gusta'",
                                  "La misma tensión de preparar pedidos contra reloj"])],
      tags=["#coffeerush", "#boardgames"]),
    E(3, "info", ["Harmonies"], "Reseña: Harmonies, el juego de armar paisajes",
      "Elegís fichas de colores, armás tu paisaje y le das hogar a los animales. Tranquilo, lindo y muy adictivo.",
      "¿LO CONOCÉS?",
      panels=[("Qué trae la caja", ["1 tablero central y 4 tableros personales", "120 fichas de madera de colores",
                                    "Cubos de animal y una bolsa", "32 cartas de Animal y 10 de Espíritu de la naturaleza",
                                    "Cuadernillo de puntuación"]),
              ("Cómo se juega", ["Elegís fichas de colores del tablero central",
                                 "Las apilás en tu tablero: ríos, montañas, árboles y campos",
                                 "Cumplís cartas de animal para sumar puntos",
                                 "1 a 4 jugadores, desde 10 años, 30 minutos"])],
      tags=["#harmonies", "#boardgames"]),
    E(4, "versus", ["H.D.P", "HDP Dibujame"], "La saga H.D.P: ¿cuál es más zarpado?",
      "Dos juegos para adultos que no perdonan: el original de cartas y su hijo no deseado de dibujo.", "¿CUÁL JUGARÍAS?",
      tags=["#hdp", "#partygames"]),
    E(5, "producto", ["Dixit"], "¿Tu grupo adivina o se enreda?",
      "Cartas ilustradas, pistas creativas y mucha imaginación. Ganador del Spiel des Jahres 2010.", "¿LO JUGASTE?",
      tags=["#dixit", "#boardgames"]),
    E(6, "versus", ["Skull King", "Sushi Go!"], "¿Piratas o sushi? Elegí tu mazo",
      "Bazas con piratas para los que aman apostar, o armá el mejor menú de sushi pasando cartas.", "¿CUÁL ELEGÍS?",
      tags=["#skullking", "#sushigo"]),
    E(7, "lista", ["Flip 7", "Pistas Cruzadas", "Fantasma Blitz"], "Navidad en familia: 3 juegos para la mesa",
      "Reflejos, palabras y riesgo para jugar de todas las edades mientras esperan las 12.", "¿CUÁL ARMAMOS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(8, "versus", ["Amigos de Mierda", "Amigos de Mierda 2"], "Amigos de Mierda: ¿el 1 o la secuela?",
      "El party game de la previa y las juntadas, y la secuela que más amistades rompió.", "¿CUÁL ES TU FAVORITO?",
      tags=["#amigosdemierda", "#partygames"]),
    E(9, "producto", ["Coffee Rush Invierno"], "La cafetería más navideña de la mesa",
      "Preparás pedidos contra reloj en una cafetería invernal con tablero modular y bebidas de temporada. Para jugar en familia estas fiestas.",
      "¿LO ARMAMOS?", tags=["#coffeerush", "#navidad"]),
    E(10, "lista", ["Hanabi", "Magic Maze", "The Mind"], "¿Se animan a ganar (o perder) todos juntos?",
      "Tres cooperativos para que el grupo juegue del mismo lado.", "¿CUÁL JUGARÍAS?", tags=["#cooperativos"]),
    E(11, "producto", ["Oveja Oveja"], "¿Pensás por tu cuenta o seguís al rebaño?",
      "Party game en equipos donde gana quien mejor se mete en la cabeza de sus compañeros. Mañana abrimos local.",
      "¿SOS OVEJA?", tags=["#ovejaoveja", "#partygames"]),
    E(12, "lista", ["Azul Duel", "Patchwork", "7 Wonders Duel"], "Juegos para dos: elegí rival",
      "Tres duelos para jugar de a dos, de azulejos, retazos y civilizaciones.", "¿CON QUIÉN JUGÁS?",
      tags=["#juegosdedos"]),
    E(13, "versus", ["Wingspan", "Pradera"], "¿Aves o ecosistema? Elegí tu naturaleza",
      "Atraé aves a tu reserva o armá tu propio ecosistema con cartas.", "¿CUÁL ELEGÍS?", tags=["#wingspan"]),
    E(14, "producto", ["Sagrada"], "Armá el vitral más lindo de la mesa",
      "Convertite en artesano del vidrio y creá un vitral de la Sagrada Familia con dados de colores.",
      "¿TE ANIMÁS?", tags=["#sagrada"]),
    E(15, "lista", ["Odin", "Dnup", "Magical Athlete"], "Fáciles de explicar, difíciles de soltar",
      "Cartas rápidas y carreras caóticas para arrancar en menos de dos minutos.", "¿CUÁL EMPEZAMOS?",
      tags=["#juegosrapidos"]),
    E(16, "producto", ["Ark Nova"], "Armá tu propio zoológico",
      "Planificá y diseñá un zoológico moderno y científicamente administrado. Para los que aman la estrategia.",
      "¿SOS DE ESTRATEGIA?", tags=["#arknova", "#estrategia"]),
    E(17, "lista", ["Sushi GO Party", "Llamagedón", "Kittin"], "Navidad en familia, parte 2",
      "Festín de sushi, llamas contra un meteorito y gatitos para apilar. Risas aseguradas.", "¿CUÁL ELEGÍS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(18, "versus", ["Código Secreto", "Jinxo"], "¿Pensás igual que tu equipo?",
      "Dos juegos de palabras para descubrir quién conoce mejor a quién.", "¿CUÁL JUGARÍAS?", tags=["#juegosdepalabras"]),
    E(19, "producto", ["Aventureros al Tren"], "El clásico que se juega con toda la familia",
      "Acumulá cartas, conectá rutas en tren y completá tus destinos antes que el resto.", "¿YA LO JUGASTE?",
      tags=["#aventurerosaltren"]),
    E(20, "lista", ["Rompecabezas The Starry Night", "Rompecabezas Eibsee Lake", "Rompecabezas Tree of Life"],
      "Desconectá con un buen rompecabezas", "Para las tardes de calor, un buen mate y mil piezas por armar.",
      "¿CUÁL ARMARÍAS?", tags=["#rompecabezas", "#puzzles"]),
    E(21, "producto", ["King of Tokyo"], "¿Quién se queda con Tokio?",
      "Monstruos gigantes, dados y una pelea por la ciudad. Fácil de aprender y muy explosivo.", "¿QUÉ MONSTRUO SOS?",
      tags=["#kingoftokyo"]),
    E(22, "lista", ["Evergreen", "Garden Nation", "El Jardin de Alicia"], "Juegos relajados para después de la cena",
      "Plantá árboles, construí la ciudad de los gnomos o armá tu jardín pieza por pieza.", "¿CUÁL ELEGÍS?",
      tags=["#juegostranquilos"]),
    E(23, "lista", ["Taco, gato, cabra, queso, pizza", "Zombie Kittens", "Exploding Kittens"],
      "Se explican en 2 minutos", "Manotazos y gatitos explosivos para los que llegan con tiempo justo.",
      "¿CUÁL JUGARÍAS?", tags=["#partygames"]),
    E(24, "producto", ["Coffee Rush Invierno"], "Nochebuena con café y juegos",
      "Mientras esperás las 12, armá la cafetería invernal en la mesa. ¡Felices fiestas de parte de La Guarida del Troll!",
      "¿QUÉ JUGÁS HOY?", tags=["#navidad", "#nochebuena"]),
    E(25, "versus", ["Catan", "Aventureros al Tren"], "Después de Navidad: ¿Catan o trenes?",
      "Dos clásicos para estrenar en familia esta semana.", "¿CUÁL ELEGÍS?", tags=["#catan"]),
    E(26, "lista", ["Say my name", "Cover Your Assets", "Hues and Cues"], "Para las juntadas de fin de año",
      "Imitaciones, colores y cartas para robar bienes. Ideales para llenar la mesa.", "¿CUÁL JUGARÍAS?",
      tags=["#partygames"]),
    E(27, "lista", ["Salem", "One Night Ultimate Werewolf", "Experimento 626"], "¿Quién miente en tu mesa?",
      "Roles ocultos y deducción: descubrí a las brujas, al hombre lobo o al alien.", "¿CUÁL ELEGÍS?",
      tags=["#deduccionsocial"]),
    E(28, "producto", ["Taco vs Burrito"], "Tacos contra burritos: la guerra del almuerzo",
      "Estrategia y humor para preparar el mejor plato antes que tus rivales.", "¿TACO O BURRITO?",
      tags=["#tacovsburrito"]),
    E(29, "producto", ["Unmatched: Robin Hood vs Bigfoot"], "Robin Hood contra Bigfoot",
      "Combate táctico sin dados para dos jugadores. Cada héroe tiene su propio mazo y estilo.", "¿QUIÉN GANA?",
      tags=["#unmatched"]),
    E(30, "lista", ["Brass", "Agricola", "La Guerra del Anillo"], "Para los que juegan en serio",
      "Industrias, granjas y la Tierra Media: tres estrategias con mucha profundidad.", "¿CUÁL ELEGÍS?",
      tags=["#estrategia"]),
    E(31, "cierre", ["Catan", "Dixit", "Skull King", "Harmonies", "Coffee Rush Invierno"],
      "Cerramos el año jugando: ¿cuál fue tu juego del 2026?",
      "Gracias por jugar con nosotros. Contanos en los comentarios cuál fue tu favorito del año.",
      "¿CUÁL FUE EL TUYO?", tags=["#findeaño"]),
]


def theme_for(day: int) -> str:
    """Rota los temas de diseño; días consecutivos nunca repiten estilo."""
    names = list(THEMES)
    return names[day % len(names)]


def build(only=None):
    out = []
    for e in ENTRIES:
        if only and e["day"] != only:
            continue
        d = date(YEAR, 12, e["day"])
        opened = d >= date(YEAR, 12, 12)
        theme = theme_for(e["day"])
        end = "flyer" if e["day"] in FLYER_DAYS else "cta"
        if e["kind"] == "catan":
            slides, text, theme, end = catan.slides(), catan.caption(), "clasico", "cta"
        else:
            e = {**e, "end": end, "theme": theme}
            slides, text = content.build_slides(e, opened), content.caption(e, d)
        folder = content.ROOT / "data" / "calendar" / d.isoformat()
        folder.mkdir(parents=True, exist_ok=True)
        paths = []
        for i, s in enumerate(slides, 1):
            p = folder / f"slide_{i}.jpg"
            s.save(p, "JPEG", quality=92)
            paths.append(p.relative_to(content.ROOT).as_posix())
        out.append({"date": d.isoformat(), "caption": text, "slides": paths, "kind": e["kind"], "theme": theme,
                    "end": end, "products": len(e.get("products", []))})
        print(d, e["kind"], len(slides), "láminas")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int)
    args = ap.parse_args()
    entries = build(args.day)
    if not args.day:
        write_json_atomic(content.ROOT / "data" / "calendar.json", entries)
        print("Calendario guardado:", len(entries), "días")


if __name__ == "__main__":
    main()

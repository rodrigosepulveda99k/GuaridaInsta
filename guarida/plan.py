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
    E(2, "info", ["Coffee Rush", "Coffee Rush Invierno"], "Coffee Rush vs Invierno: ¿en qué se diferencian?",
      "Mismo café a contrarreloj, pero la versión de invierno cambia bastante. ☕❄️\n\n🔹 Tablero: en el original el armado es fijo; en Invierno es modular y lo armás al azar.\n🔹 Menú: Invierno suma bebidas de temporada.\n🔹 Ingredientes: aparecen las naranjas y los hielos con forma de muñeco de nieve.\n🔹 Mejoras: elegís 4 de 6 en cada partida.\n🔹 Puntaje: +2 por cada carta de 'me gusta', +5 por cada mejora activada y -1 por cada 'no me gusta'.\n\nDeslizá y mirá la comparación.", "¿CUÁL ELEGÍS?",
      panels=[("Original vs Invierno", ["Tablero: fijo en el original, modular en Invierno",
                                        "Menú: bebidas de temporada solo en Invierno",
                                        "Ingredientes: Invierno suma naranjas y hielos de muñeco de nieve"]),
              ("Lo nuevo de Invierno", ["Mejoras: elegís 4 de 6 en cada partida",
                                        "Puntaje: +2 por 'me gusta', +5 por mejora activada y -1 por 'no me gusta'",
                                        "Variantes de armado: caos en el tablero o día de viento"]),
              ("Qué trae la caja de Invierno", ["1 tablero y 4 tableros de jugador", "24 fichas de mejora y 16 de ingrediente",
                                                 "102 fichas de ingrediente y 90 cartas de pedido",
                                                 "8 meeples, 15 galletitas y 12 vasos"])],
      tags=["#coffeerush", "#boardgames"]),
    E(3, "info", ["Harmonies"], "¿Y si tu mesa fuera un paisaje de postal?",
          "Elegís fichas de colores, las apilás y de a poco aparecen ríos, montañas y bosques. 🌿 Después llegan los animales a vivir ahí... si lo armaste bien. Tranquilo, lindísimo y de los que te hacen decir «una más».",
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
      "Dos juegos para adultos que no perdonan nada. 😈 El original, de cartas, y su hijo no deseado, de dibujo. Armá la juntada, repartí los lápices y preparate: después de esta noche nadie te vuelve a mirar igual.", "¿CUÁL JUGARÍAS?",
      tags=["#hdp", "#partygames"]),
    E(5, "producto", ["Dixit"], "¿Tu grupo adivina o se enreda?",
      "Una carta, una pista y cero certezas. 🎨 En Dixit ganás si tu pista es justa: ni tan obvia que todos acierten, ni tan rara que nadie la entienda. Ganador del Spiel des Jahres 2010 y rey de las sobremesas.", "¿LO JUGASTE?",
      tags=["#dixit", "#boardgames"]),
    E(6, "versus", ["Skull King", "Sushi Go!"], "¿Piratas o sushi? Elegí tu mazo",
      "Una mesa, dos formas de ganar. 🏴‍☠️🍣 En Skull King apostás cuántas bazas vas a ganar y rezás para que no te las roben; en Sushi Go! pasás cartas, armás el mejor menú y esperás que no te dejen sin tu favorita.", "¿CUÁL ELEGÍS?",
      tags=["#skullking", "#sushigo"]),
    E(7, "lista", ["Flip 7", "Pistas Cruzadas", "Fantasma Blitz"], "Navidad en familia: 3 juegos para la mesa",
      "Mientras se enfría el vitel toné, que gane la mesa. 🎄 Arriesgá con Flip 7, jugá con las palabras en Pistas Cruzadas y mantené los nervios en Fantasma Blitz: tres juegos para todas las edades, se explican en un minuto y terminan en carcajadas.", "¿CUÁL ARMAMOS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(8, "versus", ["Amigos de Mierda", "Amigos de Mierda 2"], "Amigos de Mierda: ¿el 1 o la secuela?",
      "El juego que pone a prueba hasta la amistad más sólida. 🔥 El primero es la previa perfecta y el 2 es la secuela que más charlas incómodas generó. Avisamos: lo que se dice en la mesa, no siempre queda en la mesa.", "¿CUÁL ES TU FAVORITO?",
      tags=["#amigosdemierda", "#partygames"]),
    E(9, "producto", ["Coffee Rush Invierno"], "La cafetería más navideña de la mesa",
      "Se viene el pedido más difícil del año: ¡todos a la vez! ☕🎄 Armás la cafetería invernal con tablero modular y bebidas de temporada, y corrés contra reloj para que ningún cliente espere. Una mesa de fiestas con olor a café.",
      "¿LO ARMAMOS?", tags=["#coffeerush", "#navidad"]),
    E(10, "lista", ["Hanabi", "Magic Maze", "The Mind"], "¿Se animan a ganar (o perder) todos juntos?",
      "Acá nadie gana solo. 🤝 Hanabi te obliga a dar pistas sin pasarte de la raya, Magic Maze te hace correr sin poder explicarte y The Mind te desafía a sincronizarte sin decir una palabra. Tres cooperativos para probar qué tan en sintonía está tu grupo.", "¿CUÁL JUGARÍAS?", tags=["#cooperativos"]),
    E(11, "producto", ["Oveja Oveja"], "¿Pensás por tu cuenta o seguís al rebaño?",
      "Se juega en equipos y gana quien mejor se mete en la cabeza de sus compañeros. 🐑 ¿Pensás como el rebaño o te animás a ir por tu cuenta? Mañana abrimos el local: caé a probarlo con tu grupo.",
      "¿SOS OVEJA?", tags=["#ovejaoveja", "#partygames"]),
    E(12, "lista", ["Azul Duel", "Patchwork", "7 Wonders Duel"], "Juegos para dos: elegí rival",
      "Ya abrimos y ya tenés plan para dos. ⚔️ Azulejos con Azul Duel, retazos con Patchwork y civilizaciones con 7 Wonders Duel: tres duelos para ver quién manda en la mesa.", "¿CON QUIÉN JUGÁS?",
      tags=["#juegosdedos"]),
    E(13, "versus", ["Wingspan", "Pradera"], "¿Aves o ecosistema? Elegí tu naturaleza",
      "Dos formas de jugar a ser la naturaleza. 🦅🌱 En Wingspan atraés aves a tu reserva y en Pradera armás tu propio ecosistema con cartas. Mucha belleza y mucha estrategia en cada turno.", "¿CUÁL ELEGÍS?", tags=["#wingspan"]),
    E(14, "producto", ["Sagrada"], "Armá el vitral más lindo de la mesa",
      "Cada dado es un pedazo de vidrio y cada decisión cuenta. 🪟 Sagrada te convierte en artesano de un vitral de la Sagrada Familia, con reglas de colores y números que complican todo. Lindo de ver, difícil de resolver.",
      "¿TE ANIMÁS?", tags=["#sagrada"]),
    E(15, "lista", ["Odin", "Dnup", "Magical Athlete"], "Fáciles de explicar, difíciles de soltar",
      "Dos minutos de reglas y ya estás jugando. ⚡ Cartas rápidas con Odin y Dnup, y carreras caóticas con Magical Athlete: para los que piden la próxima partida antes de terminar esta.", "¿CUÁL EMPEZAMOS?",
      tags=["#juegosrapidos"]),
    E(16, "producto", ["Ark Nova"], "Armá tu propio zoológico",
      "Pasá de administrador novato a director del mejor zoológico del mundo. 🦒 Ark Nova mezcla planificación, cartas y conservación en una estrategia profunda que te va a tener pensando el próximo turno toda la semana.",
      "¿SOS DE ESTRATEGIA?", tags=["#arknova", "#estrategia"]),
    E(17, "lista", ["Sushi GO Party", "Llamagedón", "Kittin"], "Navidad en familia, parte 2",
      "Festín, meteoritos y gatitos: ¡qué mesa! 🍣☄️🐱 En Sushi GO Party armás el mejor festín, en Llamagedón salvás a las llamas de un meteorito y en Kittin apilás gatitos sin que se caigan. Risas aseguradas con chicos y grandes.", "¿CUÁL ELEGÍS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(18, "versus", ["Código Secreto", "Jinxo"], "¿Pensás igual que tu equipo?",
      "Una pista mal dada y se pierde la partida. 🧠 Dos juegos de palabras para descubrir quién conoce mejor a quién en tu mesa... y quién te lee la mente (o no).", "¿CUÁL JUGARÍAS?", tags=["#juegosdepalabras"]),
    E(19, "producto", ["Aventureros al Tren"], "El clásico que se juega con toda la familia",
      "Un vagón más y te cortan la ruta. 🚂 Acumulá cartas, conectá ciudades y completá tus destinos antes de que el resto te bloquee el camino. Un clásico que junta a abuelos, padres y chicos.", "¿YA LO JUGASTE?",
      tags=["#aventurerosaltren"]),
    E(20, "lista", ["Rompecabezas The Starry Night", "Rompecabezas Eibsee Lake", "Rompecabezas Tree of Life"],
      "Desconectá con un buen rompecabezas", "Mate, tarde de calor y un montón de piezas por armar. 🧩 Tres opciones para desconectarte del celular: The Starry Night, Eibsee Lake o Tree of Life. ¿Con cuál empezás?",
      "¿CUÁL ARMARÍAS?", tags=["#rompecabezas", "#puzzles"]),
    E(21, "producto", ["King of Tokyo"], "¿Quién se queda con Tokio?",
      "Monstruos gigantes, dados y una sola ciudad. 🦖 En King of Tokyo tirás, pegás y arriesgás: quedarte en el centro da puntos, pero también te llueven los golpes. Fácil de aprender y muy explosivo.", "¿QUÉ MONSTRUO SOS?",
      tags=["#kingoftokyo"]),
    E(22, "lista", ["Evergreen", "Garden Nation", "El Jardin de Alicia"], "Juegos relajados para después de la cena",
      "Cuando ya no quedan ganas de gritar, pero sí de jugar. 🌳 Plantá árboles con Evergreen, construí la ciudad de los gnomos con Garden Nation o armá tu jardín pieza por pieza con El Jardín de Alicia.", "¿CUÁL ELEGÍS?",
      tags=["#juegostranquilos"]),
    E(23, "lista", ["Taco, gato, cabra, queso, pizza", "Zombie Kittens", "Exploding Kittens"],
      "Se explican en 2 minutos", "Manotazos, gatitos explosivos y cero tiempo para pensar. 💥 Para los que llegan justo y quieren jugar ya: Taco, gato, cabra, queso, pizza; Zombie Kittens y Exploding Kittens.",
      "¿CUÁL JUGARÍAS?", tags=["#partygames"]),
    E(24, "producto", ["Coffee Rush Invierno"], "Nochebuena con café y juegos",
      "Mientras esperás las 12, que la mesa no se enfríe. ☕🎄 Armá la cafetería invernal en familia y despedí la noche sirviendo pedidos. ¡Felices fiestas de parte de La Guarida del Troll!",
      "¿QUÉ JUGÁS HOY?", tags=["#navidad", "#nochebuena"]),
    E(25, "versus", ["Catan", "Aventureros al Tren"], "Después de Navidad: ¿Catan o trenes?",
      "Ya abriste los regalos, ahora toca competir. 🎁 Comerciá y construí en Catan o conectá rutas en Aventureros al Tren. Dos clásicos para estrenar en familia esta semana.", "¿CUÁL ELEGÍS?", tags=["#catan"]),
    E(26, "lista", ["Say my name", "Cover Your Assets", "Hues and Cues"], "Para las juntadas de fin de año",
      "Imitaciones, colores y cartas para robar bienes. 🎉 Tres juegos para llenar la mesa de gente y de risas antes del brindis.", "¿CUÁL JUGARÍAS?",
      tags=["#partygames"]),
    E(27, "lista", ["Salem", "One Night Ultimate Werewolf", "Experimento 626"], "¿Quién miente en tu mesa?",
      "Alguien acá está mintiendo. 🕵️ Descubrí a las brujas en Salem, al hombre lobo en One Night Ultimate Werewolf o al alien en Experimento 626. Roles ocultos, acusaciones y mucha desconfianza.", "¿CUÁL ELEGÍS?",
      tags=["#deduccionsocial"]),
    E(28, "producto", ["Taco vs Burrito"], "Tacos contra burritos: la guerra del almuerzo",
      "Esto es personal. 🌮🌯 Preparás el mejor plato antes que tus rivales, con estrategia y mucho humor. ¿De qué lado de la mesa estás?", "¿TACO O BURRITO?",
      tags=["#tacovsburrito"]),
    E(29, "producto", ["Unmatched: Robin Hood vs Bigfoot"], "Robin Hood contra Bigfoot",
      "Un arquero legendario contra una criatura de leyenda. 🏹 Combate táctico sin dados para dos jugadores, con mazo y estilo propios para cada héroe: acá ganás por cabeza, no por suerte.", "¿QUIÉN GANA?",
      tags=["#unmatched"]),
    E(30, "lista", ["Brass", "Agricola", "La Guerra del Anillo"], "Para los que juegan en serio",
      "Hay mesas que se juegan en serio. 🎲 Industrias en Brass, granjas en Agricola y la Tierra Media en La Guerra del Anillo: tres estrategias con muchísima profundidad para planear toda la tarde.", "¿CUÁL ELEGÍS?",
      tags=["#estrategia"]),
    E(31, "cierre", ["Catan", "Dixit", "Skull King", "Harmonies", "Coffee Rush Invierno"],
      "Cerramos el año jugando: ¿cuál fue tu juego del 2026?",
      "Gracias por jugar con nosotros este año. 🥂 Contanos en los comentarios cuál fue tu favorito del 2026... ¡y brindemos por muchas partidas más!",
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

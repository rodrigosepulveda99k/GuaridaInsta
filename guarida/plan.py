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
      labels=["EL ORIGINAL", "EDICIÓN INVIERNO"],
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
    E(3, "info", ["Harmonies"],     "Harmonies: armá tu propio paisaje",
          "Elegís fichas de terreno y las apilás en tu tablero para formar ríos, montañas y bosques. 🌿\nCuando cumplís el patrón de una carta, llega un animal y suma puntos.\nSe juega de 1 a 4, desde 10 años, en unos 30 minutos. Ganó el Swiss Gamers Award 2024.",
      "¿LO PROBARÍAS?",
      panels=[("Qué trae la caja", ["1 tablero central y 4 tableros personales", "120 fichas de madera de colores",
                                    "Cubos de animal y una bolsa", "32 cartas de Animal y 10 de Espíritu de la naturaleza",
                                    "Cuadernillo de puntuación"]),
              ("Cómo se juega", ["Elegís fichas de colores del tablero central",
                                 "Las apilás en tu tablero: ríos, montañas, árboles y campos",
                                 "Cumplís cartas de animal para sumar puntos",
                                 "1 a 4 jugadores, desde 10 años, 30 minutos"])],
      tags=["#harmonies", "#boardgames"]),
    E(4, "versus", ["H.D.P", "HDP Dibujame"],     "H.D.P: ¿cartas o dibujo?",
      "Dos juegos de humor negro, solo para adultos. 😈\n🔹 H.D.P: leés una frase incompleta y cada uno responde con una carta. Gana la más graciosa. De 4 a 12.\n🔹 H.D.P Dibujame: dibujás una consigna y otro la interpreta por escrito. Después se revela cómo cambió todo. De 4 a 8.", "¿CUÁL JUGARÍAS?",
      tags=["#hdp", "#partygames"]),
    E(5, "producto", ["Dixit"],     "Dixit: una carta, una pista",
      "Das una pista sobre tu carta y el resto busca la que mejor le calza. 🎨\nTe conviene que algunos la encuentren, pero no todos.\nSon 84 cartas ilustradas, sin texto. De 3 a 8 jugadores, desde 8 años. Ganó el Spiel des Jahres 2010.", "¿LO JUGASTE?",
      tags=["#dixit", "#boardgames"]),
    E(6, "versus", ["Skull King", "Sushi Go!"],     "¿Piratas o sushi?",
      "Dos juegos de cartas, dos estilos. 🏴‍☠️🍣\n🔹 Skull King: apostás cuántas bazas vas a ganar y ganás si acertás justo. Las cartas especiales cambian todo. De 2 a 8, 30-45 min.\n🔹 Sushi Go!: elegís una carta y pasás el resto. Armás tu menú en 3 rondas. De 2 a 5, 15 min.", "¿CUÁL ELEGÍS?",
      tags=["#skullking", "#sushigo"]),
    E(7, "lista", ["Flip 7", "Pistas Cruzadas", "Fantasma Blitz"],     "3 juegos rápidos para Navidad",
      "Para la sobremesa, cuando ya nadie quiere levantarse. 🎄\n🔹 Flip 7: das vuelta cartas y decidís cuándo plantarte. Si repetís número, perdés la ronda.\n🔹 Pistas Cruzadas: una palabra que conecte fila y columna, y el equipo adivina la casilla.\n🔹 Fantasma Blitz: agarrá primero el objeto correcto.", "¿CUÁL ARMAMOS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(8, "versus", ["Amigos de Mierda", "Amigos de Mierda 2"],     "Amigos de Mierda: ¿el 1 o el 2?",
      "Se lee una pregunta y, a la cuenta de tres, todos señalan a quien mejor encaja. 🔥\nQuien recibe más dedos se lleva la carta, y gana el primero en juntar cinco.\nCada caja trae 110 cartas, solo para adultos. El 2 se juega solo o mezclado con el primero.", "¿CUÁL ES TU FAVORITO?",
      tags=["#amigosdemierda", "#partygames"]),
    E(9, "producto", ["Coffee Rush Invierno"],     "Coffee Rush Invierno: la cafetería navideña",
      "Atendés los pedidos de todos los clientes a la vez, contra reloj. ☕🎄\nEl tablero es modular y las bebidas son de temporada, con rodajas de naranja y hielo con forma de muñeco de nieve.\nCada like suma 2 puntos y cada dislike resta 1.",
      "¿LO ARMAMOS?", tags=["#coffeerush", "#navidad"]),
    E(10, "lista", ["Hanabi", "Magic Maze", "The Mind"],     "Cooperativos: ganan todos o pierde la mesa",
          "Tres juegos para jugar en equipo. 🤝\n🔹 Hanabi: ves las cartas de los demás, pero no las tuyas. Ganó el Spiel des Jahres 2013.\n🔹 Magic Maze: cuatro héroes, un reloj y casi nada de hablar. De 1 a 8.\n🔹 The Mind: poner cartas del 1 al 100 en orden, sin decir una palabra.", "¿CUÁL JUGARÍAS?", tags=["#cooperativos"]),
    E(11, "producto", ["Oveja Oveja"],     "Oveja Oveja: ¿pensás como el grupo?",
          "Juego por equipos: todos completan frases a la vez y arriesgan las cartas que acumularon. 🐑\nSon 240 cartas, de 3 a 9 jugadores, desde 12 años, en unos 20 minutos.\nPerfecto para una juntada con mucha gente.",
      "¿SOS OVEJA?", tags=["#ovejaoveja", "#partygames"]),
    E(12, "lista", ["Azul Duel", "Patchwork", "7 Wonders Duel"],     "Juegos para dos: ¿cuál es el tuyo?",
          "Tres duelos, tres estilos. ⚔️\n🔹 Azul Duel: elegís azulejos y lo que sobra le queda al rival.\n🔹 Patchwork: encajás parches en tu tablero de 9x9 y el tiempo marca el turno.\n🔹 7 Wonders Duel: armás tu civilización y ganás por puntos, ciencia o ejército.", "¿CON QUIÉN JUGÁS?",
      tags=["#juegosdedos"]),
    E(13, "versus", ["Wingspan", "Pradera"],     "Wingspan vs Pradera: ¿qué cambia?",
          "Dos juegos de naturaleza con ilustraciones hermosas. 🦅🌱\n🔹 Wingspan: sumás aves a tus hábitats y armás un motor de acciones. De 1 a 5, 40-70 min. Ganó el Kennerspiel des Jahres 2019.\n🔹 Pradera: reclutás cartas del mercado y encadenás símbolos y requisitos. De 1 a 4, 60-90 min.", "¿CUÁL ELEGÍS?", tags=["#wingspan"]),
    E(14, "producto", ["Sagrada"],     "Sagrada: armá tu vitral con dados",
          "Elegís dados y los colocás en tu vitral, respetando reglas de color y número. 🪟\nSon 90 dados, de 1 a 4 jugadores, en 30-45 minutos.\nLas reseñas elogian lo lindo que se ve y lo fácil que se aprende.",
      "¿TE ANIMÁS?", tags=["#sagrada"]),
    E(15, "lista", ["Odin", "Dnup", "Magical Athlete"],     "Magical Athlete: carreras de dados con poderes",
          "Una carrera donde cada atleta rompe las reglas a su manera. ⚡\nHay 36 atletas con poderes distintos, de 2 a 6 jugadores, 30 minutos.\nLas reseñas lo definen como puro caos divertido: ideal para reírse, no para planear.", "¿CUÁL EMPEZAMOS?",
      tags=["#juegosrapidos"]),
    E(16, "producto", ["Ark Nova"],     "Ark Nova: armá tu zoológico",
          "Construís tu zoológico y sumás puntos por proteger especies. 🦒\nUsás cinco cartas de acción y su posición define cuán fuertes son.\nSon 255 cartas, de 1 a 4 jugadores, 90-150 minutos. Las reseñas elogian la variedad y avisan que lleva tiempo aprenderlo.",
      "¿SOS DE ESTRATEGIA?", tags=["#arknova", "#estrategia"]),
    E(17, "lista", ["Sushi GO Party", "Llamagedón", "Kittin"], "Navidad en familia, parte 2",
          "Tres juegos para chicos y grandes. 🎄\n🔹 Sushi Go Party!: elegís y pasás cartas para armar tu menú. De 2 a 8, 20 min.\n🔹 Llamagedón: construís y defendés tu refugio antes de que llegue el meteorito. 10 min.\n🔹 Kittin: apilás gatitos según la carta, más rápido que el resto. De 2 a 8.", "¿CUÁL ELEGÍS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(18, "versus", ["Código Secreto", "Jinxo"],     "Código Secreto vs Jinxo: ¿qué cambia?",
          "Dos juegos de palabras para el grupo. 🧠\n🔹 Código Secreto: un jefe da pistas de una palabra a su equipo para encontrar agentes. Spiel des Jahres 2016.\n🔹 Jinxo: todos escriben a la vez y suman si coinciden con una sola persona. Spiel des Jahres 2026.", "¿CUÁL JUGARÍAS?", tags=["#juegosdepalabras"]),
    E(19, "producto", ["Aventureros al Tren"],     "Aventureros al Tren: conectá ciudades",
          "Juntás cartas de vagón y reclamás rutas para unir tus ciudades. 🚂\nGanó el Spiel des Jahres 2004. De 2 a 5 jugadores, desde 8 años, 30-60 min.\nLas reseñas lo destacan por lo fácil de aprender y la tensión de que te bloqueen el camino.", "¿YA LO JUGASTE?",
      tags=["#aventurerosaltren"]),
    E(20, "lista", ["Rompecabezas The Starry Night", "Rompecabezas Eibsee Lake", "Rompecabezas Tree of Life"],
      "Desconectá con un buen rompecabezas", "Mate, tarde de calor y un montón de piezas por armar. 🧩 Tres opciones para desconectarte del celular: The Starry Night, Eibsee Lake o Tree of Life. ¿Con cuál empezás?",
      "¿CUÁL ARMARÍAS?", tags=["#rompecabezas", "#puzzles"]),
    E(21, "producto", ["King of Tokyo"],     "King of Tokyo: ¿quién se queda con Tokio?",
          "Monstruos que tiran dados para atacar, curarse y sumar puntos. 🦖\nQuedarte en Tokio da puntos, pero recibís los golpes de todos.\nDe 2 a 6 jugadores, desde 8 años, 30 minutos. Ganó el Golden Geek Party Game 2012.", "¿QUÉ MONSTRUO SOS?",
      tags=["#kingoftokyo"]),
    E(22, "lista", ["Evergreen", "Garden Nation", "El Jardin de Alicia"],     "Juegos tranquilos para después de cenar",
          "Tres juegos para jugar sin apuro. 🌳\n🔹 Evergreen: elegís biomas y plantás árboles evitando las sombras. De 1 a 4.\n🔹 Garden Nation: construís edificios y cumplís objetivos, eligiendo dónde y quién juega después. De 2 a 4.\n🔹 El Jardín de Alicia: armás tu jardín con losetas en unos 30 minutos. De 1 a 4.", "¿CUÁL ELEGÍS?",
      tags=["#juegostranquilos"]),
    E(23, "lista", ["Taco, gato, cabra, queso, pizza", "Zombie Kittens", "Exploding Kittens"],
      "Se explican en 2 minutos", "Tres juegos para jugar ya. 💥\n🔹 Taco, gato, cabra, queso, pizza: decís la secuencia y golpeás el mazo cuando coincide con la carta.\n🔹 Exploding Kittens: robás cartas y evitás al gato explosivo.\n🔹 Zombie Kittens: lo mismo, pero los eliminados pueden volver.",
      "¿CUÁL JUGARÍAS?", tags=["#partygames"]),
    E(24, "producto", ["Coffee Rush Invierno"], "Nochebuena con café y juegos",
      "Mientras esperás las 12, que la mesa no se enfríe. ☕🎄 Armá la cafetería invernal en familia y despedí la noche sirviendo pedidos. ¡Felices fiestas de parte de La Guarida del Troll!",
      "¿QUÉ JUGÁS HOY?", tags=["#navidad", "#nochebuena"]),
    E(25, "versus", ["Catan", "Aventureros al Tren"],     "Catan vs Aventureros al Tren",
          "Dos clásicos, dos formas de ganar. 🎲\n🔹 Catan: los dados dan recursos y negociás para construir. De 3 a 4, 60-75 min.\n🔹 Aventureros al Tren: juntás cartas de vagón y reclamás rutas. De 2 a 5, 30-60 min.", "¿CUÁL ELEGÍS?", tags=["#catan"]),
    E(26, "lista", ["Say my name", "Cover Your Assets", "Hues and Cues"], "Para las juntadas de fin de año",
          "Tres juegos para mesas con mucha gente. 🎉\n🔹 Say My Name: equipos que adivinan títulos y personajes con pistas y mímica. De 4 a 12.\n🔹 Cover Your Assets: formás parejas de bienes y robás las del resto. De 2 a 6.\n🔹 Hues and Cues: describís un color con una o dos palabras para que lo ubiquen en el tablero. De 3 a 10.", "¿CUÁL JUGARÍAS?",
      tags=["#partygames"]),
    E(27, "lista", ["Salem", "One Night Ultimate Werewolf", "Experimento 626"], "¿Quién miente en tu mesa?",
          "Tres juegos de roles ocultos. 🕵️\n🔹 Salem 1692: acusás y descubrís a las brujas. De 2 a 12.\n🔹 One Night Ultimate Werewolf: cada uno actúa una sola noche, debaten y votan. 10 min.\n🔹 Experimento 626: deducción rápida con 22 cartas. De 2 a 5, 10 min.", "¿CUÁL ELEGÍS?",
      tags=["#deduccionsocial"]),
    E(28, "producto", ["Taco vs Burrito"],     "Taco vs Burrito: armá tu comida",
          "Armás la comida más valiosa y saboteás la de los demás. 🌮🌯\nSon 60 cartas, de 2 a 4 jugadores, entre 15 y 45 minutos.\nOjo: una carta puede destruir un plato entero.", "¿TACO O BURRITO?",
      tags=["#tacovsburrito"]),
    E(29, "producto", ["Unmatched: Robin Hood vs Bigfoot"], "Robin Hood contra Bigfoot",
          "Duelo para dos con héroes muy distintos. 🏹\nCada uno tiene su miniatura y su mazo de 30 cartas.\nPartidas de 10 a 20 minutos. Las reseñas elogian el arte y la táctica.", "¿QUIÉN GANA?",
      tags=["#unmatched"]),
    E(30, "lista", ["Brass", "Agricola", "La Guerra del Anillo"], "Para los que juegan en serio",
          "Tres juegos de estrategia para toda la tarde. 🎲\n🔹 Brass: Birmingham: construís industrias y redes. De 2 a 4, 60-120 min.\n🔹 Agricola: desarrollás tu granja y alimentás a la familia. De 1 a 4, unos 90 min.\n🔹 La Guerra del Anillo: Pueblos Libres contra la Sombra. De 2 a 4, 150-240 min.", "¿CUÁL ELEGÍS?",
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

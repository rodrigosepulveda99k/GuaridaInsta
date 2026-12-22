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
FLYER_DAYS = {7, 9, 11, 12, 15}  # el flyer de apertura arranca el lunes 7; después del 15 no se repite
# Solo algunos días llevan el toque navideño (nieve y marco dorado), siempre con la paleta de la marca.
XMAS_DAYS = {7, 9, 17, 24, 25}


def E(day, kind, products, hook, intro, question, **kw):
    return {"day": day, "kind": kind, "products": products, "hook": hook, "intro": intro, "question": question, **kw}

P2000 = ["Rompecabezas The Starry Night - 2000 piezas", "Rompecabezas - A sunday afternoon on the island of la grand jatte - 2000 piezas",
         "Rompecabezas Bear Village - 2000 piezas", "Rompecabezas Disney - 2000 piezas"]
P1000 = ["Rompecabezas Eibsee Lake - 1000 piezas", "Rompecabezas Tree of Life - 1000 piezas",
         "Rompecabezas Mosaic Tree of Life - 1000 piezas", "Rompecabezas Emerald Peacock - 1000 piezas",
         "Rompecabezas Color Cactus - 1000 piezas", "Rompecabezas Petals & Pages - 1000 piezas",
         "Rompecabezas Poppies Panorama - 1000 piezas"]


ENTRIES = [
    E(1, "catan", [], "", "", ""),
    E(2, "info", ["Coffee Rush", "Coffee Rush Invierno"], "Coffee Rush vs Invierno: ¿en qué se diferencian?",
      "Mismo café a contrarreloj y los mismos clientes apurados, pero la versión de invierno cambia bastante. ☕❄️\n\n🔹 Tablero: en el original el armado es fijo; en Invierno es modular y lo armás al azar.\n🔹 Menú: Invierno suma bebidas de temporada.\n🔹 Ingredientes: aparecen las naranjas y los hielos con forma de muñeco de nieve.\n🔹 Mejoras: elegís 4 de 6 en cada partida.\n🔹 Puntaje: +2 por cada carta de 'me gusta', +5 por cada mejora activada y -1 por cada 'no me gusta'.\n\nDeslizá y mirá la comparación.", "¿CUÁL ELEGÍS?",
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
    E(3, "producto", ["Harmonies"], "Harmonies: armá tu propio paisaje",
      "Cada ficha que apilás puede ser un río, una montaña o un bosque... y un animal busca justo ese lugar. 🌿\n🔹 Tomás 3 fichas del tablero central y las ubicás en tu tablero.\n🔹 Armás paisajes que cumplan el patrón de tus cartas de animal.\n🔹 Cada animal que se muda a tu paisaje suma puntos.\nDe 1 a 4 jugadores, desde 10 años, unos 30 minutos. Fue nominado al Spiel des Jahres 2024.",
      "¿LO PROBARÍAS?", modes=["how", "score"], tags=["#harmonies", "#boardgames"]),
    E(4, "versus", ["H.D.P", "HDP Dibujame"],     "H.D.P: ¿cartas o dibujo?",
      "Dos juegos de humor negro, solo para adultos. 😈\n🔹 H.D.P: leés una frase incompleta y cada uno responde con una carta. Gana la más graciosa. De 4 a 12.\n🔹 H.D.P Dibujame: dibujás una consigna y otro la interpreta por escrito. Después se revela cómo cambió todo. De 4 a 8.", "¿CUÁL JUGARÍAS?",
      tags=["#hdp", "#partygames"]),
    E(5, "producto", ["Dixit"], "Dixit: una carta, una pista",
      "Una palabra, un sonido o una frase: con eso tienen que encontrar tu carta. 🎨\n🔹 El narrador elige una carta y da una pista.\n🔹 El resto pone la carta suya que mejor le calce y todos votan.\n🔹 Si la adivinan todos o nadie, el narrador no suma: la gracia está en el medio.\nSon 84 cartas ilustradas, sin texto. De 3 a 8 jugadores, desde 8 años. Ganó el Spiel des Jahres 2010.",
      "¿LO JUGASTE?", tags=["#dixit", "#boardgames"]),
    E(6, "versus", ["Skull King", "Sushi Go!"],     "¿Piratas o sushi?",
      "Dos juegos de cartas, dos estilos. 🏴‍☠️🍣\n🔹 Skull King: apostás cuántas bazas vas a ganar y ganás si acertás justo. Las cartas especiales cambian todo. De 2 a 8, 30-45 min.\n🔹 Sushi Go!: elegís una carta y pasás el resto. Armás tu menú en 3 rondas. De 2 a 5, 15 min.", "¿CUÁL ELEGÍS?",
      tags=["#skullking", "#sushigo"]),
    E(7, "lista", ["Flip 7", "Pistas Cruzadas", "Fantasma Blitz"],     "3 juegos rápidos para Navidad",
      "Para la sobremesa, cuando ya nadie quiere levantarse. 🎄\n🔹 Flip 7: das vuelta cartas y decidís cuándo plantarte. Si repetís número, perdés la ronda.\n🔹 Pistas Cruzadas: una palabra que conecte fila y columna, y el equipo adivina la casilla.\n🔹 Fantasma Blitz: agarrá primero el objeto correcto.", "¿CUÁL ARMAMOS?",
      tags=["#navidad", "#juegosenfamilia"]),
    E(8, "versus", ["Amigos de Mierda", "Amigos de Mierda 2"], "Amigos de Mierda: ¿el 1 o el 2?",
      "Se lee la pregunta, cuenta hasta tres... y todos señalan a la misma persona. 🔥\n🔹 Quien recibe más dedos se lleva la carta.\n🔹 Gana (o pierde, según se mire) el primero en juntar cinco.\n🔹 El 2 trae preguntas nuevas y se juega solo o mezclado con el primero.\nSolo para adultos y para grupos grandes.",
      "¿CUÁL ES TU FAVORITO?", tags=["#amigosdemierda", "#partygames"]),
    E(9, "producto", ["Coffee Rush Invierno"], "Coffee Rush Invierno: la cafetería navideña",
      "Llega la fila de clientes y todos quieren su bebida de temporada ya. ☕🎄\n🔹 Movés a tu barista por el tablero modular y juntás ingredientes.\n🔹 Aparecen las rodajas de naranja y los hielos con forma de muñeco de nieve.\n🔹 Cada carta de 'me gusta' suma 2 puntos; cada 'no me gusta' resta 1.\nDe 2 a 4 jugadores, unos 30 minutos.",
      "¿LO ARMAMOS?", tags=["#coffeerush", "#navidad"]),
    E(10, "lista", ["Hanabi", "Magic Maze", "The Mind"],     "Cooperativos: ganan todos o pierde la mesa",
          "Tres juegos para jugar en equipo. 🤝\n🔹 Hanabi: ves las cartas de los demás, pero no las tuyas. Ganó el Spiel des Jahres 2013.\n🔹 Magic Maze: cuatro héroes, un reloj y casi nada de hablar. De 1 a 8.\n🔹 The Mind: poner cartas del 1 al 100 en orden, sin decir una palabra.", "¿CUÁL JUGARÍAS?", tags=["#cooperativos"]),
    E(11, "producto", ["Oveja Oveja"], "Oveja Oveja: ¿pensás como el grupo?",
      "Acá no gana la respuesta más original: gana la que piensa todo el equipo. 🐑\n🔹 Se lee una frase incompleta y todos la completan a la vez.\n🔹 Si coinciden, suman; si alguien se sale del rebaño, arriesgan las cartas acumuladas.\n🔹 Son 240 cartas, de 3 a 9 jugadores, desde 12 años, en unos 20 minutos.\nCon mucha gente en la mesa es cuando más se disfruta.",
      "¿SOS OVEJA?", tags=["#ovejaoveja", "#partygames"]),
    E(12, "lista", ["Azul Duel", "Patchwork", "7 Wonders Duel"],     "Juegos para dos: ¿cuál es el tuyo?",
          "Tres duelos, tres estilos. ⚔️\n🔹 Azul Duel: elegís azulejos y lo que sobra le queda al rival.\n🔹 Patchwork: encajás parches en tu tablero de 9x9 y el tiempo marca el turno.\n🔹 7 Wonders Duel: armás tu civilización y ganás por puntos, ciencia o ejército.", "¿CON QUIÉN JUGÁS?",
      tags=["#juegosdedos"]),
    E(13, "versus", ["Wingspan", "Pradera"],     "Wingspan vs Pradera: ¿qué cambia?",
          "Dos juegos de naturaleza con ilustraciones hermosas. 🦅🌱\n🔹 Wingspan: sumás aves a tus hábitats y armás un motor de acciones. De 1 a 5, 40-70 min. Ganó el Kennerspiel des Jahres 2019.\n🔹 Pradera: reclutás cartas del mercado y encadenás símbolos y requisitos. De 1 a 4, 60-90 min.", "¿CUÁL ELEGÍS?", tags=["#wingspan"]),
    E(14, "producto", ["Sagrada"], "Sagrada: armá tu vitral con dados",
      "Cada dado es un pedacito de vidrio de color y tu vitral no perdona errores. 🪟\n🔹 En cada ronda se tiran dados y se eligen por turnos.\n🔹 Los ubicás respetando color y número de tu patrón.\n🔹 Sumás puntos por los objetivos de la partida.\nLo más llamativo: los dados son translúcidos y, con luz, tu vitral brilla de verdad.\nDe 1 a 4 jugadores, 30-45 minutos. Las reseñas destacan lo lindo que queda y lo fácil que se aprende.",
      "¿TE ANIMÁS?", tags=["#sagrada"]),
    E(15, "lista", ["Odin", "Dnup", "Magical Athlete"], "3 juegos rápidos con mucha sorpresa",
      "Partidas cortas donde todo puede dar vuelta en un turno. ⚡\n🔹 Odin: tenés que superar lo que hay en la mesa con cartas del mismo número o color, y vaciar tu mano primero.\n🔹 Dnup: no podés reordenar tus cartas y vuelven giradas... ¡con otro valor!\n🔹 Magical Athlete: carreras de dados donde cada corredor tiene un poder que rompe las reglas.",
      "¿CUÁL EMPEZAMOS?", tags=["#juegosrapidos"]),
    E(16, "producto", ["Ark Nova"], "Ark Nova: armá tu zoológico",
      "Recintos, animales y proyectos de conservación: el zoológico es tuyo. 🦒\n🔹 Tenés 5 cartas de acción y su posición define cuán fuertes son.\n🔹 Construís recintos y sumás animales de todo el mundo.\n🔹 Ganás puntos de atractivo y de conservación.\nLo más llamativo: cada carta es un animal real con su foto, y tus marcadores de atractivo y conservación corren uno hacia el otro hasta cruzarse.\nDe 1 a 4 jugadores, 90-150 minutos. Las reseñas elogian la variedad y avisan que lleva tiempo aprenderlo.",
      "¿SOS DE ESTRATEGIA?", tags=["#arknova", "#estrategia"]),
    E(17, "lista", ["Sushi GO Party", "Llamagedón", "Kittin"], "Navidad en familia, parte 2",
      "Tres juegos para chicos y grandes. 🎄\n🔹 Sushi Go Party!: elegís y pasás cartas para armar tu menú. De 2 a 8, 20 min.\n🔹 Llamagedón: construís y defendés tu refugio antes de que caiga el meteorito. Unos 15 min.\n🔹 Kittin: apilás gatitos de madera igual que la carta, más rápido que el resto. De 2 a 4 (hasta 8 en equipos).",
      "¿CUÁL ELEGÍS?", tags=["#navidad", "#juegosenfamilia"]),
    E(18, "versus", ["Código Secreto", "Jinxo"],     "Código Secreto vs Jinxo: ¿qué cambia?",
          "Dos juegos de palabras para el grupo. 🧠\n🔹 Código Secreto: un jefe da pistas de una palabra a su equipo para encontrar agentes. Spiel des Jahres 2016.\n🔹 Jinxo: todos escriben a la vez y suman si coinciden con una sola persona. Spiel des Jahres 2026.", "¿CUÁL JUGARÍAS?", tags=["#juegosdepalabras"]),
    E(19, "producto", ["Aventureros al Tren"], "Aventureros al Tren: conectá ciudades",
      "Te falta un solo tramo para unir tus ciudades... y alguien te lo acaba de ocupar. 🚂\n🔹 Juntás cartas de vagón del mismo color.\n🔹 Con ellas reclamás rutas en el mapa.\n🔹 Cumplís tus billetes de destino y armás la ruta más larga.\nGanó el Spiel des Jahres 2004. De 2 a 5 jugadores, desde 8 años, 30-60 min.",
      "¿YA LO JUGASTE?", tags=["#aventurerosaltren"]),
    E(20, "galeria", [P2000[0], P2000[1], P2000[2], P2000[3], *P1000],
      "Rompecabezas disponibles en La Guarida",
      "Mate, música tranquila y un montón de piezas por armar. 🧩 Estos son los rompecabezas que tenemos en el local:\n🔹 De 2000 piezas, para un desafío largo: La noche estrellada de Van Gogh, Tarde de domingo en la Grande Jatte, Bear Village y Disney.\n🔹 De 1000 piezas: Eibsee Lake, Tree of Life, Mosaic Tree of Life, Emerald Peacock, Color Cactus, Petals & Pages y Poppies Panorama.\nDeslizá y elegí el tuyo.",
      "¿CUÁL ARMARÍAS?", tags=["#rompecabezas", "#puzzles"],
      # Una lámina, una foto (máx. 10 láminas): portada con The Starry Night y 8 rompecabezas más; todos van en el caption.
      cover=[P2000[0]], singles=[P2000[1], P2000[2], P2000[3], P1000[0], P1000[1], P1000[3], P1000[4], P1000[6]]),
    E(21, "producto", ["King of Tokyo"], "King of Tokyo: ¿quién se queda con Tokio?",
      "Monstruos gigantes, dados y una sola ciudad para todos. 🦖\n🔹 Tirás los dados hasta 3 veces y elegís cuáles repetir.\n🔹 Atacás, te curás, juntás energía o sumás puntos.\n🔹 Quedarte en Tokio da puntos, pero recibís los golpes de todos.\nDe 2 a 6 jugadores, desde 8 años, 30 minutos.",
      "¿QUÉ MONSTRUO SOS?", tags=["#kingoftokyo"]),
    E(22, "lista", ["Evergreen", "Garden Nation", "El Jardin de Alicia"],     "Juegos tranquilos para después de cenar",
          "Tres juegos para jugar sin apuro. 🌳\n🔹 Evergreen: elegís biomas y plantás árboles evitando las sombras. De 1 a 4.\n🔹 Garden Nation: construís edificios y cumplís objetivos, eligiendo dónde y quién juega después. De 2 a 4.\n🔹 El Jardín de Alicia: armás tu jardín con losetas en unos 30 minutos. De 1 a 4.", "¿CUÁL ELEGÍS?",
      tags=["#juegostranquilos"]),
    # Guía de regalos por público (sin precios). Todos con stock en Tienda Nube al 22/12.
    E(23, "galeria", ["El Monstruo de Colores", "Polilla Tramposa", "Hive Pocket Ultimate", "The Gang",
                      "Akrópolis", "El Señor de los Anillos: El destino de la Comunidad", "Sunrise Sunset"],
      "¿Te falta un regalo y es mañana?",
      "Decinos para quién es y te decimos cuál llevar. 🎁 Todos están en el local:\n"
      "🔹 Para la familia con chicos: El Monstruo de Colores (cooperativo, desde 4 años) y Polilla Tramposa (acá hacer trampa está permitido).\n"
      "🔹 Para regalarle a tu pareja: Hive Pocket (2 jugadores, 20 minutos, entra en el bolsillo).\n"
      "🔹 Para el grupo de amigos: The Gang (cooperativo, se explica en un minuto).\n"
      "🔹 Para el que ya tiene Catan: Akrópolis (fácil de explicar, difícil de dominar).\n"
      "🔹 Para el fan de El Señor de los Anillos: El Destino de la Comunidad.\n"
      "🔹 Para alguien que nunca jugó: Sunrise Sunset (se aprende en una partida).\n"
      "¿No te decidís? Escribinos y te recomendamos uno en un minuto.",
      "¿PARA QUIÉN ES EL REGALO?", tags=["#regalos", "#navidad"],
      save="🔖 Etiquetá a quien todavía no compró el regalo.",
      cover=["El Monstruo de Colores", "Hive Pocket Ultimate", "Akrópolis"],
      subs={"El Monstruo de Colores": "Para la familia con chicos", "Polilla Tramposa": "Para la familia con chicos",
            "Hive Pocket Ultimate": "Para regalarle a tu pareja", "The Gang": "Para el grupo de amigos",
            "Akrópolis": "Para el que ya tiene Catan", "El Señor de los Anillos: El destino de la Comunidad": "Para el fan de LOTR",
            "Sunrise Sunset": "Para alguien que nunca jugó"},
      singles=["El Monstruo de Colores", "Polilla Tramposa", "Hive Pocket Ultimate", "The Gang",
               "Akrópolis", "El Señor de los Anillos: El destino de la Comunidad", "Sunrise Sunset"]),
    E(24, "cierre", ["Coffee Rush Invierno", "DIXIT Disney", "Fantasma Blitz"], "¡Feliz Nochebuena!",
      "Esta noche la mesa es para compartir. 🎄 Si después del brindis quedan ganas de jugar, estos andan bien con toda la familia:\n🔹 Coffee Rush Invierno: la cafetería navideña, contrarreloj.\n🔹 Dixit Disney: imaginación pura con los personajes de siempre, sin importar la edad.\n🔹 Fantasma Blitz: reflejos y risas en dos minutos.\n¡Felices fiestas de parte de La Guarida del Troll!",
      "¿QUÉ JUGÁS HOY?", tags=["#navidad", "#nochebuena"]),
    E(25, "versus", ["Catan", "Aventureros al Tren"], "Catan vs Aventureros al Tren",
      "Si hoy llegó un clásico de regalo, seguro es uno de estos dos. 🎁🎲\n🔹 Catan: los dados dan recursos y negociás para construir. Mucha charla en la mesa. De 3 a 4, 60-75 min.\n🔹 Aventureros al Tren: juntás cartas de vagón y reclamás rutas. Más fácil de explicar. De 2 a 5, 30-60 min.",
      "¿CUÁL ELEGÍS?", tags=["#catan"]),
    E(26, "lista", ["Say my name", "Cover Your Assets", "Hues and Cues"], "Para las juntadas de fin de año",
          "Tres juegos para mesas con mucha gente. 🎉\n🔹 Say My Name: equipos que adivinan títulos y personajes con pistas y mímica. De 4 a 12.\n🔹 Cover Your Assets: formás parejas de bienes y robás las del resto. De 2 a 6.\n🔹 Hues and Cues: describís un color con una o dos palabras para que lo ubiquen en el tablero. De 3 a 10.", "¿CUÁL JUGARÍAS?",
      tags=["#partygames"]),
    E(27, "lista", ["Salem", "One Night Ultimate Werewolf", "Experimento 626"], "¿Quién miente en tu mesa?",
          "Tres juegos de roles ocultos. 🕵️\n🔹 Salem 1692: acusás y descubrís a las brujas. De 2 a 12.\n🔹 One Night Ultimate Werewolf: cada uno actúa una sola noche, debaten y votan. 10 min.\n🔹 Experimento 626: deducción rápida con 22 cartas. De 2 a 5, 10 min.", "¿CUÁL ELEGÍS?",
      tags=["#deduccionsocial"]),
    E(28, "producto", ["Taco vs Burrito"], "Taco vs Burrito: armá tu comida",
      "Armás la comida más rica... y le arruinás la suya al de al lado. 🌮🌯\n🔹 Cada uno arma su taco o burrito sumando ingredientes.\n🔹 Con las cartas de acción robás, saboteás o cambiás platos.\n🔹 Gana quien termina con la comida más valiosa.\nLo más llamativo: hay cartas para arruinarle el plato al otro, como el dolor de panza o el inspector de sanidad. ¡Y lo inventó un chico de 7 años!\nDe 2 a 4 jugadores, entre 15 y 45 minutos.",
      "¿TACO O BURRITO?", tags=["#tacovsburrito"]),
    E(29, "producto", ["Unmatched: Robin Hood vs Bigfoot"], "Robin Hood contra Bigfoot",
      "Duelo para dos con héroes que no se parecen en nada. 🏹\n🔹 Robin Hood ataca a distancia y se mueve con su banda.\n🔹 Bigfoot pega fuerte y aguanta más de lo que parece.\n🔹 El combate se resuelve con cartas, sin dados.\nLo más llamativo: miniaturas muy detalladas, Robin con su banda y Bigfoot con el Jackalope. Partidas de unos 20 minutos. Las reseñas elogian el arte y la táctica.",
      "¿QUIÉN GANA?", tags=["#unmatched"]),
    E(30, "lista", ["Ark Nova", "Agricola", "La Guerra del Anillo"], "Para los que juegan en serio",
          "Tres juegos de estrategia para toda la tarde. 🎲\n🔹 Ark Nova: armás tu propio zoológico con animales reales y proyectos de conservación. De 1 a 4, 90-150 min.\n🔹 Agricola: desarrollás tu granja y alimentás a la familia. De 1 a 4, unos 90 min.\n🔹 La Guerra del Anillo: Pueblos Libres contra la Sombra. De 2 a 4, 150-240 min.", "¿CUÁL ELEGÍS?",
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
            e = {**e, "end": end, "theme": theme, "xmas": e["day"] in XMAS_DAYS}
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
    ap.add_argument("--since", type=int, help="regenera desde ese día y conserva los anteriores (ya publicados)")
    ap.add_argument("--captions-since", type=int,
                    help="solo reescribe los captions desde ese día (no toca láminas ni días publicados)")
    args = ap.parse_args()
    if args.captions_since:
        import json
        cal = content.ROOT / "data" / "calendar.json"
        days = json.loads(cal.read_text(encoding="utf-8"))
        by_day = {e["day"]: e for e in ENTRIES}
        for x in days:
            day = int(x["date"][-2:])
            e = by_day.get(day)
            if day < args.captions_since or not e or e["kind"] == "catan":
                continue
            x["caption"] = content.caption({**e, "end": x["end"], "theme": x["theme"]}, date(YEAR, 12, day))
        write_json_atomic(cal, days)
        print("Captions actualizados desde el", args.captions_since)
        return
    if args.since:
        import json
        cal = content.ROOT / "data" / "calendar.json"
        keep = [x for x in json.loads(cal.read_text(encoding="utf-8")) if int(x["date"][-2:]) < args.since]
        fresh = [x for d in range(args.since, 32) for x in build(d)]
        write_json_atomic(cal, keep + fresh)
        print("Calendario guardado:", len(keep + fresh), "días")
        return
    entries = build(args.day)
    if not args.day:
        write_json_atomic(content.ROOT / "data" / "calendar.json", entries)
        print("Calendario guardado:", len(entries), "días")


if __name__ == "__main__":
    main()

"""Reels (video de 15 s con fotos reales) e historias en secuencia, programados por fecha.

  python -m guarida.reels --build              # genera data/calendar/reels/*.mp4, historias y reels.json
  python -m guarida.reels --publish            # publica lo de hoy si falta (lo llama el scheduler)
  python -m guarida.reels --publish --date 2026-12-22

Reglas: solo fotos reales de la tienda, datos de la descripción de la tienda, nunca precios.
Los archivos se suben a catbox y se verifica que la copia esté completa antes de publicar.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from guarida.common import get_logger, load_env, session, write_json_atomic
from guarida.config import DATA, GRAPH_API as API, HTTP_TIMEOUT, ROOT

DIR = DATA / "calendar" / "reels"
INDEX = DATA / "calendar" / "reels.json"
W, H, FPS = 1080, 1920, 30
OLIVE, DARK, CREAM, CHAR = (83, 103, 44), (36, 26, 18), (245, 242, 232), (36, 26, 18)
ACCENT = (214, 196, 120)
IMPACT = r"C:\Windows\Fonts\impact.ttf"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
logger = get_logger("reels", DATA / "scheduler.log")

TAGS = "#juegosdemesa #guaridadeltroll #juegosdemesamendoza #mendoza #maipu #boardgames #juegosdemesaargentina"


def R(day, product, photos, scenes, hook, intro, question, tags=""):
    return {"date": day, "product": product, "photos": photos, "scenes": scenes, "hook": hook,
            "intro": intro, "question": question, "tags": tags}


# Escenas: (texto grande, índice de foto o None, texto chico). La última escena es siempre el cierre con la pregunta.
REELS = [
    R("2026-12-22", "El Monstruo de Colores", [1, 2],
      [("UN JUEGO\nDONDE TU HIJO\nJUEGA CON VOS,\nNO CONTRA VOS", None, "Desde 4 años"),
       ("EL MONSTRUO\nDE COLORES", 0, ""),
       ("COOPERATIVO:\nTODOS AYUDAN\nAL MONSTRUO", 1, ""),
       ("CADA FICHA SE GANA\nCONTANDO UNA\nHISTORIA DE UNA EMOCIÓN", 0, "")],
      "Un juego donde tu hijo juega con vos, no contra vos 🌈",
      "🔹 El Monstruo de Colores es cooperativo: todos ayudan al Monstruo a descubrir sus emociones.\n"
      "🔹 Para ganar cada ficha, contás una historia o algo que te pasó con esa emoción.\n"
      "🔹 Recomendado desde 4 años, para jugar en familia.",
      "¿LO JUGARÍAN EN TU CASA?", "#juegosenfamilia #sinpantallas"),
    R("2026-12-26", "The Gang", [1],
      [("PÓKER...\nPERO JUGANDO\nTODOS JUNTOS", None, "Y sin poder hablar"),
       ("THE GANG", 0, "De 3 a 6 · 20 minutos · desde 10 años"),
       ("SON UNA BANDA\nDE LADRONES\nPLANEANDO EL GOLPE", 0, ""),
       ("CADA UNO ADIVINA\nQUÉ TAN BUENA\nES SU MANO", 0, "Si todos aciertan, el robo sale bien")],
      "Póker... pero jugando todos juntos (y sin poder hablar) 🃏",
      "🔹 The Gang es cooperativo: el grupo es una banda de ladrones que planea el golpe perfecto.\n"
      "🔹 Cada uno toma una ficha según cree que está su mano comparada con la del resto. No se puede hablar.\n"
      "🔹 Si al final todos acertaron, el robo sale bien y la banda va por golpes más difíciles.\n"
      "Fue uno de los recomendados del Kennerspiel des Jahres 2025. De 3 a 6 jugadores, unos 20 minutos.",
      "¿CON QUIÉN ARMARÍAS LA BANDA?", "#thegang #partygames"),
    R("2026-12-28", "Hive Pocket Ultimate", [1],
      [("¿SIEMPRE\nTERMINAN\nVIENDO SERIES?", None, "Un plan para dos"),
       ("HIVE POCKET", 0, "2 jugadores · 20 minutos"),
       ("GANÁS SI RODEÁS\nA LA ABEJA REINA\nDEL OTRO", 0, "Sin tablero: se juega en cualquier mesa"),
       ("TRAE TODAS\nLAS EXPANSIONES", 0, "Mosquito, mariquita y cochinilla")],
      "¿Siempre terminan viendo series? Un plan para dos 🐝",
      "🔹 Hive Pocket es un duelo de estrategia sin tablero: ganás si rodeás a la abeja reina del otro.\n"
      "🔹 Es portátil: se juega en cualquier mesa.\n"
      "🔹 La versión Ultimate trae todas las expansiones: el Mosquito, la Mariquita y la Cochinilla.\n"
      "2 jugadores, 20 minutos, desde 9 años.",
      "¿QUIÉN GANA EN TU CASA?", "#hive #juegosparados"),
    R("2026-12-30", "Polilla Tramposa", [1, 2],
      [("EL ÚNICO JUEGO\nDONDE HACER\nTRAMPA ESTÁ\nPERMITIDO", None, ""),
       ("POLILLA\nTRAMPOSA", 0, ""),
       ("TIRÁS CARTAS\nAL PISO O LAS\nESCONDÉS EN\nLA MANGA", 1, "Para quedarte sin cartas antes que nadie"),
       ("PERO OJO:\nEL GUARDIA\nTE PUEDE\nATRAPAR", 0, "")],
      "El único juego donde hacer trampa está permitido 🦋",
      "🔹 En Polilla Tramposa tenés que quedarte sin cartas.\n"
      "🔹 Podés hacerlas desaparecer: tirarlas al piso, esconderlas en la manga...\n"
      "🔹 Pero el que hace de guardia puede acusarte. Si te atrapa, la pagás.",
      "¿QUIÉN ES EL MÁS TRAMPOSO DE TU FAMILIA?", "#polillatramposa #juegosenfamilia"),
    R("2027-01-02", "Sunrise Sunset", [1],
      [("HORUS\nCONTRA\nSETH", None, "Un duelo de cartas para 2"),
       ("SUNRISE\nSUNSET", 0, "15 a 25 minutos"),
       ("ANTICIPAR,\nENGAÑAR Y JUGAR\nEN EL MOMENTO\nJUSTO", 0, "Con información oculta")],
      "Horus contra Seth: un duelo de cartas para dos ☀️🌙",
      "🔹 Sunrise Sunset es un duelo de cartas con información oculta y mucha interacción.\n"
      "🔹 La clave: anticipar, engañar y jugar en el momento justo.\n"
      "🔹 Partidas de 15 a 25 minutos.",
      "¿HORUS O SETH?", "#sunrisesunset #juegosparados"),
]

# Historias en secuencia (tipo carrusel): se publican una detrás de otra el mismo día.
# Cada lámina: (texto grande, producto o None, texto chico).
STORIES = [
    {"date": "2026-12-23", "slides": [
        ("¿TE FALTA\nUN REGALO?", None, "Te decimos cuál llevar según para quién es"),
        ("PARA LA FAMILIA\nCON CHICOS", "El Monstruo de Colores", "El Monstruo de Colores · desde 4 años"),
        ("PARA LA FAMILIA\nCON CHICOS", "Polilla Tramposa", "Polilla Tramposa · hacer trampa está permitido"),
        ("PARA TU\nPAREJA", "Hive Pocket Ultimate", "Hive Pocket · 2 jugadores, 20 minutos"),
        ("PARA EL GRUPO\nDE AMIGOS", "The Gang", "The Gang · cooperativo"),
        ("PARA EL QUE\nYA TIENE CATAN", "Akrópolis", "Akrópolis"),
        ("PARA EL FAN\nDE LOTR", "El Señor de los Anillos: El destino de la Comunidad", "El Destino de la Comunidad"),
        ("PARA ALGUIEN\nQUE NUNCA JUGÓ", "Sunrise Sunset", "Sunrise Sunset · se aprende en una partida"),
        ("¿NO TE\nDECIDÍS?", None, "Escribinos por mensaje y te recomendamos uno"),
    ]},
]


# ---------- dibujo ----------

def _font(face, size):
    return ImageFont.truetype(face, size)


def _bg():
    mask = Image.linear_gradient("L").resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), DARK), Image.new("RGB", (W, H), OLIVE), mask)


def _wrap(d, s, f, maxw):
    out = []
    for para in s.split("\n"):
        line = ""
        for w in para.split():
            cand = f"{line} {w}".strip()
            if line and d.textlength(cand, font=f) > maxw:
                out.append(line)
                line = w
            else:
                line = cand
        out.append(line)
    return out


def _text(d, s, y, size, fill=CREAM, face=IMPACT, stroke=8, maxw=960):
    f = _font(face, size)
    lines = _wrap(d, s, f, maxw)
    while size > 30 and max(d.textlength(x, font=f) for x in lines) > maxw:  # una palabra sola muy larga
        size -= 4
        f = _font(face, size)
        lines = _wrap(d, s, f, maxw)
    for line in lines:
        tw = d.textlength(line, font=f)
        d.text(((W - tw) / 2, y), line, font=f, fill=fill, stroke_width=stroke, stroke_fill=CHAR)
        y += int(size * 1.15)
    return y


def _logo(img, y, w):
    lg = Image.open(ROOT / "assets/logo-troll.png").convert("RGBA")
    lg = lg.resize((w, int(lg.height * w / lg.width)))
    img.paste(lg, ((W - w) // 2, y), lg)


_CARDS: dict = {}


def _card(img, path, y, size, zoom=1.0):
    """Foto real en tarjeta (sin márgenes blancos), centrada, con un zoom suave."""
    from guarida.slides import _photo
    key = (path, size)
    if key not in _CARDS:
        _CARDS[key] = _photo(path, (size, size), grow=True)
    card = _CARDS[key]
    if zoom != 1.0:
        card = card.resize((round(card.width * zoom), round(card.height * zoom)), Image.BILINEAR)
    img.paste(card, ((W - card.width) // 2, y + (size - card.height) // 2), card)


def _photos(product: str, idx: list[int]) -> list[str]:
    from guarida import assets, content
    folder = assets.DEST / assets.slug(content.find(product)["url"])
    return [(folder / f"{i}.webp").relative_to(ROOT).as_posix() for i in idx]


def _scene(img, big, ph, small, t):
    d = ImageDraw.Draw(img)
    if ph is None:  # gancho: texto grande solo
        _logo(img, 120, 420)
        y = _text(d, big, 560 - int(30 * t), 150)
        if small:
            _text(d, small, y + 60, 70, CREAM, BOLD, 4)
        return
    _logo(img, 90, 300)
    y = _text(d, big, 300, 100 if big.count("\n") < 2 else 84)
    if small:
        y = _text(d, small, y + 10, 48, ACCENT, BOLD, 3)
    size = min(760, 1820 - y - 80)
    _card(img, ph, y + 60, size, 1 + 0.05 * t)


def _closing(img, question, t):
    d = ImageDraw.Draw(img)
    _logo(img, 300, 560)
    y = _text(d, question, 900, 104, maxw=900)
    _text(d, "Está en la Guarida\nLocal 12, Paseo Alta Italia, Maipú", y + 80, 56, CREAM, BOLD, 3)


def render_reel(reel: dict, out: Path) -> Path:
    import imageio_ffmpeg
    photos = _photos(reel["product"], reel["photos"])
    scenes = [(lambda img, t, s=s: _scene(img, s[0], None if s[1] is None else photos[s[1]], s[2], t))
              for s in reel["scenes"]]
    scenes.append(lambda img, t: _closing(img, reel["question"], t))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
                             "-c:a", "aac", "-movflags", "+faststart", str(out)],
                            stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = 3 * FPS  # 3 s por escena
    for draw in scenes:
        for i in range(n):
            img = _bg()
            draw(img, i / n)
            if i < 6:
                img = Image.blend(Image.new("RGB", (W, H), DARK), img, (i + 1) / 7)
            proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg falló con {reel['product']}")
    return out


def render_story(big, product, small) -> Image.Image:
    img = _bg()
    d = ImageDraw.Draw(img)
    if product is None:
        _logo(img, 260, 520)
        y = _text(d, big, 780, 150)
        _text(d, small, y + 60, 64, CREAM, BOLD, 4, maxw=900)
        return img
    from guarida import content
    _logo(img, 110, 340)
    y = _text(d, big, 400, 120)
    _card(img, content.cover_file(content.find(product)), y + 50, 800)
    _text(d, small, y + 50 + 800 + 90, 56, ACCENT, BOLD, 3, maxw=940)
    return img


def caption(reel: dict) -> str:
    from guarida import content
    p = content.find(reel["product"])
    return (f"{reel['hook']}\n\n{reel['intro']}\n\n{reel['question']} 👀\n"
            "🔖 Guardalo y etiquetá a con quién lo jugarías.\n\n"
            f"{content.product_line(p)}\n\n"
            "💸 10% OFF por transferencia o efectivo\n💳 3 cuotas sin interés con tarjeta de crédito\n"
            f"🚚 Envíos a todo el país\n{content.local_line(date.fromisoformat(reel['date']))}\n.\n.\n.\n"
            f"{TAGS} {reel['tags']}".strip())


def build() -> None:
    index = []
    for r in REELS:
        out = render_reel(r, DIR / f"{r['date']}.mp4")
        index.append({"date": r["date"], "kind": "reel", "file": out.relative_to(ROOT).as_posix(), "caption": caption(r)})
        print(r["date"], "reel", r["product"])
    for s in STORIES:
        files = []
        for i, sl in enumerate(s["slides"], 1):
            p = DIR / f"{s['date']}_historia_{i}.jpg"
            render_story(*sl).save(p, "JPEG", quality=92)
            files.append(p.relative_to(ROOT).as_posix())
        index.append({"date": s["date"], "kind": "historias", "files": files})
        print(s["date"], "historias", len(files))
    write_json_atomic(INDEX, index)


# ---------- publicación ----------

def upload_verified(path: Path) -> str:
    """Sube a catbox y verifica que la copia esté completa (catbox a veces guarda archivos cortados)."""
    data = path.read_bytes()
    mime = "video/mp4" if path.suffix == ".mp4" else "image/jpeg"
    for _ in range(3):
        r = session().post("https://catbox.moe/user/api.php", data={"reqtype": "fileupload"},
                           files={"fileToUpload": (path.name, data, mime)}, timeout=300)
        url = r.text.strip()
        if r.ok and url.startswith("https://"):
            got = session().get(url, timeout=300).content
            if got == data:
                return url
        time.sleep(5)
    raise RuntimeError(f"no pude subir completo {path.name}")


def _wait(container: str, token: str, tries: int = 60) -> None:
    for _ in range(tries):
        r = session().get(f"{API}/{container}", params={"fields": "status_code", "access_token": token},
                          timeout=HTTP_TIMEOUT).json()
        if r.get("status_code") == "FINISHED":
            return
        if r.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram no pudo procesar el video: {r}")
        time.sleep(5)
    raise RuntimeError("Timeout esperando a Instagram")


def _post(path: str, token: str, **data) -> dict:
    r = session().post(f"{API}/{path}", data={**data, "access_token": token}, timeout=HTTP_TIMEOUT)
    if not r.ok:
        raise RuntimeError(f"{r.status_code}: {r.text[:300]}")
    return r.json()


def publish_reel(entry: dict, env: dict) -> str:
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    url = upload_verified(ROOT / entry["file"])
    c = _post(f"{uid}/media", token, media_type="REELS", video_url=url, caption=entry["caption"],
              share_to_feed="true")["id"]
    _wait(c, token)
    return _post(f"{uid}/media_publish", token, creation_id=c)["id"]


def publish_stories(entry: dict, env: dict) -> list[str]:
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    ids = []
    for f in entry["files"]:
        c = _post(f"{uid}/media", token, media_type="STORIES", image_url=upload_verified(ROOT / f))["id"]
        _wait(c, token)
        ids.append(_post(f"{uid}/media_publish", token, creation_id=c)["id"])
    return ids


def _reel_posted(entry: dict, env: dict) -> bool:
    from guarida.scheduler import already_posted
    return already_posted(env, entry["caption"])


def publish_today(today: str, env: dict | None = None, state_file: Path = DATA / "reels_state.json") -> list[str]:
    """Publica el reel y las historias de hoy si faltan. Devuelve lo que publicó."""
    if not INDEX.exists():
        return []
    todo = [e for e in json.loads(INDEX.read_text(encoding="utf-8")) if e["date"] == today]
    if not todo:
        return []
    env = env or load_env()
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    done = []
    for e in todo:
        key = f"{today}:{e['kind']}"
        if state.get(key):
            continue
        if e["kind"] == "reel":
            if _reel_posted(e, env):
                state[key] = "ya existía"
                continue
            state[key] = publish_reel(e, env)
        else:
            if os.environ.get("GITHUB_ACTIONS"):
                continue  # sin estado persistente en Actions se repetirían: las historias salen solo desde la PC
            state[key] = publish_stories(e, env)
        done.append(key)
        logger.info(f"{key}: publicado {state[key]}")
        write_json_atomic(state_file, state)
    return done


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args(argv)
    if args.build:
        build()
    if args.publish:
        print(publish_today(args.date) or "Nada para publicar")
    return 0


if __name__ == "__main__":
    sys.exit(main())

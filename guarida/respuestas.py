"""Comentarios y mensajes directos nuevos de Instagram, con un borrador de respuesta para cada uno.

  python -m guarida.respuestas                 # busca lo nuevo, guarda borradores y avisa
  python -m guarida.respuestas --list          # muestra los pendientes con su borrador
  python -m guarida.respuestas --send ID       # envía el borrador de ese pendiente
  python -m guarida.respuestas --send ID --text "otra respuesta"
  python -m guarida.respuestas --skip ID       # lo descarta sin responder

Solo mira lo que llega después de la primera corrida: lo viejo no se responde.
Nada se envía solo: cada respuesta sale con --send. Las respuestas nunca dan precios (cambian):
mandan a la tienda, donde precio y stock están al día.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta, timezone

from guarida.common import get_logger, load_env, session, write_json_atomic
from guarida.config import DATA, GRAPH_API as API, HTTP_TIMEOUT, STORE

FILE = DATA / "respuestas.json"
MEDIA_LIMIT = 15  # posts recientes donde buscar comentarios
DM_WINDOW = timedelta(hours=24)  # Instagram solo deja responder un DM dentro de las 24 h
logger = get_logger("respuestas", DATA / "respuestas.log")


def local_line() -> str:
    from guarida.content import local_line as line
    return line(date.today())


# (patrón, borrador). El primero que coincide gana; el orden va de lo más específico a lo más general.
FAQ = [
    (r"precio|cu[aá]nto (sale|cuesta|est[aá])|valor|\$", lambda: (
        f"¡Hola! El precio y el stock al día están en {STORE.removeprefix('https://')} 🛒 "
        "Pagando por transferencia o efectivo tenés 10% off, y con tarjeta de crédito 3 cuotas sin interés. "
        "Si nos decís qué juego buscás, te pasamos el link directo.")),
    (r"env[ií]|mand[aá]n|llega|correo|retir", lambda: (
        f"¡Hola! Sí, enviamos a todo el país desde {STORE.removeprefix('https://')} 🚚 "
        "También podés retirarlo en el local.")),
    (r"cuota|transferencia|efectivo|tarjeta|pago|pagar", lambda: (
        "¡Hola! Tenés 10% off pagando por transferencia o en efectivo, y 3 cuotas sin interés con tarjeta de crédito 💳")),
    (r"horario|abren|abierto|cierran|qu[eé] hora|a qu[eé] hora", lambda: f"¡Hola! Te esperamos 🙌\n{local_line()}"),
    (r"d[oó]nde|direcci[oó]n|ubicaci[oó]n|c[oó]mo llego", lambda: f"¡Hola! Estamos acá:\n{local_line()}"),
    (r"tarde de juegos|jugar en el local|mesa abierta|ludoteca|evento|torneo|reserv", lambda: (
        "¡Hola! En el local hay tardes de juegos y juegos de la ludoteca para probar. "
        "Escribinos qué día querés venir y te pasamos los detalles 🎲")),
    (r"recomend|regal|para (mi|un|una)|qu[eé] juego|cu[aá]l (me|nos) conviene|principiante", lambda: (
        "¡Hola! Te ayudamos 🙌 Contanos para quién es, cuántos juegan y qué edades tienen, y te recomendamos uno.")),
    (r"stock|tienen|hay |queda|consigo|llegó|lleg[oó]|preventa", lambda: (
        f"¡Hola! El stock al día está en {STORE.removeprefix('https://')}. "
        "Si no lo encontrás, decinos qué juego buscás y te averiguamos.")),
]


def draft_for(text: str) -> tuple[str, bool]:
    """Borrador y si es automático (FAQ) o pide una respuesta personal."""
    low = (text or "").lower()
    for pattern, make in FAQ:
        if re.search(pattern, low):
            return make(), True
    return "¡Gracias por escribirnos! 🙌", False


def load() -> dict:
    import json
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    return {}


def _get(path: str, token: str, **params) -> dict:
    r = session().get(f"{API}/{path}", params={**params, "access_token": token}, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.json()


def _ts(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def fetch_new(env: dict, since: datetime) -> list[dict]:
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    me = _get(uid, token, fields="username").get("username", "")
    found = []
    media = _get(f"{uid}/media", token, fields="id,caption,comments_count", limit=MEDIA_LIMIT).get("data", [])
    for m in media:
        if not m.get("comments_count"):
            continue
        comments = _get(f"{m['id']}/comments", token, fields="id,text,timestamp,username,replies{username}").get("data", [])
        for c in comments:
            replied = any(r.get("username") == me for r in c.get("replies", {}).get("data", []))
            if c.get("username") == me or replied or _ts(c["timestamp"]) <= since:
                continue
            found.append({"id": c["id"], "kind": "comentario", "from": c.get("username", ""), "text": c.get("text", ""),
                          "time": c["timestamp"], "post": (m.get("caption") or "").split("\n", 1)[0][:60]})
    convs = _get(f"{uid}/conversations", token, platform="instagram", limit=25,
                 fields="participants,messages.limit(1){id,from,message,created_time}").get("data", [])
    for c in convs:
        msgs = c.get("messages", {}).get("data", [])
        if not msgs:
            continue
        m = msgs[0]
        sender = m.get("from", {})
        if sender.get("id") == uid or not m.get("message") or _ts(m["created_time"]) <= since:
            continue  # nuestro, solo adjunto/reacción, o viejo
        found.append({"id": m["id"], "kind": "mensaje", "from": sender.get("username", ""), "to": sender.get("id"),
                      "text": m["message"], "time": m["created_time"], "post": ""})
    return found


def check(env: dict | None = None, alert=None) -> int:
    """Suma los comentarios y mensajes nuevos con su borrador. Devuelve cuántos nuevos hubo."""
    data = load()
    now = datetime.now(timezone.utc)
    if "desde" not in data:
        data = {"desde": now.strftime("%Y-%m-%dT%H:%M:%S%z"), "pendientes": {}, "hechos": {}}
        write_json_atomic(FILE, data)
        logger.info("primera corrida: se responde lo que llegue desde ahora")
        return 0
    env = env or load_env()
    known = set(data["pendientes"]) | set(data["hechos"])
    new = [x for x in fetch_new(env, _ts(data["desde"])) if x["id"] not in known]
    for x in new:
        x["draft"], x["auto"] = draft_for(x["text"])
        data["pendientes"][x["id"]] = x
        logger.info(f"nuevo {x['kind']} de @{x['from']}: {x['text'][:80]}")
    if new:
        write_json_atomic(FILE, data)
        if alert:
            n_c = sum(x["kind"] == "comentario" for x in new)
            alert(f"{len(new)} nuevos en Instagram ({n_c} comentarios, {len(new) - n_c} mensajes). "
                  "Borradores: python -m guarida.respuestas --list")
    return len(new)


def send(item: dict, text: str, env: dict) -> str:
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    if item["kind"] == "comentario":
        r = session().post(f"{API}/{item['id']}/replies", data={"message": text, "access_token": token},
                           timeout=HTTP_TIMEOUT)
    else:
        if datetime.now(timezone.utc) - _ts(item["time"]) > DM_WINDOW:
            raise RuntimeError("pasaron más de 24 h desde el mensaje: Instagram no deja responderlo por acá, "
                               "contestalo desde la app")
        r = session().post(f"{API}/{uid}/messages", params={"access_token": token},
                           json={"recipient": {"id": item["to"]}, "message": {"text": text}}, timeout=HTTP_TIMEOUT)
    if not r.ok:
        raise RuntimeError(f"{r.status_code}: {r.text[:300]}")
    return r.json().get("id") or r.json().get("message_id", "")


def show(data: dict) -> None:
    pend = sorted(data.get("pendientes", {}).values(), key=lambda x: x["time"])
    if not pend:
        print("No hay comentarios ni mensajes pendientes.")
    for x in pend:
        where = f" en «{x['post']}»" if x["post"] else ""
        tag = "" if x["auto"] else "  [respuesta personal: revisá el borrador]"
        print(f"\n{x['id']}\n  {x['kind']} de @{x['from']}{where} ({x['time'][:16]}){tag}\n"
              f"  «{x['text']}»\n  Borrador: {x['draft']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--send")
    ap.add_argument("--text")
    ap.add_argument("--skip")
    args = ap.parse_args(argv)
    if args.list:
        show(load())
        return 0
    if args.send or args.skip:
        data = load()
        key = args.send or args.skip
        item = data.get("pendientes", {}).get(key)
        if not item:
            print("No existe ese pendiente:", key)
            return 1
        if args.send:
            reply_id = send(item, args.text or item["draft"], load_env())
            item["respuesta"] = args.text or item["draft"]
            print("Enviado", reply_id)
        data["hechos"][key] = {**data["pendientes"].pop(key), "estado": "enviado" if args.send else "descartado"}
        write_json_atomic(FILE, data)
        return 0
    n = check()
    print(f"{n} nuevos" if n else "Nada nuevo")
    show(load())
    return 0


if __name__ == "__main__":
    sys.exit(main())

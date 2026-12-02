"""Reescribe gancho, texto y pregunta de cada post con un modelo de IA (GitHub Models), con tono cercano y simple.

  python -m guarida.plan --ai            # usa la IA al generar el calendario
  python -m guarida.copywriter 5         # prueba el texto del día 5 sin guardar nada

Necesita un token de GitHub (variable GITHUB_TOKEN o `gh auth login`). Si la IA falla o devuelve algo que no pasa
las reglas, se queda con el texto de plantilla de plan.py. Las respuestas se guardan en data/copy_cache.json.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys

from guarida import content
from guarida.common import get_logger, session, write_json_atomic
from guarida.config import DATA

URL = "https://models.github.ai/inference/chat/completions"
MODEL = os.environ.get("COPY_MODEL", "openai/gpt-4.1-mini")
CACHE = DATA / "copy_cache.json"
logger = get_logger("copywriter", DATA / "copywriter.log")

SYSTEM = """Sos el community manager de "La Guarida del Troll", un local de juegos de mesa en Maipú, Mendoza.
Escribís el texto de un post de Instagram en español rioplatense (voseo suave: "elegí", "mirá", "armá").
Reglas:
- Tono cercano, claro y simple. Frases cortas. Sin repetir ideas ni palabras entre una frase y otra.
- Nada de jerga fuerte ni groserías. Nada de relleno ni frases de marketing vacías ("la mejor experiencia").
- Usá solo los datos que te doy; no inventes reglas, componentes ni números.
- No menciones precios, descuentos, cuotas, envíos, la dirección ni links: eso se agrega aparte.
- Máximo 2 emojis en todo el texto.
Respondé SOLO con JSON: {"hook": "...", "intro": "...", "question": "..."}.
- hook: título corto del post (hasta 60 caracteres).
- intro: 2 a 5 líneas cortas (hasta 450 caracteres). Si te piden comparar, usá viñetas con "🔹" y una idea por línea.
- question: pregunta final para que comenten, en MAYÚSCULAS, hasta 30 caracteres, termina en "?"."""

BANNED = re.compile(r"\$|\bprecio|\bcuotas?\b|\benv[ií]os?\b|https?://|www\.|(?i:quilombo|bardo|mierda|boludo|pelotud)")


def token() -> str:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


WEB_CACHE = DATA / "web_facts.json"


def web_fact(name: str) -> str:
    """Resumen de Wikipedia (es, luego en) del juego; vacío si no hay página clara. Se cachea."""
    cache = json.loads(WEB_CACHE.read_text(encoding="utf-8")) if WEB_CACHE.exists() else {}
    if name in cache:
        return cache[name]
    text = ""
    s = session()
    for lang, suffix in (("es", "juego de mesa"), ("en", "board game")):
        try:
            hits = s.get(f"https://{lang}.wikipedia.org/w/api.php", timeout=20, headers={"User-Agent": "GuaridaBot/1.0"},
                         params={"action": "query", "list": "search", "srsearch": f"{name} {suffix}", "srlimit": 1,
                                 "format": "json"}).json()["query"]["search"]
            if not hits or name.lower().split()[0] not in hits[0]["title"].lower():
                continue
            r = s.get(f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{hits[0]['title'].replace(' ', '_')}",
                      timeout=20, headers={"User-Agent": "GuaridaBot/1.0"}).json()
            if r.get("type") == "standard" and r.get("extract"):
                text = r["extract"][:500]
                break
        except Exception as e:
            logger.info(f"wikipedia {name}: {e}")
    cache[name] = text
    write_json_atomic(WEB_CACHE, cache)
    return text


def facts(entry: dict) -> str:
    lines = []
    for name in entry["products"]:
        p = content.find(name)
        specs = ", ".join(content.specs(p)) or "sin ficha"
        line = f"- {p['name']} ({specs}): {(p.get('description') or '')[:400]}"
        web = web_fact(name)
        if web:
            line += f"\n  Info de Wikipedia: {web}"
        lines.append(line)
    return "\n".join(lines)


def prompt(entry: dict) -> str:
    return (f"Tipo de post: {entry['kind']}\nJuegos:\n{facts(entry)}\n\n"
            f"Borrador de la plantilla (tiene los datos que sí podés usar, pero suena raro; reescribilo):\n"
            f"Título: {entry['hook']}\nTexto: {entry['intro']}\nPregunta: {entry['question']}")


def valid(out: dict) -> bool:
    try:
        hook, intro, q = out["hook"].strip(), out["intro"].strip(), out["question"].strip()
    except (KeyError, AttributeError):
        return False
    text = f"{hook}\n{intro}\n{q}"
    emojis = len(re.findall("[\U0001f300-\U0001faff\u2600-\u27bf]", text))
    return (0 < len(hook) <= 70 and 0 < len(intro) <= 600 and q.endswith("?") and len(q) <= 40
            and not BANNED.search(text) and emojis <= 6)


def ask(entry: dict) -> dict | None:
    tok = token()
    if not tok:
        logger.info("sin token de GitHub; uso la plantilla")
        return None
    r = session().post(URL, timeout=90, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
                       json={"model": MODEL, "temperature": 0.7, "response_format": {"type": "json_object"},
                             "messages": [{"role": "system", "content": SYSTEM},
                                          {"role": "user", "content": prompt(entry)}]})
    r.raise_for_status()
    return json.loads(r.json()["choices"][0]["message"]["content"])


def rewrite(entry: dict, use_cache: bool = True) -> dict:
    """Devuelve el entry con hook/intro/question nuevos, o el mismo si la IA no sirvió."""
    key = hashlib.sha1(prompt(entry).encode("utf-8")).hexdigest()
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    out = cache.get(key) if use_cache else None
    if out is None:
        try:
            out = ask(entry)
        except Exception as e:
            logger.info(f"día {entry.get('day')}: la IA falló ({e}); uso la plantilla")
            return entry
        if not (out and valid(out)):
            logger.info(f"día {entry.get('day')}: respuesta descartada: {out}")
            return entry
        cache[key] = out
        write_json_atomic(CACHE, cache)
    return {**entry, "hook": out["hook"].strip(), "intro": out["intro"].strip(), "question": out["question"].strip()}


if __name__ == "__main__":
    from guarida import plan
    day = int(sys.argv[1])
    e = next(x for x in plan.ENTRIES if x["day"] == day)
    new = rewrite(e, use_cache=False)
    print(new["hook"], "\n\n", new["intro"], "\n\n", new["question"], sep="")

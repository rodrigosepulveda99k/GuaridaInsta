"""Publica la entrada del calendario de hoy (data/calendar.json). Pensado para correr a diario.

  python -m guarida.scheduler                    # publica lo de hoy si falta
  python -m guarida.scheduler --dry-run          # solo muestra qué haría
  python -m guarida.scheduler --date 2026-12-05
  python -m guarida.scheduler --require-approval # solo publica si el día fue aprobado
  python -m guarida.scheduler --approve 2026-12-05
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime, timezone

from PIL import Image

from guarida import images, quality
from guarida.common import get_logger, load_env, session, write_json_atomic
from guarida.config import (DATA, GRAPH_API as API, HTTP_TIMEOUT, MAX_ATTEMPTS, ROOT, TOKEN_RENEW_DAYS,
                            TOKEN_WARN_DAYS)
from guarida.instagram import NEVER, publish_carousel, renew_token, token_expiry

CAL = DATA / "calendar.json"
STATE = DATA / "state.json"
APPROVALS = DATA / "approvals"

logger = get_logger("scheduler", DATA / "scheduler.log")


def log(msg: str) -> None:
    logger.info(msg)


def load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save_state(state: dict) -> None:
    write_json_atomic(STATE, state)


def retry(fn, tries: int = 3, base: float = 2.0):
    """Reintenta con backoff exponencial (2s, 4s, ...). Re-lanza el último error."""
    for i in range(tries):
        try:
            return fn()
        except Exception as e:
            if i == tries - 1 or is_auth_error(e):
                raise
            wait = base * 2 ** i
            log(f"reintento {i + 1}/{tries - 1} en {wait:.0f}s ({e})")
            time.sleep(wait)


def is_auth_error(e: Exception) -> bool:
    return bool(re.search(r'"code"\s*:\s*190\b|OAuthException', str(e)))


def already_posted(env: dict, caption: str) -> bool:
    """Revisa en Instagram si ya existe un post con el mismo caption (evita duplicados)."""
    r = session().get(f"{API}/{env['IG_USER_ID'].strip()}/media",
                      params={"fields": "id,caption", "limit": 30, "access_token": env["IG_ACCESS_TOKEN"].strip()},
                      timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    head = caption.split("\n", 1)[0][:80]  # el gancho; si cambia el cuerpo del caption no se republica
    return any((m.get("caption") or "").startswith(head) for m in r.json().get("data", []))


def notify_telegram(env: dict, text: str) -> None:
    token, chat = env.get("TELEGRAM_BOT_TOKEN"), env.get("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return
    try:
        session().post(f"https://api.telegram.org/bot{token}/sendMessage",
                       data={"chat_id": chat, "text": text[:4000]}, timeout=30)
    except Exception as e:
        log(f"no pude avisar por Telegram: {e}")


def alert(msg: str, env: dict | None = None) -> None:
    """Aviso visible: globo de Windows + data/ALERTA.txt (+ Telegram si está configurado)."""
    log("ALERTA: " + msg)
    with open(DATA / "ALERTA.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} {msg}\n")
    if env:
        notify_telegram(env, "La Guarida - " + msg)
    ps = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
          "$n=New-Object System.Windows.Forms.NotifyIcon;$n.Icon=[System.Drawing.SystemIcons]::Warning;$n.Visible=$true;"
          f"$n.ShowBalloonTip(15000,'La Guarida - Instagram','{msg.replace(chr(39), '')}','Warning');Start-Sleep 16;$n.Dispose()")
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])
    except Exception:
        pass


def token_days_left(env: dict) -> float:
    """Días hasta el vencimiento (inf si no vence). Usa debug_token si hay credenciales de app;
    si no se puede consultar, estima 60 días desde la fecha del .env."""
    try:
        exp = token_expiry(env)
        if exp is NEVER:
            return float("inf")
        if exp:
            return (exp - datetime.now(timezone.utc)).total_seconds() / 86400
    except Exception as e:
        log(f"no pude consultar el vencimiento del token: {e}")
    env_file = ROOT / ".env"
    if not env_file.exists():
        return float("inf")  # sin .env (CI) no hay fecha de emisión; solo sirve debug_token
    age = (time.time() - env_file.stat().st_mtime) / 86400
    return 60 - age


def check_token(env: dict, state: dict) -> dict:
    """Renueva el token si le quedan pocos días (si hay IG_APP_ID/SECRET); si no, avisa una vez por mes."""
    left = token_days_left(env)
    if left <= TOKEN_RENEW_DAYS and env.get("IG_APP_ID") and env.get("IG_APP_SECRET") and (ROOT / ".env").exists():
        try:
            renew_token(env)
            env = load_env()
            log(f"token renovado (le quedaban ~{int(left)} días)")
            return env
        except Exception as e:
            log(f"no pude renovar el token: {e}")
    if left <= 60 - TOKEN_WARN_DAYS:
        key = "token_warned_" + date.today().isoformat()[:7]
        if not state.get(key):
            state[key] = True
            save_state(state)
            alert(f"El token de Instagram vence en ~{max(int(left), 0)} días. Renovalo pronto.", env)
    return env


def approve(day: str) -> None:
    APPROVALS.mkdir(parents=True, exist_ok=True)
    (APPROVALS / f"{day}.ok").write_text(datetime.now().isoformat(), encoding="utf-8")
    log(f"{day}: aprobado")


def is_approved(day: str) -> bool:
    return (APPROVALS / f"{day}.ok").exists()


def slide_url(rel: str, today: str, n: int) -> str:
    """URL pública de una lámina. En GitHub Actions Instagram la lee directo del repo; en local se sube a catbox."""
    rel = rel.replace("\\", "/")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        return f"https://raw.githubusercontent.com/{repo}/{os.environ.get('GITHUB_SHA', 'main')}/{rel}"
    return retry(lambda: images.upload(Image.open(ROOT / rel).convert("RGB"), f"{today}_{n}.jpg"))


EXTRAS = DATA / "calendar_extras.json"


def find_entries(today: str) -> list[dict]:
    """Post del calendario + posts extra del día (calendar_extras.json, con "slot"), para publicar dos el mismo día."""
    out = [e for e in json.loads(CAL.read_text(encoding="utf-8")) if e["date"] == today][:1]
    if EXTRAS.exists():
        out += [e for e in json.loads(EXTRAS.read_text(encoding="utf-8")) if e["date"] == today]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-live", action="store_true", help="no comparar precio y stock con la tienda")
    ap.add_argument("--require-approval", action="store_true", help="no publica sin data/approvals/<fecha>.ok")
    ap.add_argument("--approve", metavar="FECHA", help="aprueba la publicación de esa fecha y sale")
    args = ap.parse_args(argv)
    if args.approve:
        approve(args.approve)
        return 0
    today = args.date or date.today().isoformat()

    entries = find_entries(today)
    if not entries:
        log(f"{today}: sin publicación programada")
        return 0
    return max(run_entry(e, f"{today}-{e['slot']}" if e.get("slot") else today, args) for e in entries)


def run_entry(entry: dict, today: str, args) -> int:
    """Publica una entrada; `today` es la clave (fecha, o fecha-slot para los extras)."""
    state = load_state()
    st = state.setdefault(today, {"attempts": 0})
    if st.get("done"):
        log(f"{today}: ya publicado ({st.get('id')})")
        return 0
    issues = quality.validate(entry, json.loads(CAL.read_text(encoding="utf-8")), live=not args.skip_live)
    for level, msg in issues:
        log(f"{today}: [{level}] {msg}")
    problems = [m for lv, m in issues if lv == "error"]
    if problems:
        if os.environ.get("GITHUB_ACTIONS"):
            for m in problems:
                print(f"::error title=Post {today} bloqueado::{m}")
        if not args.dry_run:
            alert(f"No publico {today}:\n" + "\n".join(f"• {m}" for m in problems), load_env())
        return 1
    if args.dry_run:
        log(f"{today}: publicaría {len(entry['slides'])} láminas\n{entry['caption'][:200]}")
        return 0

    env = load_env()
    if args.require_approval and not is_approved(today):
        if not st.get("approval_asked"):
            st["approval_asked"] = True
            save_state(state)
            notify_telegram(env, f"Pendiente de aprobación ({today}):\n\n{entry['caption'][:600]}\n\n"
                                 f"Aprobar: python -m guarida.scheduler --approve {today}")
        log(f"{today}: esperando aprobación (data/approvals/{today}.ok)")
        return 2
    env = check_token(env, state)

    try:
        if already_posted(env, entry["caption"]):
            st.update(done=True, id="ya existía en Instagram")
            save_state(state)
            log(f"{today}: ya estaba publicado en Instagram")
            return 0
    except Exception as e:
        log(f"{today}: no pude consultar Instagram ({e}); no publico para evitar duplicados")
        if is_auth_error(e):
            alert("El token de Instagram venció o es inválido. Hay que generar uno nuevo.", env)
        elif st["attempts"] >= MAX_ATTEMPTS - 1:
            alert(f"No se pudo verificar/publicar el post del {today}.", env)
        st["attempts"] += 1
        save_state(state)
        return 1

    if st["attempts"] >= MAX_ATTEMPTS:
        log(f"{today}: máximo de intentos alcanzado, revisar a mano")
        return 1
    st["attempts"] += 1
    save_state(state)
    try:
        urls = [slide_url(p, today, i) for i, p in enumerate(entry["slides"], 1)]
        post_id = publish_carousel(urls, entry["caption"], env)
    except Exception as e:
        log(f"{today}: ERROR intento {st['attempts']}: {e}")
        if is_auth_error(e):
            alert("El token de Instagram venció o es inválido. Hay que generar uno nuevo.", env)
        elif st["attempts"] >= MAX_ATTEMPTS:
            alert(f"No se pudo publicar el post del {today} tras {MAX_ATTEMPTS} intentos.", env)
        return 1
    st.update(done=True, id=post_id)
    save_state(state)
    log(f"{today}: Publicado {post_id}")
    return 0


def check_replies() -> None:
    """Comentarios y mensajes nuevos con borrador (solo en la PC: en Actions el estado no persiste)."""
    if os.environ.get("GITHUB_ACTIONS"):
        return
    from guarida import respuestas
    try:
        respuestas.check(load_env(), alert)
    except Exception as e:
        log(f"no pude revisar comentarios y mensajes: {e}")


def publish_extras() -> None:
    """Reels e historias programados para hoy (guarida.reels)."""
    from guarida import reels
    try:
        reels.publish_today(date.today().isoformat())
    except Exception as e:
        log(f"reels/historias: {e}")
        alert(f"No se pudo publicar el reel o las historias de hoy: {str(e)[:150]}", load_env())


if __name__ == "__main__":
    code = main()
    publish_extras()
    check_replies()
    sys.exit(code)

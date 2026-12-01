"""Publica la entrada del calendario de hoy (data/calendar.json). Pensado para correr a diario.

  python -m guarida.scheduler              # publica lo de hoy si falta
  python -m guarida.scheduler --dry-run    # solo muestra qué haría
  python -m guarida.scheduler --date 2026-12-05
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import date, datetime

import requests
from PIL import Image

from guarida import images
from guarida.instagram import API, ROOT, load_env, publish_carousel

CAL = ROOT / "data" / "calendar.json"
STATE = ROOT / "data" / "state.json"
LOG = ROOT / "data" / "scheduler.log"
MAX_ATTEMPTS = 3


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save_state(state):
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")


def already_posted(env, caption):
    """Revisa en Instagram si ya existe un post con el mismo caption (evita duplicados)."""
    r = requests.get(f"{API}/{env['IG_USER_ID'].strip()}/media",
                     params={"fields": "id,caption", "limit": 30, "access_token": env["IG_ACCESS_TOKEN"].strip()},
                     timeout=60)
    r.raise_for_status()
    head = caption[:80]
    return any((m.get("caption") or "").startswith(head) for m in r.json().get("data", []))


def alert(msg):
    """Aviso visible: globo de Windows + archivo data/ALERTA.txt."""
    log("ALERTA: " + msg)
    with open(ROOT / "data" / "ALERTA.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} {msg}\n")
    ps = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
          "$n=New-Object System.Windows.Forms.NotifyIcon;$n.Icon=[System.Drawing.SystemIcons]::Warning;$n.Visible=$true;"
          f"$n.ShowBalloonTip(15000,'La Guarida - Instagram','{msg.replace(chr(39), '')}','Warning');Start-Sleep 16;$n.Dispose()")
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])
    except Exception:
        pass


def token_age_days():
    """El token dura ~60 días; usamos la fecha de .env como fecha de emisión."""
    return (time.time() - (ROOT / ".env").stat().st_mtime) / 86400


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    today = args.date or date.today().isoformat()

    entry = next((e for e in json.loads(CAL.read_text(encoding="utf-8")) if e["date"] == today), None)
    if not entry:
        log(f"{today}: sin publicación programada")
        return 0
    state = load_state()
    st = state.setdefault(today, {"attempts": 0})
    if st.get("done"):
        log(f"{today}: ya publicado ({st.get('id')})")
        return 0
    if args.dry_run:
        log(f"{today}: publicaría {len(entry['slides'])} láminas\n{entry['caption'][:200]}")
        return 0

    env = load_env()
    try:
        if already_posted(env, entry["caption"]):
            st.update(done=True, id="ya existía en Instagram")
            save_state(state)
            log(f"{today}: ya estaba publicado en Instagram")
            return 0
    except Exception as e:
        log(f"{today}: no pude consultar Instagram ({e}); no publico para evitar duplicados")
        if "190" in str(e) or "OAuth" in str(e):
            alert("El token de Instagram venció o es inválido. Hay que generar uno nuevo.")
        elif st["attempts"] >= MAX_ATTEMPTS - 1:
            alert(f"No se pudo verificar/publicar el post del {today}.")
        st["attempts"] += 1
        save_state(state)
        return 1

    if st["attempts"] >= MAX_ATTEMPTS:
        log(f"{today}: máximo de intentos alcanzado, revisar a mano")
        return 1
    st["attempts"] += 1
    save_state(state)
    try:
        urls = [images.upload(Image.open(ROOT / p).convert("RGB"), f"{today}_{i}.jpg")
                for i, p in enumerate(entry["slides"], 1)]
        post_id = publish_carousel(urls, entry["caption"], env)
    except Exception as e:
        log(f"{today}: ERROR intento {st['attempts']}: {e}")
        if "190" in str(e) or "OAuth" in str(e):
            alert("El token de Instagram venció o es inválido. Hay que generar uno nuevo.")
        elif st["attempts"] >= MAX_ATTEMPTS:
            alert(f"No se pudo publicar el post del {today} tras {MAX_ATTEMPTS} intentos.")
        return 1
    st.update(done=True, id=post_id)
    save_state(state)
    log(f"{today}: Publicado {post_id}")
    if token_age_days() >= 45 and not state.get("token_warned_" + today[:7]):
        state["token_warned_" + today[:7]] = True
        save_state(state)
        alert(f"El token de Instagram tiene ~{int(token_age_days())} días y vence a los ~60. Renovalo pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

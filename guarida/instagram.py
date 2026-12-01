"""Publica posts de data/campaigns.json en Instagram.

Uso:
  python -m guarida.instagram            # dry-run del primer post
  python -m guarida.instagram --publish  # publica de verdad el primer post
  python -m guarida.instagram --publish --index 2
"""
import argparse
import json
import time
from datetime import datetime, timezone

from guarida.common import load_env, session, update_env
from guarida.config import GRAPH_API as API, HTTP_TIMEOUT, ROOT

__all__ = ["API", "ROOT", "load_env", "call", "publish", "publish_carousel", "publish_story",
           "token_expiry", "renew_token"]


def call(method, url, **kw):
    r = session().request(method, url, timeout=HTTP_TIMEOUT, **kw)
    if not r.ok:
        raise RuntimeError(f"{r.status_code}: {r.text}")
    return r.json()


NEVER = object()  # centinela: el token no vence


def token_expiry(env):
    """Vencimiento del token: datetime UTC, NEVER si no vence, None si no se puede saber.

    Requiere IG_APP_ID e IG_APP_SECRET en .env.
    """
    app_id, secret = env.get("IG_APP_ID"), env.get("IG_APP_SECRET")
    if not (app_id and secret):
        return None
    data = call("GET", f"{API}/debug_token", params={
        "input_token": env["IG_ACCESS_TOKEN"].strip(), "access_token": f"{app_id}|{secret}"})["data"]
    exp = data.get("expires_at", 0)
    return datetime.fromtimestamp(exp, timezone.utc) if exp else NEVER


def renew_token(env):
    """Canjea el token por uno nuevo de larga duración y lo guarda en .env. Devuelve el token."""
    app_id, secret = env.get("IG_APP_ID"), env.get("IG_APP_SECRET")
    if not (app_id and secret):
        raise RuntimeError("Faltan IG_APP_ID / IG_APP_SECRET en .env para renovar el token")
    new = call("GET", f"{API}/oauth/access_token", params={
        "grant_type": "fb_exchange_token", "client_id": app_id, "client_secret": secret,
        "fb_exchange_token": env["IG_ACCESS_TOKEN"].strip()})["access_token"]
    update_env("IG_ACCESS_TOKEN", new)
    return new


def wait_ready(container, token):
    for _ in range(30):
        status = call(
            "GET", f"{API}/{container}",
            params={"fields": "status_code", "access_token": token},
        )["status_code"]
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError("Instagram no pudo procesar el contenido")
        time.sleep(3)
    raise RuntimeError("Timeout esperando a Instagram")


def create_container(uid, token, **fields):
    return call("POST", f"{API}/{uid}/media", data={**fields, "access_token": token})["id"]


def publish_container(uid, token, container):
    wait_ready(container, token)
    return call(
        "POST", f"{API}/{uid}/media_publish",
        data={"creation_id": container, "access_token": token},
    )["id"]


def publish_carousel(image_urls, caption, env):
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    children = [
        create_container(uid, token, image_url=u, is_carousel_item="true") for u in image_urls
    ]
    for c in children:
        wait_ready(c, token)
    parent = create_container(
        uid, token, media_type="CAROUSEL", children=",".join(children), caption=caption
    )
    return publish_container(uid, token, parent)


def publish_story(image_url, env):
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    container = create_container(uid, token, image_url=image_url, media_type="STORIES")
    return publish_container(uid, token, container)


def publish(post, env):
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    image = post["image"].replace("-480-0", "-1024-1024")
    container = create_container(uid, token, image_url=image, caption=post["caption"])
    return publish_container(uid, token, container)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true", help="publicar de verdad")
    ap.add_argument("--index", type=int, default=0)
    args = ap.parse_args()

    posts = json.loads((ROOT / "data" / "campaigns.json").read_text(encoding="utf-8"))
    post = posts[args.index]
    print(f"[{post['kind']}] {post['product']}\n{post['image']}\n\n{post['caption']}\n")
    if not args.publish:
        print("DRY-RUN: no se publicó nada. Usá --publish para publicar.")
        return
    print("Publicado, id:", publish(post, load_env()))


if __name__ == "__main__":
    main()

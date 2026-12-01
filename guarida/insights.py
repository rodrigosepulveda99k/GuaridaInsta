"""Métricas de los posts publicados (alcance, likes, comentarios, guardados) -> data/metrics.json

  python -m guarida.insights            # últimos 25 posts + ranking por alcance
"""
from __future__ import annotations

import argparse

from guarida.common import get_logger, load_env, write_json_atomic
from guarida.config import DATA
from guarida.instagram import API, call

OUT = DATA / "metrics.json"
log = get_logger("insights", DATA / "insights.log").info


def fetch_metrics(env: dict, limit: int = 25) -> list[dict]:
    uid, token = env["IG_USER_ID"].strip(), env["IG_ACCESS_TOKEN"].strip()
    media = call("GET", f"{API}/{uid}/media", params={
        "fields": "id,caption,timestamp,media_type,permalink,like_count,comments_count",
        "limit": limit, "access_token": token}).get("data", [])
    for m in media:
        try:
            ins = call("GET", f"{API}/{m['id']}/insights", params={
                "metric": "reach,saved", "access_token": token}).get("data", [])
            m.update({i["name"]: i["values"][0]["value"] for i in ins})
        except RuntimeError as e:  # algunos tipos de media no soportan todas las métricas
            log(f"{m['id']}: sin insights ({e})")
    return media


def ranking(media: list[dict], key: str = "reach") -> list[dict]:
    return sorted(media, key=lambda m: m.get(key, 0), reverse=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=25)
    args = ap.parse_args()
    media = fetch_metrics(load_env(), args.limit)
    write_json_atomic(OUT, media)
    for m in ranking(media)[:5]:
        print(f"{m.get('reach', '-'):>6} alcance  {m.get('like_count', 0):>4} likes  "
              f"{(m.get('caption') or '')[:50]!r}")
    print(f"{len(media)} posts -> {OUT}")


if __name__ == "__main__":
    main()

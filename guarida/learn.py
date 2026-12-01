"""Aprendizaje a partir de las métricas: qué formatos, diseños y finales rinden mejor.

Cruza las métricas de Instagram con el calendario (tipo, tema de diseño, cierre, cantidad de productos) y
escribe learnings/APRENDIZAJES.md.

  python -m guarida.learn --fetch      # baja métricas de Instagram y genera el informe
  python -m guarida.learn              # solo regenera el informe con las métricas guardadas
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict

from guarida.common import load_env, write_json_atomic, write_text_atomic
from guarida.config import DATA, ROOT

DIR = ROOT / "learnings"
METRICS = DIR / "metrics.json"
REPORT = DIR / "APRENDIZAJES.md"
MIN_POSTS = 3  # con menos posts por grupo no se saca conclusión
DIMENSIONS = {"kind": "Tipo de post", "theme": "Tema de diseño", "end": "Cierre", "products": "Cantidad de productos"}


def key(caption: str) -> str:
    return (caption or "")[:80]


def join(media: list[dict], calendar: list[dict]) -> list[dict]:
    """Une cada post publicado con los datos de planificación del calendario."""
    by_caption = {key(e["caption"]): e for e in calendar}
    rows = []
    for m in media:
        e = by_caption.get(key(m.get("caption")))
        if not e:
            continue
        reach = m.get("reach") or 0
        inter = (m.get("like_count") or 0) + (m.get("comments_count") or 0) + (m.get("saved") or 0)
        rows.append({"date": e["date"], "kind": e.get("kind", "?"), "theme": e.get("theme", "clasico"),
                     "end": e.get("end", "?"), "products": e.get("products", 0), "reach": reach,
                     "saved": m.get("saved") or 0, "likes": m.get("like_count") or 0,
                     "comments": m.get("comments_count") or 0,
                     "engagement": inter / reach if reach else 0.0, "url": m.get("permalink", "")})
    return rows


def group(rows: list[dict], dim: str) -> list[dict]:
    buckets = defaultdict(list)
    for r in rows:
        buckets[r[dim]].append(r)
    out = []
    for name, rs in buckets.items():
        n = len(rs)
        out.append({"name": str(name), "n": n, "reach": sum(r["reach"] for r in rs) / n,
                    "saved": sum(r["saved"] for r in rs) / n,
                    "engagement": sum(r["engagement"] for r in rs) / n})
    return sorted(out, key=lambda g: g["reach"], reverse=True)


def render(rows: list[dict]) -> str:
    out = ["# Aprendizajes de Instagram", "", f"Posts analizados: **{len(rows)}** "
           f"(solo se sacan conclusiones con {MIN_POSTS}+ posts por grupo).", ""]
    if not rows:
        return "\n".join(out + ["Todavía no hay posts publicados con métricas."]) + "\n"
    best = sorted(rows, key=lambda r: r["reach"], reverse=True)[:5]
    out += ["## Top 5 por alcance", "", "| Fecha | Tipo | Tema | Alcance | Guardados | Engagement |", "|---|---|---|---:|---:|---:|"]
    out += [f"| {r['date']} | {r['kind']} | {r['theme']} | {r['reach']} | {r['saved']} | {r['engagement']:.1%} |"
            for r in best]
    for dim, title in DIMENSIONS.items():
        groups = group(rows, dim)
        out += ["", f"## {title}", "", "| Grupo | Posts | Alcance prom. | Guardados prom. | Engagement |",
                "|---|---:|---:|---:|---:|"]
        out += [f"| {g['name']} | {g['n']} | {g['reach']:.0f} | {g['saved']:.1f} | {g['engagement']:.1%} |"
                for g in groups]
        solid = [g for g in groups if g["n"] >= MIN_POSTS]
        if len(solid) >= 2:
            out += ["", f"**Conclusión:** «{solid[0]['name']}» rinde más que «{solid[-1]['name']}» "
                        f"({solid[0]['reach']:.0f} vs {solid[-1]['reach']:.0f} de alcance promedio)."]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="bajar métricas de Instagram antes")
    args = ap.parse_args(argv)
    if args.fetch:
        from guarida.insights import fetch_metrics
        write_json_atomic(METRICS, fetch_metrics(load_env(), 40))
    media = json.loads(METRICS.read_text(encoding="utf-8")) if METRICS.exists() else []
    calendar = json.loads((DATA / "calendar.json").read_text(encoding="utf-8"))
    rows = join(media, calendar)
    write_text_atomic(REPORT, render(rows))
    print(f"{len(rows)} posts analizados -> {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

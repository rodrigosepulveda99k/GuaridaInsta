import json

import pytest
from PIL import Image

from guarida import learn, quality
from guarida.images import THEMES
from guarida.plan import theme_for


def test_consecutive_days_never_share_theme():
    assert all(theme_for(d) != theme_for(d + 1) for d in range(1, 31))
    assert set(theme_for(d) for d in range(1, 5)) == set(THEMES)


@pytest.fixture
def entry(tmp_path, monkeypatch):
    monkeypatch.setattr(quality, "ROOT", tmp_path)
    for i in (1, 2):
        Image.new("RGB", quality.SIZE).save(tmp_path / f"s{i}.jpg")
    cap = ("Hook\n\nUn arquero legendario contra una criatura de leyenda. 🏹 Combate táctico sin dados para dos jugadores.\n\n"
           "🛒 Juego – $20.000: https://tienda/productos/juego/\n\n📍 Ya estamos en Paseo Alta Italia, local 12\n"
           "#juegosdemesa")
    return {"date": "2026-12-20", "caption": cap, "slides": ["s1.jpg", "s2.jpg"], "kind": "producto"}


def test_valid_entry_has_no_issues(entry):
    assert quality.check_static(entry) == []


def test_detects_blocking_problems(entry, tmp_path):
    Image.new("RGB", (500, 500)).save(tmp_path / "s2.jpg")
    entry["slides"].append("falta.jpg")
    entry["caption"] += " None"
    entry["date"] = "2026-12-15"
    entry["caption"] += "\n📍 Abrimos local el 12/12"
    msgs = " | ".join(m for lv, m in quality.check_static(entry) if lv == "error")
    assert "mide" in msgs and "falta la lámina" in msgs and "None" in msgs and "ya pasó" in msgs


def test_live_check_flags_price_and_stock(entry):
    fetch = lambda url: {"name": "Juego", "price": "25000", "in_stock": False}
    issues = quality.check_live(entry, fetch)
    msgs = [m for lv, m in issues if lv == "error"]
    assert any(lv == "aviso" and "«Juego» está sin stock" in m for lv, m in issues)  # sin stock se puede promocionar
    assert not any("sin stock" in m for m in msgs)
    assert any("«Juego» tiene el precio desactualizado: el post dice $20.000 y la tienda $25.000" in m for m in msgs)
    assert quality.check_live(entry, lambda u: {"name": "Juego", "price": "20000", "in_stock": True}) == []


def test_live_check_failure_is_only_a_warning(entry):
    def boom(url):
        raise OSError("sin red")
    assert [lv for lv, _ in quality.check_live(entry, boom)] == ["aviso"]


def test_off_palette_color_is_blocked(tmp_path):
    ok = Image.new("RGB", quality.SIZE, "#5d6e36")
    bad = ok.copy()
    bad.paste(Image.new("RGB", (400, 100), "#ffb98f"), (100, 100))
    assert quality.off_palette(ok) == []
    assert quality.off_palette(bad) == ["durazno/rosado #ffb98f"]


def test_copy_check_flags_short_and_generic_narration():
    short = "Hook\n\nUn juego.\n\n🛒 x"
    assert ("error",) == tuple({lv for lv, _ in quality.check_copy(short) if lv == "error"})
    generic = "Hook\n\n" + "Es una gran opción para la familia y los amigos de siempre. 🎲 " * 2 + "\n\n🛒 x"
    assert any("genérica" in m for _, m in quality.check_copy(generic))
    good = ("Hook\n\nUn arquero legendario contra una criatura de leyenda. 🏹 Combate táctico sin dados "
            "para dos jugadores.\n\n🛒 x")
    assert quality.check_copy(good) == []


def test_learn_joins_and_ranks_by_reach():
    cal = [{"date": f"2026-12-0{i}", "caption": f"post {i}", "kind": "lista" if i < 4 else "producto",
            "theme": "noche", "end": "cta", "products": 3} for i in range(1, 7)]
    media = [{"caption": f"post {i}", "reach": 100 * i, "saved": i, "like_count": 10, "comments_count": 0}
             for i in range(1, 7)] + [{"caption": "otro", "reach": 5}]
    rows = learn.join(media, cal)
    assert len(rows) == 6
    g = learn.group(rows, "kind")
    assert [x["name"] for x in g] == ["producto", "lista"] and g[0]["n"] == 3
    assert "«producto» rinde más que «lista»" in learn.render(rows)

import json

import pytest

from guarida import respuestas


@pytest.mark.parametrize("text,needle", [
    ("Hola! cuánto sale el Catan?", "precio y el stock"),
    ("hacen envíos a Córdoba?", "enviamos a todo el país"),
    ("a qué hora abren el sábado?", "Paseo Alta Italia"),
    ("me recomendás algo para regalar a mi sobrino?", "para quién es"),
])
def test_faq_drafts(text, needle):
    draft, auto = respuestas.draft_for(text)
    assert auto and needle in draft


def test_drafts_never_quote_prices():
    draft, _ = respuestas.draft_for("cuánto cuesta?")
    assert "$" not in draft


def test_unknown_text_asks_for_personal_reply():
    draft, auto = respuestas.draft_for("Fan eterno de Space Penguin 🐧🚀")
    assert not auto and draft


def test_first_run_only_sets_cutoff(tmp_path, monkeypatch):
    monkeypatch.setattr(respuestas, "FILE", tmp_path / "r.json")
    monkeypatch.setattr(respuestas, "fetch_new", lambda *a: pytest.fail("no debe buscar en la primera corrida"))
    assert respuestas.check({}) == 0
    assert "desde" in json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))


def test_new_items_get_draft_and_alert_once(tmp_path, monkeypatch):
    f = tmp_path / "r.json"
    f.write_text(json.dumps({"desde": "2026-12-22T00:00:00+0000", "pendientes": {}, "hechos": {}}), encoding="utf-8")
    monkeypatch.setattr(respuestas, "FILE", f)
    item = {"id": "c1", "kind": "comentario", "from": "ana", "text": "hacen envíos?", "time": "2026-12-22T10:00:00+0000",
            "post": "x"}
    monkeypatch.setattr(respuestas, "fetch_new", lambda *a: [dict(item)])
    alerts = []
    assert respuestas.check({"x": 1}, alerts.append) == 1
    assert respuestas.check({"x": 1}, alerts.append) == 0  # ya conocido: no se repite
    assert len(alerts) == 1
    assert json.loads(f.read_text(encoding="utf-8"))["pendientes"]["c1"]["auto"] is True

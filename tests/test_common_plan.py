import json

import pytest

from guarida import common, plan


def test_load_env_ignores_comments_and_quotes(tmp_path):
    f = tmp_path / ".env"
    f.write_text("# nota\n\nA=1\nB = 'dos'\nC=x=y\n", encoding="utf-8")
    assert common.load_env(f) == {"A": "1", "B": "dos", "C": "x=y"}


def test_load_env_falls_back_to_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("IG_USER_ID", " 123 ")
    monkeypatch.setenv("IG_ACCESS_TOKEN", "from-env")
    f = tmp_path / ".env"
    f.write_text("IG_ACCESS_TOKEN=from-file\n", encoding="utf-8")
    assert common.load_env(f) == {"IG_ACCESS_TOKEN": "from-file", "IG_USER_ID": "123"}
    assert common.load_env(tmp_path / "missing.env")["IG_ACCESS_TOKEN"] == "from-env"


def test_update_env_replaces_and_appends(tmp_path):
    f = tmp_path / ".env"
    f.write_text("A=1\nB=2\n", encoding="utf-8")
    common.update_env("B", "9", f)
    common.update_env("C", "3", f)
    assert common.load_env(f) == {"A": "1", "B": "9", "C": "3"}


def test_write_json_atomic_leaves_no_temp_files(tmp_path):
    f = tmp_path / "s.json"
    common.write_json_atomic(f, {"ñ": 1})
    assert json.loads(f.read_text(encoding="utf-8")) == {"ñ": 1}
    assert [p.name for p in tmp_path.iterdir()] == ["s.json"]


def test_calendar_covers_every_day_of_december_once():
    days = [e["day"] for e in plan.ENTRIES]
    assert days == list(range(1, 32))


def test_calendar_entries_have_required_fields():
    for e in plan.ENTRIES:
        assert e["kind"] in {"catan", "info", "versus", "producto", "lista", "cierre", "galeria"}
        if e["kind"] != "catan":
            assert e["hook"] and e["intro"] and e["products"], e["day"]


@pytest.mark.parametrize("day", sorted(plan.FLYER_DAYS))
def test_flyer_days_are_valid(day):
    assert 1 <= day <= 31

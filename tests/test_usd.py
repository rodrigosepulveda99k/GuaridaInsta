import pytest

from guarida import usd

HTML = ('<div class="tile is-child title">Dólar Oficial</div></div><div class="tile is-parent is-8">'
        '<div class="tile is-child"><div class="topic">Compra</div><div class="value">$1.645,00</div></div>'
        '<div class="tile is-child"><div class="topic">Venta</div><div class="value">$1.665,00</div></div>')


def test_parse_ars_argentine_format():
    assert usd.parse_ars("$1.645,00") == 1645.0
    assert usd.parse_ars("1.234.567,5") == 1234567.5


def test_parse_blue_reads_compra_and_venta():
    assert usd.parse_blue(HTML) == {"compra": 1645.0, "venta": 1665.0}


def test_parse_blue_fails_loudly_when_page_changes():
    with pytest.raises(RuntimeError):
        usd.parse_blue("<html></html>")


def product(price, name="Juego", url="https://x/j/"):
    return {"name": name, "url": url, "price": str(price), "in_stock": True}


def test_snapshot_converts_to_usd_and_skips_unpriced():
    snap = usd.snapshot([product(20000), {"name": "Sin precio", "url": "u", "price": None}], 1000)
    assert snap == {"https://x/j/": {"name": "Juego", "ars": 20000.0, "usd": 20.0, "in_stock": True}}


def test_alert_when_dollar_rises_enough_without_price_update():
    base = usd.snapshot([product(20000)], 1000)
    # el blue sube 60% y el precio en pesos no se toca: en USD pierde 37.5%
    rows = usd.compare(base, usd.snapshot([product(20000)], 1600))
    assert rows[0]["alert"] and rows[0]["change"] == pytest.approx(-0.375)


def test_no_alert_just_under_threshold_or_when_prices_follow_dollar():
    base = usd.snapshot([product(20000)], 1000)
    assert not usd.compare(base, usd.snapshot([product(20000)], 1500))[0]["alert"]  # -33.3%
    assert not usd.compare(base, usd.snapshot([product(32000)], 1600))[0]["alert"]  # precio ajustado
    assert usd.compare(base, usd.snapshot([product(20000)], 1000 / 0.65))[0]["alert"]  # -35% exacto


def test_report_lists_alerts():
    base = {"date": "2026-12-01", "rate": 1000.0, "products": usd.snapshot([product(20000)], 1000)}
    rows = usd.compare(base["products"], usd.snapshot([product(20000)], 2000))
    md = usd.render_md({"compra": 2000.0, "venta": 2020.0}, base, rows, 0, 0)
    assert "ALERTA" in md and "Productos en alerta: 1" in md

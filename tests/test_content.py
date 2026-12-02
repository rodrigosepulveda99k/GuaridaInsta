from guarida import content


def test_money_uses_argentine_format():
    assert content.money("20000") == "$20.000"
    assert content.money(1234567.0) == "$1.234.567"


def test_price_chip_applies_transfer_discount():
    assert content.price_chip({"price": "20000"}) == "$20.000 · $18.000 transf."
    assert content.price_chip({"price": None}) == ""


def test_product_line_has_specs_and_link_without_price():
    p = {"name": "Dixit", "url": "https://x/dixit", "price": "30000",
         "description": "De 3 a 6 jugadores, desde 8 años, 30 min"}
    line = content.product_line(p)
    assert line.startswith("🛒 Dixit: https://x/dixit") and "$" not in line
    assert "3-6 jugadores" in line and "+8 años" in line and "30 min" in line

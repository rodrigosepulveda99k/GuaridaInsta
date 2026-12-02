from datetime import date

from guarida import suppliers


def inv_row(name, flag="", cat="Party", pvp=100000.0, cost=50000.0):
    return ("ED", cat, "SKU", name, pvp, cost, cost, None, 0, None, flag)


def test_parse_invictvs_skips_headers_and_notes():
    rows = [("Editorial", "Categoria", "SKU", "Nombre", "PVP", "Precio"), ("ASMODEE", "promo color..."),
            inv_row("Bloops", "NOVEDAD!")]
    out = suppliers.parse_invictvs(rows)
    assert [p["name"] for p in out] == ["Bloops"] and out[0]["flag"] == "NOVEDAD!"


def test_parse_maldon_reads_price_pvp_category_and_stock():
    row = ["El Erudito", 38445, 0.05, 36522.75, 69900, 5, "SIN STOCK", None, 0, 1, 1101, "Maldón", 0.55, "Cultura General"]
    p = suppliers.parse_maldon([row, ["*Los precios no incluyen IVA."]])[0]
    assert (p["cost"], p["pvp"], p["category"], p["flag"]) == (36522.75, 69900, "Cultura General", "SIN STOCK")


def test_margin_includes_iva():
    assert round(suppliers.margin({"cost": 50000, "pvp": 100000}), 3) == 0.395


def test_store_match_is_strict_for_variants():
    store = ["Dixit", "Coffee Rush"]
    assert suppliers.in_store("Coffee  Rush", store) == "Coffee Rush"
    assert suppliers.in_store("Expansión Dixit Quest", store) is None


def test_new_products_are_detected_across_versions(tmp_path):
    from guarida import suppliers as s
    import os

    def make(name, products, mtime):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "POR MARCA"
        for p in products:
            ws.append(list(inv_row(p)))
        path = tmp_path / name
        wb.save(path)
        os.utime(path, (mtime, mtime))

    make("Lista Invictvs 1.xlsx", ["Viejo"], 1_700_000_000)
    make("Lista Invictvs 2.xlsx", ["Viejo", "Nuevo"], 1_700_000_000 + 86400 * 10)
    state = {}
    sup = s.update(state, "Invictvs", s.SUPPLIERS["Invictvs"], tmp_path)
    assert sup["products"]["viejo"]["first_seen"] is None
    assert sup["products"]["nuevo"]["first_seen"] is not None
    rows = s.collect_new(state, [], 100000, date(2100, 1, 1))
    assert [r["name"] for r in rows] == ["Nuevo"]


def web_product(name, price=None):
    return {"name": name, "url": f"https://x/{name}", "publisher": "", "category": "", "sku": None, "pvp": price,
            "cost": None, "flag": "", "currency": "CLP"}


def test_web_supplier_baseline_then_new_without_cost():
    s = suppliers
    state = {}
    s.update_web(state, "Web", [web_product("Viejo")], date(2026, 12, 1))
    s.update_web(state, "Web", [web_product("Viejo"), web_product("Nuevo", 12990)], date(2026, 12, 2))
    rows = s.collect_new(state, [], 45, date(2026, 12, 3))
    assert [r["name"] for r in rows] == ["Nuevo"]
    assert s.costs(rows[0]) == ("-", "CLP $12.990", "-")
    assert "[Nuevo](https://x/Nuevo)" in s.render(rows, state, 45, date(2026, 12, 3))


def test_web_refresh_keeps_enriched_name_and_price():
    s = suppliers
    state = {}
    s.update_web(state, "Web", [web_product("A")], date(2026, 12, 1))
    s.update_web(state, "Web", [web_product("A"), web_product("Nuevo")], date(2026, 12, 2))
    p = state["Web"]["products"]["nuevo"]
    p.update({"name": "Nuevo Real", "pvp": 5000.0, "enriched": True})
    s.update_web(state, "Web", [web_product("A"), web_product("Nuevo")], date(2026, 12, 3))
    p = state["Web"]["products"]["nuevo"]
    assert (p["name"], p["pvp"]) == ("Nuevo Real", 5000.0)


import random

from guarida import captions


def product(**kw):
    return {"name": "Catan", "url": "https://x/catan", "image": "https://x/i.jpg", **kw}


def test_every_template_formats_with_url():
    for templates in captions.TEMPLATES.values():
        for t in templates:
            assert "https://x/catan" in t.format(name="Catan", url="https://x/catan")


def test_build_appends_tags_and_keeps_product_data():
    post = captions.build(product(), "finde", random.Random(1))
    assert post["product"] == "Catan"
    assert post["caption"].endswith(captions.TAGS)
    assert "https://x/catan" in post["caption"]

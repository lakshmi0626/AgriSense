from app.knowledge import SUPPORTED_CROPS


def test_supported_crop_catalog_contains_eight_product_crops():
    assert SUPPORTED_CROPS == [
        "Rice", "Tomato", "Cotton", "Chilli",
        "Maize", "Groundnut", "Mango", "Banana",
    ]

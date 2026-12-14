import pytest

from app.disease_detector import preprocess_leaf_image


def test_preprocess_rejects_bytes_that_are_not_an_image():
    with pytest.raises(ValueError, match="could not be decoded"):
        preprocess_leaf_image(b"not-an-image")

from io import BytesIO

import pytest
from PIL import Image

from app.disease_detector import preprocess_leaf_image


def test_preprocess_rejects_images_smaller_than_minimum_dimensions():
    image = BytesIO()
    Image.new("RGB", (32, 48), color="green").save(image, format="PNG")

    with pytest.raises(ValueError, match="minimum 64x64"):
        preprocess_leaf_image(image.getvalue())

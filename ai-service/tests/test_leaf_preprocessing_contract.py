import cv2
import numpy as np
from app.disease_detector import preprocess_leaf_image


def test_preprocessing_returns_square_rgb_image_and_source_dimensions():
    image = np.zeros((160, 240, 3), dtype=np.uint8)
    image[:, :] = (40, 140, 45)
    cv2.line(image, (120, 5), (120, 155), (90, 210, 90), 4)
    ok, buffer = cv2.imencode(".png", image)
    assert ok
    processed, quality = preprocess_leaf_image(buffer.tobytes())
    assert processed.size == (224, 224)
    assert processed.mode == "RGB"
    assert (quality.width, quality.height) == (240, 160)
    assert 0 <= quality.leaf_color_ratio <= 1

import pytest
from pydantic import ValidationError

from app.models import ImageQualityMetrics


def valid_metrics(**overrides):
    values = {
        "width": 640,
        "height": 480,
        "blur_score": 12.5,
        "is_blurry": False,
        "leaf_color_ratio": 0.42,
    }
    values.update(overrides)
    return values


@pytest.mark.parametrize("field,value", [
    ("width", 1), ("height", 1), ("blur_score", 0),
    ("leaf_color_ratio", 0), ("leaf_color_ratio", 1),
])
def test_quality_metrics_accept_valid_boundaries(field, value):
    assert getattr(ImageQualityMetrics(**valid_metrics(**{field: value})), field) == value


@pytest.mark.parametrize("field,value", [
    ("width", 0), ("width", -1), ("height", 0), ("height", -10),
    ("blur_score", -0.01), ("leaf_color_ratio", -0.01),
    ("leaf_color_ratio", 1.01),
])
def test_quality_metrics_reject_invalid_boundaries(field, value):
    with pytest.raises(ValidationError):
        ImageQualityMetrics(**valid_metrics(**{field: value}))

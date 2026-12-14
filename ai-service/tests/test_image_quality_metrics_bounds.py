from pydantic import ValidationError
import pytest
from app.models import ImageQualityMetrics

def test_quality_metrics_accepts_measured_image_values():
    metrics = ImageQualityMetrics(width=640, height=480, blur_score=31.2, is_blurry=False, leaf_color_ratio=0.42)
    assert metrics.width == 640
    assert metrics.leaf_color_ratio == 0.42

@pytest.mark.parametrize('ratio', [-0.1, 1.1])
def test_leaf_color_ratio_rejects_values_outside_fraction_range(ratio):
    with pytest.raises(ValidationError):
        ImageQualityMetrics(width=640, height=480, blur_score=12.0, is_blurry=True, leaf_color_ratio=ratio)

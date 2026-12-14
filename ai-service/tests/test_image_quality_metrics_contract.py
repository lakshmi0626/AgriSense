from app.models import ImageQualityMetrics


def test_image_quality_metrics_preserve_dimensions_and_measurements():
    metrics = ImageQualityMetrics(
        width=1280,
        height=720,
        blur_score=42.5,
        is_blurry=False,
        leaf_color_ratio=0.37,
    )
    payload = metrics.model_dump()
    assert payload["width"] == 1280
    assert payload["height"] == 720
    assert payload["is_blurry"] is False
    assert payload["leaf_color_ratio"] == 0.37

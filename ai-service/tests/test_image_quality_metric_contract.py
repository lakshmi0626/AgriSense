from app.models import ImageQualityMetrics

def test_quality_metrics_serialize_all_response_fields():
    metrics=ImageQualityMetrics(width=640,height=480,blur_score=31.25,is_blurry=False,leaf_color_ratio=0.42)
    assert metrics.model_dump()=={"width":640,"height":480,"blur_score":31.25,"is_blurry":False,"leaf_color_ratio":0.42}

def test_blurry_photo_metrics_are_preserved_for_warning_ui():
    metrics=ImageQualityMetrics(width=224,height=224,blur_score=2.0,is_blurry=True,leaf_color_ratio=0.03)
    assert metrics.is_blurry is True and metrics.leaf_color_ratio < 0.08

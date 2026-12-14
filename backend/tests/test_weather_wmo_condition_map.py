import pytest
from app.routers.weather import WMO_CONDITIONS


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (0, "Clear sky"),
        (3, "Overcast"),
        (61, "Slight rain"),
        (65, "Heavy rain"),
        (95, "Thunderstorm"),
    ],
)
def test_known_weather_codes_have_farmer_readable_labels(code, expected):
    assert WMO_CONDITIONS[code] == expected


def test_unknown_weather_code_uses_safe_fallback_label():
    assert WMO_CONDITIONS.get(999, "Variable conditions") == "Variable conditions"

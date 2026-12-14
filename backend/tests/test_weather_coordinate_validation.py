def _register(client):
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Weather Farmer", "email": "weather-coordinates@example.com",
        "password": "Password1234", "role": "farmer"
    })
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_weather_rejects_latitude_outside_valid_range(client):
    response = client.get("/api/v1/weather?lat=90.1&lon=80", headers=_register(client))
    assert response.status_code == 422


def test_weather_rejects_longitude_outside_valid_range(client):
    response = client.get("/api/v1/weather?lat=16&lon=180.1", headers=_register(client))
    assert response.status_code == 422

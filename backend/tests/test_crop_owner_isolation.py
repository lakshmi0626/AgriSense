def _register(client, email):
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Farmer User", "email": email, "password": "Password1234", "role": "farmer"
    })
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_farmer_cannot_read_update_or_delete_another_farmers_crop(client):
    owner_headers = _register(client, "crop-owner@example.com")
    other_headers = _register(client, "crop-other@example.com")
    created = client.post("/api/v1/crops", headers=owner_headers,
        json={"crop_name": "Rice", "land_area_acres": 2})
    assert created.status_code == 201
    crop_id = created.json()["id"]

    assert client.get(f"/api/v1/crops/{crop_id}", headers=other_headers).status_code == 404
    assert client.put(f"/api/v1/crops/{crop_id}", headers=other_headers,
        json={"land_area_acres": 3}).status_code == 404
    assert client.delete(f"/api/v1/crops/{crop_id}", headers=other_headers).status_code == 404

    owner_list = client.get("/api/v1/crops", headers=owner_headers)
    assert [crop["id"] for crop in owner_list.json()] == [crop_id]

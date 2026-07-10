import pytest


@pytest.mark.anyio
async def test_register_login_and_me(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient@example.com",
            "password": "supersecurepassword",
            "role": "patient",
            "first_name": "Pat",
            "last_name": "Ient",
        },
    )
    assert response.status_code == 201

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "patient@example.com", "password": "supersecurepassword"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "patient@example.com"

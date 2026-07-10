from datetime import UTC, datetime, timedelta

import pytest


async def register_and_login(client, email: str, role: str):
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "supersecurepassword", "role": role},
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "supersecurepassword"},
    )
    return login.json()["access_token"]


@pytest.mark.anyio
async def test_booking_idempotency_and_overlap(client):
    admin_token = await register_and_login(client, "admin@example.com", "admin")
    doctor_token = await register_and_login(client, "doctor@example.com", "doctor")
    patient_token = await register_and_login(client, "patient@example.com", "patient")

    doctor_user = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {doctor_token}"}
    )
    doctor_user_id = doctor_user.json()["id"]

    doctor_profile = await client.post(
        "/api/v1/doctors",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "user_id": doctor_user_id,
            "specialty": "Internal Medicine",
            "license_number": "LIC-12345",
            "biography": "Experienced clinician",
            "city": "Bengaluru",
            "languages": "English,Hindi",
            "consultation_fee": 500,
        },
    )
    assert doctor_profile.status_code == 201
    doctor_id = doctor_profile.json()["id"]

    start_time = datetime.now(UTC) + timedelta(days=1)
    end_time = start_time + timedelta(minutes=30)
    slot = await client.post(
        f"/api/v1/doctors/{doctor_id}/availability",
        headers={"Authorization": f"Bearer {doctor_token}"},
        json={"start_time": start_time.isoformat(), "end_time": end_time.isoformat()},
    )
    assert slot.status_code == 201
    slot_id = slot.json()["id"]

    booking_payload = {"slot_id": slot_id, "reason": "Fever and cough"}
    headers = {
        "Authorization": f"Bearer {patient_token}",
        "Idempotency-Key": "booking-001",
    }
    booking_1 = await client.post("/api/v1/bookings", headers=headers, json=booking_payload)
    assert booking_1.status_code == 201

    booking_2 = await client.post("/api/v1/bookings", headers=headers, json=booking_payload)
    assert booking_2.status_code == 201
    assert booking_2.json()["id"] == booking_1.json()["id"]

    overlap = await client.post(
        f"/api/v1/doctors/{doctor_id}/availability",
        headers={"Authorization": f"Bearer {doctor_token}"},
        json={
            "start_time": (start_time + timedelta(minutes=10)).isoformat(),
            "end_time": (end_time + timedelta(minutes=10)).isoformat(),
        },
    )
    assert overlap.status_code == 409

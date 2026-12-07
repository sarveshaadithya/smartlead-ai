"""Backend tests for authentication, registration, JWT tokens, and RBAC."""

from __future__ import annotations


def test_register_and_login_flow(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Kavya Rao",
            "email": "kavya.rao@test.demo",
            "password": "StrongPassword#123",
            "role": "sales_rep",
        },
    )
    assert reg.status_code == 201
    body = reg.json()
    assert "access_token" in body
    assert body["user"]["email"] == "kavya.rao@test.demo"
    assert body["user"]["role"] == "sales_rep"

    # Duplicate email returns 409
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Kavya Rao",
            "email": "kavya.rao@test.demo",
            "password": "StrongPassword#123",
        },
    )
    assert dup.status_code == 409

    # Login succeeds
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "kavya.rao@test.demo", "password": "StrongPassword#123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    # /me returns user profile
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "kavya.rao@test.demo"


def test_invalid_login_and_protected_endpoint(client):
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.demo", "password": "WrongPassword!"},
    )
    assert bad.status_code == 401

    unauth = client.get("/api/v1/leads")
    assert unauth.status_code == 401

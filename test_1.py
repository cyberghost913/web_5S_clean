# tests/test_auth.py
import requests
import pytest

API = "http://localhost:8000"   # ← поставь адрес своего контейнера

def test_successful_registration():
    data = {
        "username": "testuser1",
        "password": "StrongPass1!"
    }
    r = requests.post(f"{API}/auth/register", data=data)
    assert r.status_code == 200

def test_duplicate_username():
    data = {
        "username": "testuser2",
        "password": "StrongPass1!"
    }

    # первая регистрация должна пройти
    requests.post(f"{API}/auth/register", data=data)
    r = requests.post(f"{API}/auth/register", data=data)
    assert r.status_code == 409   # или твой код ошибки

def test_weak_password():
    data = {
        "username": "testuser3.1",
        "password": "12345"
    }
    r = requests.post(f"{API}/auth/register", data=data)
    assert r.status_code == 422   # слабый пароль

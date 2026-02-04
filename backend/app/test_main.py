from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)

def test_register_new_user():
    response = client.post(
        "/register", 
        headers={"X-Token" : "Testing"},
        json={"email": "test@email.com", "plaintext_password": "test", "username": "test"},
    )
    assert response.status_code == 400
    assert response.json() == {"Success" : True}

def test_login_user():
    response = client.get(
        "/login",
        headers={"X-Token" : "Testing"},
        json={""}
    )

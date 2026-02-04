from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)

def test_register_new_user():
    response = client.post(
        "/register", 
        headers={"X-Token" : "Testing"},
        data={"email": "test2@email.com", "plaintext_password": "test", "username": "test"},
    )
    assert response.json()["Success"] == True


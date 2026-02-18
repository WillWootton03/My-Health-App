from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)

#def test_register_new_user():
#    response = client.post(
#        "/register", 
#        headers={"X-Token" : "Testing"},
#        data={"email": "test2@email.com", "plaintext_password": "test", "username": "test"},
#    )
#    assert response.json()["Success"] == True


def test_get_valid_user():
    response = client.post(
        "/login",
        data={"username": "test@email.com", "password" : "test" }
    )
    assert response.status_code >= 200 and response.status_code <= 300

def test_get_invalid_username_user():
    response = client.post(
        "/login",
        data={"username": "t", "password" : "p"}
    )
    assert response.status_code >= 400 and response.status_code <= 500

def test_get_invalid_password_user():
    response = client.post(
        "/login",
        data={"username" : "test", "password" : "p"}
    )
    assert response.status_code >= 400 and response.status_code <= 500

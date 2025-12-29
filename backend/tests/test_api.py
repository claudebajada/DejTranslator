from fastapi.testclient import TestClient
from backend.main import app
import os

client = TestClient(app)

def test_read_main():
    response = client.get("/documents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_upload_missing_file():
    response = client.post("/documents/upload")
    assert response.status_code == 422 # Unprocessable Entity (Missing file)

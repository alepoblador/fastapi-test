import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """
    Fixture to provide a TestClient instance for testing.
    """
    with TestClient(app) as c:
        yield c
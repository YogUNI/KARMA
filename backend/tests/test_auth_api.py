import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db
from app.db.models import Admin, Complaint, Analysis, Issue
from app.core.security import hash_password, create_access_token


@pytest.fixture
def mock_admin_user():
    admin = MagicMock(spec=Admin)
    admin.id = 1
    admin.email = "admin@karma.ac.id"
    admin.name = "Sekretariat Rektorat"
    admin.role = "super_admin"
    admin.biro = "ALL"
    admin.password_hash = hash_password("admin123")
    return admin


@pytest.fixture
def mock_biro_user():
    admin = MagicMock(spec=Admin)
    admin.id = 2
    admin.email = "biro.sarana@mercubuana.ac.id"
    admin.name = "Biro Sarana dan Prasarana"
    admin.role = "biro_officer"
    admin.biro = "BSP"
    admin.password_hash = hash_password("admin123")
    return admin


@pytest.fixture
def mock_db(mock_admin_user, mock_biro_user):
    session = MagicMock()
    return session


@pytest.fixture
def client(mock_db):
    def override_get_db():
        try:
            yield mock_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_login_success(client, mock_db, mock_admin_user):
    mock_db.execute.return_value.scalar_one_or_none.return_value = mock_admin_user

    response = client.post(
        "/api/auth/login",
        json={"email": "admin@karma.ac.id", "password": "admin123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["admin"]["email"] == "admin@karma.ac.id"
    assert data["admin"]["role"] == "super_admin"


def test_login_invalid_password(client, mock_db, mock_admin_user):
    mock_db.execute.return_value.scalar_one_or_none.return_value = mock_admin_user

    response = client.post(
        "/api/auth/login",
        json={"email": "admin@karma.ac.id", "password": "passwordsalah"},
    )
    assert response.status_code == 401
    assert "salah" in response.json()["detail"]


def test_login_user_not_found(client, mock_db):
    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    response = client.post(
        "/api/auth/login",
        json={"email": "unknown@mercubuana.ac.id", "password": "admin123"},
    )
    assert response.status_code == 401


def test_get_me_protected_endpoint(client, mock_db, mock_admin_user):
    mock_db.execute.return_value.scalar_one_or_none.return_value = mock_admin_user
    token = create_access_token(
        data={"sub": "1", "email": mock_admin_user.email, "role": "super_admin", "biro": "ALL"}
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "admin@karma.ac.id"


def test_admin_complaints_unauthorized_without_token(client):
    response = client.get("/api/admin/complaints")
    assert response.status_code == 401

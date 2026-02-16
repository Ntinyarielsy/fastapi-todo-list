"""Test cases for authentication functionality"""
import pytest
from datetime import timedelta
from jose import jwt

from src.todolist.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from src.todolist.security import SECRET_KEY, ALGORITHM
from src.todolist.settings import settings


# Check if bcrypt backend is working properly
def _bcrypt_works():
    """Check if bcrypt backend is compatible with current Python version"""
    try:
        hash_password("test")
        return True
    except (ValueError, AttributeError):
        return False


bcrypt_available = pytest.mark.skipif(
    not _bcrypt_works(),
    reason="bcrypt backend not compatible with current Python version"
)


# =============================================================================
# PASSWORD HASHING TESTS
# =============================================================================

@bcrypt_available
def test_hash_password():
    """Test that password hashing produces a hash different from the original"""
    password = "mysecretpassword"
    hashed = hash_password(password)

    assert hashed != password
    assert len(hashed) > 0


@bcrypt_available
def test_hash_password_different_each_time():
    """Test that hashing the same password twice produces different hashes (due to salt)"""
    password = "mysecretpassword"
    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2


@bcrypt_available
def test_verify_password_correct():
    """Test that verify_password returns True for correct password"""
    password = "mysecretpassword"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


@bcrypt_available
def test_verify_password_incorrect():
    """Test that verify_password returns False for incorrect password"""
    password = "mysecretpassword"
    hashed = hash_password(password)

    assert verify_password("wrongpassword", hashed) is False


@bcrypt_available
def test_verify_password_empty():
    """Test verify_password with empty string"""
    password = "mysecretpassword"
    hashed = hash_password(password)

    assert verify_password("", hashed) is False


# =============================================================================
# JWT TOKEN TESTS
# =============================================================================

def test_create_access_token():
    """Test that create_access_token returns a valid JWT string"""
    data = {"sub": "testuser"}
    token = create_access_token(data)

    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_with_custom_expiry():
    """Test creating a token with custom expiration delta"""
    data = {"sub": "testuser"}
    expires = timedelta(minutes=60)
    token = create_access_token(data, expires_delta=expires)

    # Decode and verify expiration is set
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert "exp" in payload


def test_decode_access_token_valid():
    """Test decoding a valid token returns the payload"""
    data = {"sub": "testuser"}
    token = create_access_token(data)

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "testuser"
    assert "exp" in payload


def test_decode_access_token_invalid():
    """Test decoding an invalid token returns None"""
    invalid_token = "invalid.token.here"

    payload = decode_access_token(invalid_token)

    assert payload is None


def test_decode_access_token_tampered():
    """Test decoding a tampered token returns None"""
    data = {"sub": "testuser"}
    token = create_access_token(data)

    # Tamper with the token
    tampered_token = token[:-5] + "xxxxx"

    payload = decode_access_token(tampered_token)

    assert payload is None


def test_decode_access_token_wrong_secret():
    """Test that a token created with a different secret cannot be decoded"""
    # Create token with different secret
    data = {"sub": "testuser"}
    wrong_secret_token = jwt.encode(data, "wrong_secret", algorithm=ALGORITHM)

    payload = decode_access_token(wrong_secret_token)

    assert payload is None


def test_token_contains_subject():
    """Test that the token payload contains the subject"""
    username = "myuser"
    data = {"sub": username}
    token = create_access_token(data)

    payload = decode_access_token(token)

    assert payload["sub"] == username


def test_token_preserves_additional_data():
    """Test that additional data in the token is preserved"""
    data = {"sub": "testuser", "role": "admin", "permissions": ["read", "write"]}
    token = create_access_token(data)

    payload = decode_access_token(token)

    assert payload["sub"] == "testuser"
    assert payload["role"] == "admin"
    assert payload["permissions"] == ["read", "write"]


# =============================================================================
# LOGIN ENDPOINT TESTS
# =============================================================================

def test_login_success(client):
    """Test successful login returns access token"""
    response = client.post(
        "/auth/login",
        data={
            "username": settings.TEST_USERNAME,
            "password": settings.TEST_PASSWORD,
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_username(client):
    """Test login with invalid username returns error"""
    response = client.post(
        "/auth/login",
        data={
            "username": "wronguser",
            "password": settings.TEST_PASSWORD,
        }
    )

    assert response.status_code == 200  # Returns 200 with error in body
    data = response.json()
    assert "error" in data
    assert data["error"] == "invalid credentials"


def test_login_invalid_password(client):
    """Test login with invalid password returns error"""
    response = client.post(
        "/auth/login",
        data={
            "username": settings.TEST_USERNAME,
            "password": "wrongpassword",
        }
    )

    assert response.status_code == 200  # Returns 200 with error in body
    data = response.json()
    assert "error" in data
    assert data["error"] == "invalid credentials"


def test_login_missing_credentials(client):
    """Test login with missing credentials returns 422"""
    response = client.post("/auth/login", data={})

    assert response.status_code == 422


def test_login_token_is_valid(client):
    """Test that the token returned from login is valid for authenticated requests"""
    # Login to get token
    login_response = client.post(
        "/auth/login",
        data={
            "username": settings.TEST_USERNAME,
            "password": settings.TEST_PASSWORD,
        }
    )
    token = login_response.json()["access_token"]

    # Use token to access protected endpoint
    response = client.get(
        "/tasks/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

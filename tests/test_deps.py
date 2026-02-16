"""Test cases for dependency functions"""
import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

from src.todolist.deps import get_current_user, rate_limit_key
from src.todolist.auth import create_access_token


# =============================================================================
# GET_CURRENT_USER TESTS
# =============================================================================

def test_get_current_user_valid_token():
    """Test get_current_user with a valid token"""
    token = create_access_token(data={"sub": "testuser"})
    mock_request = MagicMock()
    mock_request.state = MagicMock()

    user = get_current_user(mock_request, token)

    assert user == "testuser"
    assert mock_request.state.user == "testuser"


def test_get_current_user_invalid_token():
    """Test get_current_user with an invalid token raises 401"""
    mock_request = MagicMock()
    mock_request.state = MagicMock()

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(mock_request, "invalid_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "401 Unauthorized"


def test_get_current_user_missing_sub():
    """Test get_current_user with token missing 'sub' claim raises 401"""
    # Create a token without 'sub' claim
    from jose import jwt
    from src.todolist.security import SECRET_KEY, ALGORITHM

    token = jwt.encode({"data": "no_sub"}, SECRET_KEY, algorithm=ALGORITHM)
    mock_request = MagicMock()
    mock_request.state = MagicMock()

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(mock_request, token)

    assert exc_info.value.status_code == 401


def test_get_current_user_empty_token():
    """Test get_current_user with empty token raises 401"""
    mock_request = MagicMock()
    mock_request.state = MagicMock()

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(mock_request, "")

    assert exc_info.value.status_code == 401


# =============================================================================
# RATE_LIMIT_KEY TESTS
# =============================================================================

def test_rate_limit_key_with_user():
    """Test rate_limit_key returns user-based key when user is set"""
    mock_request = MagicMock()
    mock_request.state.user = "testuser"

    key = rate_limit_key(mock_request)

    assert key == "user:testuser"


def test_rate_limit_key_without_user():
    """Test rate_limit_key returns IP-based key when user is not set"""
    mock_request = MagicMock()
    mock_request.state = MagicMock(spec=[])  # No 'user' attribute
    mock_request.client.host = "192.168.1.1"

    with patch("src.todolist.deps.get_remote_address", return_value="192.168.1.1"):
        key = rate_limit_key(mock_request)

    assert key == "ip:192.168.1.1"


def test_rate_limit_key_user_none():
    """Test rate_limit_key returns IP-based key when user is None"""
    mock_request = MagicMock()
    mock_request.state.user = None
    mock_request.client.host = "10.0.0.1"

    with patch("src.todolist.deps.get_remote_address", return_value="10.0.0.1"):
        key = rate_limit_key(mock_request)

    assert key == "ip:10.0.0.1"

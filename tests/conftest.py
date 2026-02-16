import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session
from sqlmodel.pool import StaticPool
from src.todolist.main import app
from src.todolist.database import get_session
from src.todolist.settings import settings
from src.todolist.auth import create_access_token

TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

def override_get_session():
    with Session(engine) as session:
        yield session

@pytest.fixture(scope="session", autouse=True)
def create_test_db():
    """Create a new database for the test session"""
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)

@pytest.fixture()
def auth_token():
    """Generate a valid JWT token for testing"""
    return create_access_token(data={"sub": settings.TEST_USERNAME})

@pytest.fixture()
def auth_headers(auth_token):
    """Return authorization headers with a valid token"""
    return {"Authorization": f"Bearer {auth_token}"}

@pytest.fixture()
def client():
    app.dependency_overrides[get_session] = override_get_session
    # Disable rate limiting for tests by setting enabled=False
    original_enabled = app.state.limiter.enabled
    app.state.limiter.enabled = False
    with TestClient(app) as c:
        yield c
    app.state.limiter.enabled = original_enabled
    app.dependency_overrides.clear()

@pytest.fixture()
def authenticated_client(client, auth_headers):
    """Client with auth headers pre-configured via a wrapper"""
    class AuthenticatedClient:
        def __init__(self, client, headers):
            self._client = client
            self._headers = headers

        def get(self, url, **kwargs):
            kwargs.setdefault("headers", {}).update(self._headers)
            return self._client.get(url, **kwargs)

        def post(self, url, **kwargs):
            kwargs.setdefault("headers", {}).update(self._headers)
            return self._client.post(url, **kwargs)

        def patch(self, url, **kwargs):
            kwargs.setdefault("headers", {}).update(self._headers)
            return self._client.patch(url, **kwargs)

        def delete(self, url, **kwargs):
            kwargs.setdefault("headers", {}).update(self._headers)
            return self._client.delete(url, **kwargs)

    return AuthenticatedClient(client, auth_headers)

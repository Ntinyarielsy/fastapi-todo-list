# To-Do List API

A feature-rich FastAPI-based REST API to manage your tasks with SQLModel, authentication, security, and a SQLite database.

## Features

- ✅ Create, read, update, and delete tasks
- 📖 List all tasks with pagination support
- 🔍 Get specific tasks by ID
- ✏️ Partial updates with PATCH requests
- 🗑️ Delete tasks safely
- 🔐 User authentication and authorization
- 🛡️ Security utilities and password hashing
- ⏱️ Rate limiting to prevent abuse
- 📊 Auto-generated timestamps for tasks
- 🧪 Comprehensive test suite with pytest

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd todo_list
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv  # choose your own virtual environment name
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

## Usage

1. Run the server (after installing the package):
   ```bash
   uvicorn src.todolist.main:app --reload
   ```

2. Open your browser and go to:
   - API docs: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

The SQLite database file `tasks.db` is created automatically in the project root when the app starts.

## API Endpoints

### Create a Task
```bash
POST /tasks/
Content-Type: application/json

{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false
}
```

Response (201 Created):
```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false,
  "created_at": "2026-01-24T15:39:01.882Z"
}
```

### Get All Tasks
```bash
GET /tasks/?skip=0&limit=10
```
Parameters:
- `skip` (default: 0): Number of records to skip for pagination
- `limit` (default: 10, max: 100): Maximum number of records to return

### Get a Task by ID
```bash
GET /tasks/{task_id}
```

### Update a Task (Partial Update)
```bash
PATCH /tasks/{task_id}
Content-Type: application/json

{
  "title": "Updated title"
}
```
Supports updating any combination of fields: `title`, `description`, or `completed`. Only provided fields will be updated.

### Delete a Task
```bash
DELETE /tasks/{task_id}
```

## Testing

The project includes a comprehensive test suite with **67 tests** covering all functionality.

Run tests:
```bash
pytest
```

Run with verbose output:
```bash
pytest -v
```

With coverage:
```bash
pytest --cov=src
```

Run specific test file:
```bash
pytest tests/test_tasks.py -v
pytest tests/test_auth.py -v
```

### Test Coverage

| Test File | Description | Tests |
|-----------|-------------|-------|
| `test_tasks.py` | Task CRUD operations, pagination, auth | 26 |
| `test_auth.py` | Password hashing, JWT tokens, login | 18 |
| `test_deps.py` | Dependencies (auth, rate limiting) | 7 |
| `test_schemas.py` | Pydantic schema validation | 16 |

## Project Structure

```
todo_list/
├── src/
│   └── todolist/
│       ├── __init__.py
│       ├── main.py              # FastAPI application entry point
│       ├── routes.py            # API endpoint routes
│       ├── models.py            # SQLModel database models
│       ├── schemas.py           # Pydantic request/response schemas
│       ├── database.py          # Database configuration
│       ├── auth.py              # Authentication logic (JWT, password hashing)
│       ├── security.py          # Security utilities and OAuth2 scheme
│       ├── settings.py          # Application configuration from env
│       ├── deps.py              # Dependency injection (auth, rate limiting)
│       ├── limiter.py           # Rate limiting configuration
│       └── users.py             # User authentication endpoints
├── tests/
│   ├── __init__.py
│   ├── test_conftest.py         # Pytest fixtures (client, auth, db)
│   ├── test_tasks.py            # Task API endpoint tests
│   ├── test_auth.py             # Authentication & JWT tests
│   ├── test_deps.py             # Dependency function tests
│   └── test_schemas.py          # Pydantic schema validation tests
├── pyproject.toml               # Project configuration and dependencies
├── .gitignore                   # Git ignore patterns
├── .env                         # Environment variables (not in repo)
├── .env.example                 # Example environment variables
└── README.md                    # Project documentation
```

## Authentication & Security

The API includes built-in authentication and security features:

- **User Authentication** - User registration and login support
- **Password Security** - Hashed password storage using industry-standard algorithms
- **Rate Limiting** - Protection against abuse with configurable rate limits
- **Security Headers** - Proper HTTP security headers configured
- **Settings Management** - Centralized configuration via `settings.py`

## Task Model

Each task has the following properties:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | Auto | Unique task identifier (auto-generated) |
| `title` | String | Yes | Task title/name |
| `description` | String | No | Optional task description |
| `completed` | Boolean | No | Task completion status (default: false) |
| `created_at` | DateTime | Auto | Timestamp when task was created (auto-generated) |

## Running Tests with Fixtures

The test suite uses pytest fixtures defined in `conftest.py`:

- **`client`**: Provides a TestClient with test database (unauthenticated)
- **`authenticated_client`**: TestClient wrapper with valid JWT auth headers
- **`auth_token`**: Generates a valid JWT token for testing
- **`auth_headers`**: Returns authorization headers with Bearer token

Example tests:
```python
# Test authenticated endpoint
def test_create_task(authenticated_client):
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Buy groceries", "description": "Milk, eggs"}
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Buy groceries"

# Test unauthorized access
def test_create_task_unauthorized(client):
    response = client.post("/tasks/", json={"title": "Test"})
    assert response.status_code == 401
```

## Technologies

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLModel** - Combines SQLAlchemy ORM with Pydantic validation
- **Uvicorn** - ASGI server for running the application
- **SQLite** - Lightweight, file-based database
- **Pytest** - Testing framework with fixtures support
- **httpx** - Async HTTP client for testing
- **Python** - Language (version >=3.9)

## License

MIT

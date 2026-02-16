"""Test cases for the Task API endpoints"""
import pytest


# =============================================================================
# CREATE TASK TESTS
# =============================================================================

def test_create_task(authenticated_client):
    """Test creating a task with all fields"""
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Buy groceries", "description": "Milk, eggs", "completed": False}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk, eggs"
    assert data["completed"] is False
    assert "id" in data
    assert "created_at" in data


def test_create_task_minimal(authenticated_client):
    """Test creating a task with only required fields"""
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Simple task"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Simple task"
    assert data["description"] is None
    assert data["completed"] is False


def test_create_task_with_completed_true(authenticated_client):
    """Test creating a task that is already completed"""
    response = authenticated_client.post(
        "/tasks/",
        json={"title": "Already done", "completed": True}
    )
    assert response.status_code == 201
    assert response.json()["completed"] is True


def test_create_task_missing_title(authenticated_client):
    """Test that creating a task without a title fails validation"""
    response = authenticated_client.post(
        "/tasks/",
        json={"description": "No title provided"}
    )
    assert response.status_code == 422  # Validation error


def test_create_task_empty_title(authenticated_client):
    """Test creating a task with an empty string title"""
    response = authenticated_client.post(
        "/tasks/",
        json={"title": ""}
    )
    # Empty string is technically valid unless schema enforces min_length
    assert response.status_code in [201, 422]


# =============================================================================
# READ TASKS TESTS
# =============================================================================

def test_get_tasks(authenticated_client):
    """Test getting all tasks returns a list"""
    response = authenticated_client.get("/tasks/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_tasks_with_pagination(authenticated_client):
    """Test pagination with skip and limit parameters"""
    # Create multiple tasks
    for i in range(5):
        authenticated_client.post("/tasks/", json={"title": f"Task {i}"})

    # Test limit
    response = authenticated_client.get("/tasks/?limit=2")
    assert response.status_code == 200
    assert len(response.json()) <= 2

    # Test skip
    response_all = authenticated_client.get("/tasks/?limit=100")
    response_skip = authenticated_client.get("/tasks/?skip=2&limit=100")
    assert len(response_skip.json()) <= len(response_all.json()) - 2


def test_get_tasks_pagination_boundaries(authenticated_client):
    """Test pagination boundary values"""
    # skip=0 is valid
    response = authenticated_client.get("/tasks/?skip=0")
    assert response.status_code == 200

    # limit max is 100
    response = authenticated_client.get("/tasks/?limit=100")
    assert response.status_code == 200

    # limit > 100 should fail
    response = authenticated_client.get("/tasks/?limit=101")
    assert response.status_code == 422

    # negative skip should fail
    response = authenticated_client.get("/tasks/?skip=-1")
    assert response.status_code == 422


def test_get_single_task(authenticated_client):
    """Test getting a single task by ID"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Single task"},
    )
    task_id = create.json()["id"]

    response = authenticated_client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Single task"


def test_get_nonexistent_task(authenticated_client):
    """Test getting a task that doesn't exist returns 404"""
    response = authenticated_client.get("/tasks/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


# =============================================================================
# UPDATE TASK TESTS
# =============================================================================

def test_update_task_title(authenticated_client):
    """Test updating only the task title"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Old title", "description": "Keep this"},
    )
    task_id = create.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"title": "New title"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert response.json()["description"] == "Keep this"  # Unchanged


def test_update_task_description(authenticated_client):
    """Test updating only the task description"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Keep this"},
    )
    task_id = create.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"description": "New description"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Keep this"  # Unchanged
    assert response.json()["description"] == "New description"


def test_update_task_completed(authenticated_client):
    """Test marking a task as completed"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Incomplete task"},
    )
    task_id = create.json()["id"]
    assert create.json()["completed"] is False

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"completed": True},
    )

    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_update_task_multiple_fields(authenticated_client):
    """Test updating multiple fields at once"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Original", "description": "Original desc", "completed": False},
    )
    task_id = create.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated", "description": "Updated desc", "completed": True},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"
    assert data["description"] == "Updated desc"
    assert data["completed"] is True


def test_update_task_empty_body(authenticated_client):
    """Test updating with an empty body (no changes)"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "No change"},
    )
    task_id = create.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}",
        json={},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "No change"


def test_update_nonexistent_task(authenticated_client):
    """Test updating a task that doesn't exist returns 404"""
    response = authenticated_client.patch(
        "/tasks/99999",
        json={"title": "Won't work"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


# =============================================================================
# DELETE TASK TESTS
# =============================================================================

def test_delete_task(authenticated_client):
    """Test deleting a task"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "To be deleted"},
    )
    task_id = create.json()["id"]

    response = authenticated_client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    # Verify task is gone
    follow_up = authenticated_client.get(f"/tasks/{task_id}")
    assert follow_up.status_code == 404


def test_delete_nonexistent_task(authenticated_client):
    """Test deleting a task that doesn't exist returns 404"""
    response = authenticated_client.delete("/tasks/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_task_twice(authenticated_client):
    """Test deleting the same task twice returns 404 on second attempt"""
    create = authenticated_client.post(
        "/tasks/",
        json={"title": "Delete me twice"},
    )
    task_id = create.json()["id"]

    # First delete succeeds
    response = authenticated_client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    # Second delete fails
    response = authenticated_client.delete(f"/tasks/{task_id}")
    assert response.status_code == 404


# =============================================================================
# AUTHENTICATION TESTS (on task endpoints)
# =============================================================================

def test_create_task_unauthorized(client):
    """Test that creating a task without auth returns 401"""
    response = client.post(
        "/tasks/",
        json={"title": "Unauthorized task"}
    )
    assert response.status_code == 401


def test_get_tasks_unauthorized(client):
    """Test that getting tasks without auth returns 401"""
    response = client.get("/tasks/")
    assert response.status_code == 401


def test_get_single_task_unauthorized(client):
    """Test that getting a single task without auth returns 401"""
    response = client.get("/tasks/1")
    assert response.status_code == 401


def test_update_task_unauthorized(client):
    """Test that updating a task without auth returns 401"""
    response = client.patch("/tasks/1", json={"title": "New"})
    assert response.status_code == 401


def test_delete_task_unauthorized(client):
    """Test that deleting a task without auth returns 401"""
    response = client.delete("/tasks/1")
    assert response.status_code == 401


def test_invalid_token(client):
    """Test that an invalid token returns 401"""
    response = client.get(
        "/tasks/",
        headers={"Authorization": "Bearer invalid_token_here"}
    )
    assert response.status_code == 401

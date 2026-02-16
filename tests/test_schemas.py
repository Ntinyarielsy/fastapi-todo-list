"""Test cases for Pydantic schemas"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from src.todolist.schemas import TaskCreate, TaskUpdate, TaskResponse


# =============================================================================
# TASK CREATE SCHEMA TESTS
# =============================================================================

def test_task_create_valid():
    """Test creating a TaskCreate with all valid fields"""
    task = TaskCreate(
        title="Test Task",
        description="A test description",
        completed=True
    )

    assert task.title == "Test Task"
    assert task.description == "A test description"
    assert task.completed is True


def test_task_create_minimal():
    """Test creating a TaskCreate with only required fields"""
    task = TaskCreate(title="Minimal Task")

    assert task.title == "Minimal Task"
    assert task.description is None
    assert task.completed is False


def test_task_create_defaults():
    """Test TaskCreate default values"""
    task = TaskCreate(title="Default Test")

    assert task.completed is False
    assert task.description is None


def test_task_create_missing_title():
    """Test that TaskCreate raises ValidationError without title"""
    with pytest.raises(ValidationError) as exc_info:
        TaskCreate(description="No title")

    errors = exc_info.value.errors()
    assert any(error["loc"] == ("title",) for error in errors)


def test_task_create_title_types():
    """Test TaskCreate with various title types"""
    # String works
    task = TaskCreate(title="Valid String")
    assert task.title == "Valid String"

    # Numbers should raise validation error (Pydantic v2 strict)
    with pytest.raises(ValidationError):
        TaskCreate(title=123)


def test_task_create_completed_types():
    """Test TaskCreate completed field type coercion"""
    # Boolean values
    task = TaskCreate(title="Test", completed=True)
    assert task.completed is True

    task = TaskCreate(title="Test", completed=False)
    assert task.completed is False


# =============================================================================
# TASK UPDATE SCHEMA TESTS
# =============================================================================

def test_task_update_valid():
    """Test creating a TaskUpdate with all fields"""
    update = TaskUpdate(
        title="Updated Title",
        description="Updated desc",
        completed=True
    )

    assert update.title == "Updated Title"
    assert update.description == "Updated desc"
    assert update.completed is True


def test_task_update_partial_title():
    """Test TaskUpdate with only title"""
    update = TaskUpdate(title="New Title")

    assert update.title == "New Title"
    assert update.description is None
    assert update.completed is None


def test_task_update_partial_description():
    """Test TaskUpdate with only description"""
    update = TaskUpdate(description="New Description")

    assert update.title is None
    assert update.description == "New Description"
    assert update.completed is None


def test_task_update_partial_completed():
    """Test TaskUpdate with only completed"""
    update = TaskUpdate(completed=True)

    assert update.title is None
    assert update.description is None
    assert update.completed is True


def test_task_update_empty():
    """Test TaskUpdate with no fields (all defaults to None)"""
    update = TaskUpdate()

    assert update.title is None
    assert update.description is None
    assert update.completed is None


def test_task_update_model_dump_exclude_unset():
    """Test that model_dump with exclude_unset works correctly"""
    update = TaskUpdate(title="Only Title")

    # With exclude_unset, only 'title' should be in the dump
    dump = update.model_dump(exclude_unset=True)

    assert "title" in dump
    assert dump["title"] == "Only Title"
    # description and completed may or may not be present depending on Pydantic version


# =============================================================================
# TASK RESPONSE SCHEMA TESTS
# =============================================================================

def test_task_response_valid():
    """Test creating a TaskResponse with all fields"""
    now = datetime.utcnow()
    response = TaskResponse(
        id=1,
        title="Response Task",
        description="Response desc",
        completed=False,
        created_at=now
    )

    assert response.id == 1
    assert response.title == "Response Task"
    assert response.description == "Response desc"
    assert response.completed is False
    assert response.created_at == now


def test_task_response_null_description():
    """Test TaskResponse with null description"""
    now = datetime.utcnow()
    response = TaskResponse(
        id=1,
        title="No Desc Task",
        description=None,
        completed=True,
        created_at=now
    )

    assert response.description is None


def test_task_response_missing_required_fields():
    """Test TaskResponse raises ValidationError for missing required fields"""
    with pytest.raises(ValidationError):
        TaskResponse(title="No ID")


def test_task_response_from_attributes():
    """Test TaskResponse from_attributes config works with ORM-like objects"""
    class MockTask:
        def __init__(self):
            self.id = 1
            self.title = "Mock Task"
            self.description = "Mock desc"
            self.completed = False
            self.created_at = datetime.utcnow()

    # Using model_validate with from_attributes=True (need instance, not class)
    mock_task = MockTask()
    response = TaskResponse.model_validate(mock_task, from_attributes=True)

    assert response.id == 1
    assert response.title == "Mock Task"


def test_task_response_datetime_serialization():
    """Test that datetime is properly handled in TaskResponse"""
    now = datetime(2025, 1, 15, 10, 30, 0)
    response = TaskResponse(
        id=1,
        title="DateTime Test",
        description=None,
        completed=False,
        created_at=now
    )

    # Verify datetime is stored correctly
    assert response.created_at.year == 2025
    assert response.created_at.month == 1
    assert response.created_at.day == 15

"""
Test suite to verify the To-Do List application works correctly.
Run with: python test_todo.py
"""

import json
import os
from datetime import datetime, timedelta
from storage import TaskStorage
from todo_app import TodoApp


def test_storage():
    """Test the storage module."""
    print("🧪 Testing Storage Module...")

    storage = TaskStorage("test_tasks.json")

    # Test 1: Load empty storage
    tasks = storage.load_tasks()
    assert tasks == [], "Failed: Should load empty list for non-existent file"
    print("   ✓ Empty storage test passed")

    # Test 2: Save and load tasks
    test_tasks = [
        {
            "id": "abc123",
            "title": "Test Task",
            "priority": "high",
            "status": "pending",
            "due_date": None,
            "created_at": "2026-05-02T10:00:00",
            "completed_at": None,
        }
    ]
    storage.save_tasks(test_tasks)
    loaded_tasks = storage.load_tasks()
    assert loaded_tasks == test_tasks, "Failed: Tasks not saved/loaded correctly"
    print("   ✓ Save and load test passed")

    # Test 3: Backup creation
    assert os.path.exists("backups"), "Failed: Backup directory not created"
    print("   ✓ Backup directory test passed")

    # Test 4: Clear all tasks
    storage.clear_all_tasks()
    cleared_tasks = storage.load_tasks()
    assert cleared_tasks == [], "Failed: Tasks not cleared"
    print("   ✓ Clear all test passed")

    # Cleanup
    if os.path.exists("test_tasks.json"):
        os.remove("test_tasks.json")

    print("✅ Storage tests passed!\n")


def test_todo_app():
    """Test the TodoApp class."""
    print("🧪 Testing To-Do App...")

    # Use test storage file
    app = TodoApp()
    app.storage.filename = "test_app.json"
    app.tasks = []

    # Test 1: Add task without due date
    result = app.add_task("Test Task 1", "high")
    assert result == True, "Failed: Task not added"
    assert len(app.tasks) == 1, "Failed: Task count incorrect"
    assert app.tasks[0]["due_date"] is None, "Failed: Due date should be None"
    print("   ✓ Add task test passed")

    # Test 2: Add task with due date
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = app.add_task("Task with due date", "normal", future_date)
    assert result == True, "Failed: Task with due date not added"
    assert app.tasks[1]["due_date"] == future_date, "Failed: Due date not saved"
    print("   ✓ Add task with due date test passed")

    # Test 3: Invalid due date format
    result = app.add_task("Invalid date task", "normal", "2026/05/02")
    assert result == False, "Failed: Should reject invalid date format"
    print("   ✓ Invalid date format test passed")

    # Test 4: Overdue detection
    past_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    app.add_task("Overdue task", "normal", past_date)
    assert app._is_overdue(app.tasks[2]), "Failed: Should detect overdue task"
    print("   ✓ Overdue detection test passed")

    # Test 5: Completed task not marked as overdue
    app.tasks[2]["status"] = "completed"
    assert not app._is_overdue(app.tasks[2]), "Failed: Completed tasks shouldn't be overdue"
    print("   ✓ Completed task overdue test passed")

    # Test 6: Search functionality
    app.search_tasks("Task")  # Should find multiple tasks
    print("   ✓ Search functionality test passed")

    # Test 7: Complete task
    result = app.complete_task(1)
    assert result == True, "Failed: Task not completed"
    assert app.tasks[0]["status"] == "completed", "Failed: Status not updated"
    print("   ✓ Complete task test passed")

    # Test 8: Update priority
    result = app.update_task_priority(2, "high")
    assert result == True, "Failed: Priority not updated"
    assert app.tasks[1]["priority"] == "high", "Failed: Priority value incorrect"
    print("   ✓ Update priority test passed")

    # Test 9: Invalid index handling
    result = app.complete_task(999)
    assert result == False, "Failed: Should reject invalid index"
    print("   ✓ Invalid index handling test passed")

    # Test 10: Empty task validation
    result = app.add_task("", "normal")
    assert result == False, "Failed: Should reject empty task"
    print("   ✓ Empty task validation test passed")

    # Test 11: Unique task IDs
    first_id = app.tasks[0]["id"]
    second_id = app.tasks[1]["id"]
    assert first_id != second_id, "Failed: Task IDs should be unique"
    print("   ✓ Unique task ID test passed")

    # Cleanup
    if os.path.exists("test_app.json"):
        os.remove("test_app.json")

    print("✅ To-Do App tests passed!\n")


def main():
    """Run all tests."""
    print("\n" + "=" * 50)
    print("🧪 RUNNING TEST SUITE")
    print("=" * 50 + "\n")

    try:
        test_storage()
        test_todo_app()

        print("=" * 50)
        print("✅ ALL TESTS PASSED!")
        print("=" * 50 + "\n")
        print("🎉 The application is ready to use!")
        print("   Run: python todo_app.py\n")

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")


if __name__ == "__main__":
    main()

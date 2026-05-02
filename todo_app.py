"""
CLI-based To-Do List Application.
Allows users to manage tasks with persistent storage, due dates, and search.
"""

import sys
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from storage import TaskStorage


# Color codes for terminal output
class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

    @staticmethod
    def disable():
        """Disable colors for unsupported terminals."""
        Colors.GREEN = ''
        Colors.RED = ''
        Colors.YELLOW = ''
        Colors.BLUE = ''
        Colors.RESET = ''
        Colors.BOLD = ''


class TodoApp:
    """Main application class for managing to-do tasks."""

    def __init__(self):
        """Initialize the TodoApp with storage."""
        self.storage = TaskStorage("tasks.json")
        self.tasks = self.storage.load_tasks()

    def add_task(self, title: str, priority: str = "normal", due_date: Optional[str] = None) -> bool:
        """
        Add a new task to the list.

        Args:
            title: The task description.
            priority: Priority level (low, normal, high). Defaults to "normal".
            due_date: Due date in YYYY-MM-DD format. Optional.

        Returns:
            True if task was added successfully.
        """
        if not title or not title.strip():
            print("❌ Task title cannot be empty!")
            return False

        # Validate due date if provided
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                print("❌ Invalid due date format! Use YYYY-MM-DD")
                return False

        task = {
            "id": str(uuid.uuid4())[:8],  # Use UUID for unique IDs
            "title": title.strip(),
            "priority": priority.lower() if priority in ["low", "normal", "high"] else "normal",
            "status": "pending",
            "due_date": due_date,
            "created_at": datetime.now().isoformat(),
            "completed_at": None,
        }

        self.tasks.append(task)
        if self.storage.save_tasks(self.tasks):
            print(f"✅ Task added: '{title}'")
            return True
        else:
            self.tasks.pop()  # Remove task if save fails
            return False

    def view_tasks(self, filter_status: str = None, sort_by_priority: bool = True) -> None:
        """
        Display all tasks in a formatted manner.

        Args:
            filter_status: Filter by status ("pending", "completed"). None shows all.
            sort_by_priority: Sort by priority (high first). Default True.
        """
        if not self.tasks:
            print("\n📋 No tasks found. Add one to get started!\n")
            return

        tasks_to_display = self.tasks
        if filter_status:
            tasks_to_display = [t for t in self.tasks if t["status"] == filter_status]

        if not tasks_to_display:
            print(f"\n📋 No {filter_status} tasks found.\n")
            return

        # Sort tasks: pending first, then by priority
        if sort_by_priority:
            priority_order = {"high": 0, "normal": 1, "low": 2}
            tasks_to_display = sorted(
                tasks_to_display,
                key=lambda x: (x["status"] == "completed", priority_order.get(x["priority"], 1))
            )

        print("\n" + "=" * 90)
        print(f"{Colors.BOLD}📋 YOUR TASKS{Colors.RESET}")
        print("=" * 90)

        for idx, task in enumerate(tasks_to_display, 1):
            status_icon = "✓" if task["status"] == "completed" else "○"
            priority_icon = self._get_priority_icon(task["priority"])
            is_overdue = self._is_overdue(task)

            # Color coding
            if task["status"] == "completed":
                status_color = Colors.GREEN
            elif is_overdue:
                status_color = Colors.RED
            else:
                status_color = Colors.RESET

            print(f"\n[{idx}] {status_icon} {status_color}{task['title']}{Colors.RESET}")
            print(f"    Priority: {priority_icon} {task['priority'].upper()}")
            print(f"    Status: {status_color}{task['status'].upper()}{Colors.RESET}")
            
            if is_overdue and task["status"] != "completed":
                print(f"    {Colors.RED}⚠️  OVERDUE{Colors.RESET}")
            
            if task["due_date"]:
                print(f"    Due: {task['due_date']}")
            
            print(f"    Created: {task['created_at'][:10]}")

            if task["completed_at"]:
                print(f"    Completed: {task['completed_at'][:10]}")

        print("\n" + "=" * 90 + "\n")

    def complete_task(self, task_index: int) -> bool:
        """
        Mark a task as completed.

        Args:
            task_index: The 1-based index of the task.

        Returns:
            True if successful, False otherwise.
        """
        if not self._is_valid_index(task_index):
            return False

        idx = task_index - 1
        if self.tasks[idx]["status"] == "completed":
            print("⚠️  Task is already completed!")
            return False

        self.tasks[idx]["status"] = "completed"
        self.tasks[idx]["completed_at"] = datetime.now().isoformat()

        if self.storage.save_tasks(self.tasks):
            print(f"✅ Task marked as completed: '{self.tasks[idx]['title']}'")
            return True
        else:
            # Revert changes if save fails
            self.tasks[idx]["status"] = "pending"
            self.tasks[idx]["completed_at"] = None
            return False

    def delete_task(self, task_index: int) -> bool:
        """
        Delete a task by its index with confirmation.

        Args:
            task_index: The 1-based index of the task.

        Returns:
            True if successful, False otherwise.
        """
        if not self._is_valid_index(task_index):
            return False

        idx = task_index - 1
        task_title = self.tasks[idx]['title']
        
        # Ask for confirmation
        confirm = input(f"⚠️  Delete '{task_title}'? (yes/no): ").strip().lower()
        if confirm != "yes":
            print("Cancelled.")
            return False

        deleted_task = self.tasks.pop(idx)

        if self.storage.save_tasks(self.tasks):
            print(f"🗑️  Task deleted: '{deleted_task['title']}'")
            return True
        else:
            # Restore task if save fails
            self.tasks.insert(idx, deleted_task)
            return False

    def update_task_priority(self, task_index: int, priority: str) -> bool:
        """
        Update the priority of a task.

        Args:
            task_index: The 1-based index of the task.
            priority: The new priority level (low, normal, high).

        Returns:
            True if successful, False otherwise.
        """
        if priority not in ["low", "normal", "high"]:
            print("❌ Priority must be 'low', 'normal', or 'high'!")
            return False

        if not self._is_valid_index(task_index):
            return False

        idx = task_index - 1
        old_priority = self.tasks[idx]["priority"]
        self.tasks[idx]["priority"] = priority

        if self.storage.save_tasks(self.tasks):
            print(f"✅ Priority updated: '{self.tasks[idx]['title']}' ({priority})")
            return True
        else:
            self.tasks[idx]["priority"] = old_priority
            return False

    def clear_all_tasks(self) -> bool:
        """
        Clear all completed tasks or all tasks if none are completed.

        Returns:
            True if successful, False otherwise.
        """
        if not self.tasks:
            print("❌ No tasks to clear!")
            return False

        confirm = input("⚠️  Are you sure? This cannot be undone. (yes/no): ").strip().lower()
        if confirm != "yes":
            print("Cancelled.")
            return False

        if self.storage.clear_all_tasks():
            self.tasks = []
            print("✅ All tasks cleared!")
            return True

        return False

    def _is_valid_index(self, task_index: int) -> bool:
        """
        Check if the task index is valid.

        Args:
            task_index: The 1-based index to check.

        Returns:
            True if valid, False otherwise.
        """
        if not isinstance(task_index, int) or task_index < 1 or task_index > len(self.tasks):
            print(f"❌ Invalid task index! Choose between 1 and {len(self.tasks)}")
            return False
        return True

    def _get_priority_icon(self, priority: str) -> str:
        """Get the icon for a priority level."""
        icons = {"low": "🟢", "normal": "🟡", "high": "🔴"}
        return icons.get(priority, "🟡")

    def _is_overdue(self, task: Dict[str, Any]) -> bool:
        """Check if a task is overdue."""
        if not task["due_date"] or task["status"] == "completed":
            return False
        try:
            due_date = datetime.strptime(task["due_date"], "%Y-%m-%d").date()
            return due_date < datetime.now().date()
        except ValueError:
            return False

    def search_tasks(self, keyword: str) -> None:
        """
        Search tasks by keyword.

        Args:
            keyword: The search keyword.
        """
        if not keyword or not keyword.strip():
            print("❌ Search keyword cannot be empty!")
            return

        keyword_lower = keyword.lower().strip()
        matching_tasks = [
            t for t in self.tasks
            if keyword_lower in t["title"].lower()
        ]

        if not matching_tasks:
            print(f"\n📋 No tasks found matching '{keyword}'.\n")
            return

        print(f"\n{Colors.BOLD}🔍 SEARCH RESULTS: {len(matching_tasks)} match(es){Colors.RESET}\n")
        print("=" * 90)

        for idx, task in enumerate(matching_tasks, 1):
            status_icon = "✓" if task["status"] == "completed" else "○"
            priority_icon = self._get_priority_icon(task["priority"])
            is_overdue = self._is_overdue(task)

            print(f"\n[{idx}] {status_icon} {task['title']}")
            print(f"    Priority: {priority_icon} {task['priority'].upper()}")
            print(f"    Status: {task['status'].upper()}")
            if is_overdue and task["status"] != "completed":
                print(f"    {Colors.RED}⚠️  OVERDUE{Colors.RESET}")
            if task["due_date"]:
                print(f"    Due: {task['due_date']}")

        print("\n" + "=" * 90 + "\n")

    def show_summary(self) -> None:
        """Display a summary dashboard of tasks."""
        total = len(self.tasks)
        pending = len([t for t in self.tasks if t["status"] == "pending"])
        completed = len([t for t in self.tasks if t["status"] == "completed"])
        high_priority = len([t for t in self.tasks if t["priority"] == "high" and t["status"] == "pending"])
        overdue = len([t for t in self.tasks if self._is_overdue(t)])

        print("\n" + "=" * 90)
        print(f"{Colors.BOLD}📊 TASK SUMMARY DASHBOARD{Colors.RESET}")
        print("=" * 90)
        print(f"  Total Tasks:        {Colors.BLUE}{total}{Colors.RESET}")
        print(f"  Pending:            {Colors.YELLOW}{pending}{Colors.RESET}")
        print(f"  Completed:          {Colors.GREEN}{completed}{Colors.RESET}")
        print(f"  High Priority:      {Colors.RED}{high_priority}{Colors.RESET}")
        print(f"  Overdue:            {Colors.RED}{overdue}{Colors.RESET}")
        
        if total > 0:
            completion_rate = (completed / total) * 100
            print(f"  Completion Rate:    {Colors.GREEN}{completion_rate:.1f}%{Colors.RESET}")
        
        print("=" * 90 + "\n")


def display_menu() -> None:
    """Display the main menu."""
    print("\n" + "=" * 90)
    print(f"{Colors.BOLD}🎯 TO-DO LIST APPLICATION{Colors.RESET}")
    print("=" * 90)
    print("1. ➕  Add a new task")
    print("2. 📋 View all tasks")
    print("3. ✓  Mark task as completed")
    print("4. 🗑️  Delete a task")
    print("5. ⏳ View pending tasks")
    print("6. ✅ View completed tasks")
    print("7. 🎯 Update task priority")
    print("8. 🔍 Search tasks")
    print("9. 📈 Show summary dashboard")
    print("10. 🧹 Clear all tasks")
    print("11. 🚪 Exit")
    print("=" * 90 + "\n")


def get_positive_integer(prompt: str) -> int:
    """
    Get a positive integer input from the user.

    Args:
        prompt: The prompt to display.

    Returns:
        The positive integer entered by the user, or -1 if invalid.
    """
    try:
        value = int(input(prompt))
        if value < 1:
            print("❌ Please enter a positive number!")
            return -1
        return value
    except ValueError:
        print("❌ Invalid input! Please enter a number.")
        return -1


def main() -> None:
    """Main entry point for the application."""
    app = TodoApp()

    print("\n🎉 Welcome to the To-Do List Application!\n")
    
    # Show summary on startup if tasks exist
    if app.tasks:
        app.show_summary()

    while True:
        display_menu()
        choice = input("Select an option (1-11): ").strip()

        if choice == "1":
            title = input("📝 Enter task description: ").strip()
            if title:
                priority = input("Priority (low/normal/high) [default: normal]: ").strip().lower()
                priority = priority if priority in ["low", "normal", "high"] else "normal"
                
                due_date = input("Due date (YYYY-MM-DD) [optional, press Enter to skip]: ").strip()
                due_date = due_date if due_date else None
                
                app.add_task(title, priority, due_date)
            else:
                print("❌ Task cannot be empty!")

        elif choice == "2":
            app.view_tasks()

        elif choice == "3":
            app.view_tasks(filter_status="pending")
            task_index = get_positive_integer("Enter task number to complete: ")
            if task_index != -1:
                app.complete_task(task_index)

        elif choice == "4":
            app.view_tasks()
            task_index = get_positive_integer("Enter task number to delete: ")
            if task_index != -1:
                app.delete_task(task_index)

        elif choice == "5":
            app.view_tasks(filter_status="pending")

        elif choice == "6":
            app.view_tasks(filter_status="completed")

        elif choice == "7":
            app.view_tasks()
            task_index = get_positive_integer("Enter task number to update: ")
            if task_index != -1:
                priority = input("New priority (low/normal/high): ").strip().lower()
                if priority in ["low", "normal", "high"]:
                    app.update_task_priority(task_index, priority)
                else:
                    print("❌ Invalid priority! Use 'low', 'normal', or 'high'.")

        elif choice == "8":
            keyword = input("🔍 Enter search keyword: ").strip()
            if keyword:
                app.search_tasks(keyword)

        elif choice == "9":
            app.show_summary()

        elif choice == "10":
            app.clear_all_tasks()

        elif choice == "11":
            print("\n👋 Thank you for using To-Do List Application. Goodbye!\n")
            break

        else:
            print("❌ Invalid option! Please select 1-11.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Application interrupted. Goodbye!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}\n")
        sys.exit(1)

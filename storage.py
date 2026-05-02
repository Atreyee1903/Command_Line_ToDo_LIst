"""
Storage module for managing task persistence.
Handles reading and writing tasks to a JSON file with backup support.
"""

import json
import os
import shutil
from datetime import datetime
from typing import List, Dict, Any


class TaskStorage:
    """Manages persistent storage of tasks in JSON format with backups."""

    def __init__(self, filename: str = "tasks.json"):
        """
        Initialize the TaskStorage.

        Args:
            filename: The name of the JSON file to store tasks.
        """
        self.filename = filename
        self.backup_dir = "backups"
        self._ensure_backup_dir()

    def _ensure_backup_dir(self) -> None:
        """Ensure backup directory exists."""
        if not os.path.exists(self.backup_dir):
            try:
                os.makedirs(self.backup_dir)
            except OSError:
                pass  # Directory might already exist

    def load_tasks(self) -> List[Dict[str, Any]]:
        """
        Load tasks from the JSON file.

        Returns:
            A list of task dictionaries. Returns empty list if file doesn't exist.
        """
        if not os.path.exists(self.filename):
            return []

        try:
            with open(self.filename, "r") as f:
                content = f.read().strip()
                if not content:
                    return []
                tasks = json.loads(content)
                return tasks if isinstance(tasks, list) else []
        except (json.JSONDecodeError, IOError) as e:
            print(f"⚠️  Error reading tasks file: {e}")
            return []

    def save_tasks(self, tasks: List[Dict[str, Any]]) -> bool:
        """
        Save tasks to the JSON file with automatic backup.

        Args:
            tasks: A list of task dictionaries to save.

        Returns:
            True if save was successful, False otherwise.
        """
        try:
            # Create backup before saving
            if os.path.exists(self.filename):
                self._create_backup()

            # Write new tasks
            with open(self.filename, "w") as f:
                json.dump(tasks, f, indent=2)
            return True
        except IOError as e:
            print(f"❌ Error saving tasks: {e}")
            return False

    def _create_backup(self) -> None:
        """Create a backup of the current tasks file."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(self.backup_dir, f"tasks_backup_{timestamp}.json")
            shutil.copy2(self.filename, backup_file)
        except Exception as e:
            print(f"⚠️  Warning: Could not create backup: {e}")

    def clear_all_tasks(self) -> bool:
        """
        Clear all tasks from storage.

        Returns:
            True if successful, False otherwise.
        """
        return self.save_tasks([])

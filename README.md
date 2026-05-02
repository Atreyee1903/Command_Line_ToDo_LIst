# 🎯 CLI-Based To-Do List Application

A command-line task management application that lets you add, organize, and track tasks with persistent storage.

## 📋 What is This?

This is a Python CLI application for managing daily tasks. It provides a simple menu-based interface to create, view, complete, and delete tasks. All tasks are automatically saved to a JSON file so your data persists between sessions.

## 🚀 Quick Start

```bash
cd Command_Based_To_Do_List
python todo_app.py
```

## 💡 Main Features

- **Add tasks** with optional priority levels (low/normal/high)
- **View tasks** with status (pending/completed) and timestamps
- **Mark tasks complete** to track progress
- **Delete tasks** permanently
- **Filter by status** to see pending or completed tasks
- **Persistent storage** - automatically saves to `tasks.json`

## 📁 Files

- `todo_app.py` - Main application (entry point)
- `storage.py` - Handles JSON file operations
- `test_todo.py` - Test suite (run: `python test_todo.py`)
- `tasks.json` - Your task data (auto-created)

## 🎮 Menu Options

1. Add a new task
2. View all tasks
3. Mark task as completed
4. Delete a task
5. View pending tasks
6. View completed tasks
7. Update task priority
8. Clear all tasks
9. Exit

## 📝 How It Works

Tasks are stored as JSON objects with these fields:
- `id` - Unique task identifier
- `title` - Task description
- `priority` - low, normal, or high
- `status` - pending or completed
- `created_at` - Creation timestamp
- `completed_at` - Completion timestamp (if completed)

## ✨ Key Design Points

- **Modular design** - Separate storage and app logic
- **Type hints** - Better code clarity
- **Error handling** - Gracefully handles invalid input and file errors
- **No external dependencies** - Pure Python with standard library only

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "python: command not found" | Install Python 3 or use `python3 todo_app.py` |
| Tasks not saving | Check folder write permissions |
| Menu display issues | Resize terminal window to be wider |

---

For detailed documentation, see [QUICKSTART.md](QUICKSTART.md), [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md), or [FEATURES.md](FEATURES.md).

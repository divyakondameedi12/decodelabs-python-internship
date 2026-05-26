# ============================================================
#   DecodeLabs — Python Internship | Batch 2026
#   Project 1  :  To-Do List
#   Key Skills :  Lists, append(), for loops, enumerate()
#   Author     :  Junior Python Developer @ DecodeLabs
# ============================================================

import json
import os

# ── Data Store ───────────────────────────────────────────────
# A list acts as our in-memory database.
# Each task is a dictionary (like a row in a SQL table).
# Structure: { "id": int, "task": str, "status": str }

my_tasks = []          # The main task list  →  my_tasks = []
next_id  = 1           # Auto-increment primary key


# ── Persistence helpers (RAM → Disk) ─────────────────────────
DATA_FILE = "tasks.json"   # Serialization target (JSON)

def load_tasks():
    """Load tasks from disk into memory on startup."""
    global my_tasks, next_id
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            my_tasks = data.get("tasks", [])
            next_id  = data.get("next_id", 1)

def save_tasks():
    """Persist the in-memory list to disk so data survives restart."""
    with open(DATA_FILE, "w") as f:
        json.dump({"tasks": my_tasks, "next_id": next_id}, f, indent=4)


# ── Core Functions (Decoupled Architecture) ──────────────────

def add_task():
    """INPUT phase — get task from user and append to list."""
    global next_id
    print("\n" + "─" * 45)
    task_name = input("  📝  Enter your task  : ").strip()

    if not task_name:
        print("  ⚠️   Task cannot be empty. Try again.")
        return

    # Build a dictionary row (mirrors a database table row)
    task = {
        "id"    : next_id,
        "task"  : task_name,
        "status": "Pending"
    }

    my_tasks.append(task)   # list.append()  →  INSERT INTO tasks
    next_id += 1
    save_tasks()

    print(f"\n  ✅  Task #{task['id']} added  →  \"{task_name}\"")


def view_tasks():
    """OUTPUT phase — iterate the list and display every task."""
    print("\n" + "═" * 45)
    print("       📋  YOUR TO-DO LIST")
    print("═" * 45)

    if not my_tasks:
        print("  🗂️   No tasks yet! Add one first.")
        print("═" * 45)
        return

    # enumerate() — professional way (Index + Value simultaneously)
    for index, task in enumerate(my_tasks, start=1):
        status_icon = "✅" if task["status"] == "Done" else "⏳"
        print(f"  {index}.  {status_icon}  [{task['id']:02d}]  {task['task']}"
              f"  —  {task['status']}")

    # Summary
    done    = sum(1 for t in my_tasks if t["status"] == "Done")
    pending = len(my_tasks) - done
    print("─" * 45)
    print(f"       Total: {len(my_tasks)}  |  Done: {done}  |  Pending: {pending}")
    print("═" * 45)


def mark_done():
    """PROCESS phase — update a task's status (modify the data)."""
    view_tasks()
    if not my_tasks:
        return

    try:
        choice = int(input("\n  Enter task NUMBER to mark as Done : "))
        if 1 <= choice <= len(my_tasks):
            my_tasks[choice - 1]["status"] = "Done"
            save_tasks()
            print(f"\n  🎉  Task \"{my_tasks[choice-1]['task']}\" marked as Done!")
        else:
            print("  ⚠️   Invalid number. Please try again.")
    except ValueError:
        print("  ⚠️   Please enter a valid number.")


def delete_task():
    """PROCESS phase — remove a task from the list."""
    view_tasks()
    if not my_tasks:
        return

    try:
        choice = int(input("\n  Enter task NUMBER to delete : "))
        if 1 <= choice <= len(my_tasks):
            removed = my_tasks.pop(choice - 1)   # removes from list
            save_tasks()
            print(f"\n  🗑️   Task \"{removed['task']}\" deleted.")
        else:
            print("  ⚠️   Invalid number. Please try again.")
    except ValueError:
        print("  ⚠️   Please enter a valid number.")


# ── Main Menu (User Interface / VIEW layer) ───────────────────

def show_menu():
    print("\n" + "═" * 45)
    print("    🚀  DecodeLabs — To-Do List Manager")
    print("═" * 45)
    print("    1.  ➕  Add a Task")
    print("    2.  📋  View All Tasks")
    print("    3.  ✅  Mark Task as Done")
    print("    4.  🗑️   Delete a Task")
    print("    5.  🚪  Exit")
    print("─" * 45)


def main():
    """Entry point — the gatekeeper of the application."""
    print("\n  Welcome to DecodeLabs To-Do List! 🎯")
    load_tasks()   # Load persisted data from disk on startup

    while True:
        show_menu()
        choice = input("    Choose an option (1-5) : ").strip()

        if   choice == "1":
            add_task()
        elif choice == "2":
            view_tasks()
        elif choice == "3":
            mark_done()
        elif choice == "4":
            delete_task()
        elif choice == "5":
            print("\n  👋  Goodbye! Keep building. — DecodeLabs\n")
            break
        else:
            print("\n  ⚠️   Invalid choice. Please enter 1 to 5.")


# ── Gatekeeper Guard ─────────────────────────────────────────
if __name__ == "__main__":
    main()

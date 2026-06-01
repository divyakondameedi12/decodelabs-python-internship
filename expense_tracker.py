# ============================================================
#   DecodeLabs — Python Internship | Batch 2026
#   Project 2  :  Expense Tracker
#   Key Skills :  Accumulators, while loop, try/except,
#                 type casting (float), sentinel values,
#                 JSON persistence (RAM → Disk)
#   Author     :  Junior Python Developer @ DecodeLabs
# ============================================================

import json
import os
from datetime import datetime

# ── Constants ─────────────────────────────────────────────────
DATA_FILE  = "expenses.json"
SENTINEL   = "done"           # Kill switch — graceful shutdown

CATEGORIES = [
    "Food", "Transport", "Shopping",
    "Bills", "Health", "Education", "Other"
]


# ── Persistence Helpers (RAM → Disk via JSON Serialization) ───

def load_expenses():
    """Load saved expense records from disk into memory."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []   # Fresh start if no file exists

def save_expenses(expenses):
    """Serialize the in-memory list to disk so data survives restart."""
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=4)


# ── Phase 1: INPUT — The Gatekeeper ───────────────────────────

def get_valid_amount():
    """
    Defensive coding (Poka-Yoke):
    '100' (string) + '50' (string) = '10050' → DISASTER
    float('100') + float('50') = 150.0      → TRUTH
    """
    while True:
        raw = input("  💰  Enter amount (or type 'done' to finish) : ").strip()

        # ── Sentinel value check — The Kill Switch ────────────
        if raw.lower() == SENTINEL:
            return SENTINEL

        # ── Type-safety gate (try/except = Digital Poka-Yoke) ─
        try:
            amount = float(raw)
            if amount <= 0:
                print("  ⚠️   Amount must be greater than 0. Try again.")
                continue
            return amount
        except ValueError:
            # Garbage In = Garbage Out — reject invalid data
            print("  ⚠️   Invalid input. Please enter a number (e.g., 100, 50.5).")

def get_category():
    """Let the user pick a spending category."""
    print("\n  📂  Categories:")
    for i, cat in enumerate(CATEGORIES, start=1):
        print(f"       {i}. {cat}")
    while True:
        try:
            choice = int(input("  Choose category (1-7) : "))
            if 1 <= choice <= len(CATEGORIES):
                return CATEGORIES[choice - 1]
            print("  ⚠️   Enter a number between 1 and 7.")
        except ValueError:
            print("  ⚠️   Please enter a valid number.")

def get_description():
    desc = input("  📝  Description (e.g., Lunch, Bus ticket) : ").strip()
    return desc if desc else "No description"


# ── Phase 2: PROCESS — The Accumulator Engine ─────────────────

def add_expense(expenses):
    """
    Core accumulator pattern:
        total = 0          ← Initialized OUTSIDE the loop (State/Memory)
        total += expense   ← State(new) = State(old) + Input

    This is the heartbeat of every financial ledger.
    """
    print("\n" + "─" * 50)
    print("  ➕  ADD NEW EXPENSE")
    print("─" * 50)

    amount = get_valid_amount()
    if amount == SENTINEL:
        return False   # Signal to caller: user wants to stop

    category    = get_category()
    description = get_description()

    # Build expense record — like a row in a database table
    record = {
        "id"         : len(expenses) + 1,
        "amount"     : round(amount, 2),
        "category"   : category,
        "description": description,
        "date"       : datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    expenses.append(record)    # list.append() → INSERT INTO expenses
    save_expenses(expenses)

    print(f"\n  ✅  Expense of ₹{amount:.2f} added under '{category}'!")
    return True    # Continue the loop


# ── Phase 3: OUTPUT — The Display / View Layer ────────────────

def view_expenses(expenses):
    """Display all recorded expenses — The Read Operation."""
    print("\n" + "═" * 55)
    print("   📋  EXPENSE LEDGER")
    print("═" * 55)

    if not expenses:
        print("  🗂️   No expenses recorded yet.")
        print("═" * 55)
        return

    # Iterate and display — The Read Operation
    for exp in expenses:
        print(f"  [{exp['id']:02d}] {exp['date']}  |  {exp['category']:<12}"
              f"  |  ₹{exp['amount']:>8.2f}  |  {exp['description']}")

    print("─" * 55)
    display_summary(expenses)
    print("═" * 55)

def display_summary(expenses):
    """
    THE ACCUMULATOR PATTERN — The core of this project.
    total = 0  ← OUTSIDE the loop (not inside — that would reset it every time!)
    total += new_expense  ← accumulates each value
    """
    # ── Accumulator initialized OUTSIDE the loop ──────────────
    total        = 0.0    # State initialized to zero (The Anatomy of State)
    highest      = 0.0
    highest_item = ""
    category_totals = {}

    # ── The while True equivalent: iterating through all records ─
    for exp in expenses:
        amount = exp["amount"]

        # Core accumulator: total = total + new_expense
        total += amount                          # ← THE KEY LINE

        # Track highest single expense
        if amount > highest:
            highest      = amount
            highest_item = exp["description"]

        # Category-wise accumulation
        cat = exp["category"]
        category_totals[cat] = category_totals.get(cat, 0) + amount

    # ── Average calculation ────────────────────────────────────
    average = total / len(expenses) if expenses else 0

    print(f"\n   💰  TOTAL SPENT     :  ₹{total:.2f}")
    print(f"   📊  AVERAGE/EXPENSE :  ₹{average:.2f}")
    print(f"   🔺  HIGHEST EXPENSE :  ₹{highest:.2f}  ({highest_item})")
    print(f"\n   📂  CATEGORY BREAKDOWN:")
    for cat, amt in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * int((amt / total) * 20) if total > 0 else ""
        print(f"       {cat:<12}  ₹{amt:>8.2f}  {bar}")

def delete_expense(expenses):
    """Remove an expense record from the ledger."""
    view_expenses(expenses)
    if not expenses:
        return

    try:
        choice = int(input("\n  Enter expense ID to delete : "))
        for i, exp in enumerate(expenses):
            if exp["id"] == choice:
                removed = expenses.pop(i)
                save_expenses(expenses)
                print(f"\n  🗑️   Deleted: ₹{removed['amount']:.2f} — {removed['description']}")
                return
        print("  ⚠️   ID not found.")
    except ValueError:
        print("  ⚠️   Please enter a valid number.")

def quick_add_session(expenses):
    """
    Rapid entry mode using the WHILE TRUE loop (The Continuous Audit).
    Keeps asking for expenses until the sentinel value 'done' is typed.
    This demonstrates the accumulator pattern in real-time.
    """
    print("\n" + "═" * 50)
    print("   ⚡  QUICK-ADD SESSION  (type 'done' to stop)")
    print("═" * 50)
    print("   Format: amount | category number | description")

    # ── THE ACCUMULATOR — initialized OUTSIDE the loop ────────
    session_total = 0.0    # total = 0  (OUTSIDE — this is the correct way)

    count = 0

    # ── THE WHILE TRUE LOOP — The Continuous Audit ────────────
    while True:
        print(f"\n   Running Total: ₹{session_total:.2f}  |  Entries: {count}")
        print("─" * 50)

        amount = get_valid_amount()

        # ── SENTINEL VALUE CHECK — The Kill Switch ─────────────
        if amount == SENTINEL:
            break    # Graceful shutdown — execution halted via sentinel

        category    = get_category()
        description = get_description()

        record = {
            "id"         : len(expenses) + 1,
            "amount"     : round(amount, 2),
            "category"   : category,
            "description": description,
            "date"       : datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        expenses.append(record)

        # ── ACCUMULATOR PATTERN: total += new_expense ──────────
        session_total += amount    # State(new) = State(old) + Input
        count += 1

        print(f"  ✅  Added ₹{amount:.2f}. Session total: ₹{session_total:.2f}")

    save_expenses(expenses)

    # ── OUTPUT: Kill switch triggered — print final total ──────
    print("\n" + "═" * 50)
    print(f"  🏁  SESSION COMPLETE")
    print(f"  📦  Expenses Added  :  {count}")
    print(f"  💰  SESSION TOTAL   :  ₹{session_total:.2f}")
    print("═" * 50)


# ── Main Menu (VIEW Layer — Decoupled from Logic) ─────────────

def show_menu():
    print("\n" + "═" * 50)
    print("    💼  DecodeLabs — Expense Tracker")
    print("═" * 50)
    print("    1.  ➕  Add Single Expense")
    print("    2.  ⚡  Quick-Add Session (Continuous Mode)")
    print("    3.  📋  View All Expenses & Summary")
    print("    4.  🗑️   Delete an Expense")
    print("    5.  🚪  Exit & Show Final Total")
    print("─" * 50)

def main():
    """
    Entry point — if __name__ == '__main__'
    The Gatekeeper of the application.
    """
    print("\n  Welcome to DecodeLabs Expense Tracker! 💼")
    print("  Track your spending. Know your financial truth.\n")

    # Load persisted expenses from disk into memory (Disk → RAM)
    expenses = load_expenses()
    print(f"  📂  Loaded {len(expenses)} existing expense(s) from storage.")

    # ── MAIN LOOP — while True: The Continuous Audit ──────────
    while True:
        show_menu()
        choice = input("    Choose an option (1-5) : ").strip()

        if choice == "1":
            result = add_expense(expenses)
            if not result:
                # User typed 'done' inside add_expense
                break

        elif choice == "2":
            quick_add_session(expenses)

        elif choice == "3":
            view_expenses(expenses)

        elif choice == "4":
            delete_expense(expenses)

        elif choice == "5":
            # ── KILL SWITCH: prints final total before exit ────
            print("\n" + "═" * 50)
            print("  🏁  FINAL REPORT")
            print("═" * 50)
            view_expenses(expenses)
            print("\n  👋  Goodbye! Keep tracking. — DecodeLabs\n")
            break

        else:
            print("\n  ⚠️   Invalid choice. Please enter 1 to 5.")


# ── Gatekeeper Guard ──────────────────────────────────────────
if __name__ == "__main__":
    main()

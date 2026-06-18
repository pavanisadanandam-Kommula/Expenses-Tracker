# expense_tracker.py
"""Expense Tracker Application

A beginner-friendly command-line expense tracker with colorful output, emojis, and persistent storage.

Features:
1. Add a new expense (amount, category, description).
2. View all expenses in a formatted table.
3. Calculate and display total expenses.
4. Show expenses by category.
5. Search expenses by category.
6. Delete an expense.
7. Save expense data to a JSON file automatically.
8. Load saved data when the program starts.
9. Display simple expense statistics.
10. Exit the application.

Author: Pavan (Decode Labs Internship Task 2)
"""

import json
import os
import sys
from pathlib import Path
from typing import List, Dict

# Colorama for colored terminal output
from colorama import init, Fore, Style

# Initialize colorama (works on Windows)
init(autoreset=True)

# File path for storing expenses (JSON)
DATA_FILE = Path(__file__).with_name("expenses.json")

# Type alias for clarity
Expense = Dict[str, any]

# In‑memory list of expenses loaded from the JSON file
expenses: List[Expense] = []

# ---------------------------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------------------------

def load_expenses() -> None:
    """Load expenses from the JSON file into the global ``expenses`` list.

    If the file does not exist or is corrupted, start with an empty list.
    """
    global expenses
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                expenses = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"{Fore.RED}⚠️  Failed to load data ({e}); starting fresh.")
            expenses = []
    else:
        expenses = []


def save_expenses() -> None:
    """Persist the current ``expenses`` list to the JSON file."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(expenses, f, indent=4)
    except IOError as e:
        print(f"{Fore.RED}⚠️  Could not save data ({e}).")


def print_banner() -> None:
    """Print the colorful welcome banner with ASCII art."""
    banner = f"""
{Fore.CYAN}{Style.BRIGHT}  ____                 _                 _               
{Fore.CYAN}{Style.BRIGHT} |  _ \ ___  ___ _   _| | ___   __ _  __| | ___ _ __ ___ 
{Fore.CYAN}{Style.BRIGHT} | |_) / _ \/ __| | | | |/ _ \ / _` |/ _` |/ _ \ '__/ __|
{Fore.CYAN}{Style.BRIGHT} |  __/ (_) \__ \ |_| | | (_) | (_| | (_| |  __/ |  \__ \
{Fore.CYAN}{Style.BRIGHT} |_|   \___/|___/\__,_|_|\___/ \__,_|\__,_|\___|_|  |___/
{Fore.YELLOW}{Style.BRIGHT}               💰 EXPENSE TRACKER APP 💰
{Fore.MAGENTA}{Style.BRIGHT}============================================================
{Style.RESET_ALL}"""
    print(banner)


def print_menu() -> None:
    """Display the main menu options."""
    menu = f"""
{Fore.GREEN}{Style.BRIGHT}Please choose an option:{Style.RESET_ALL}

{Fore.CYAN}1️⃣  Add Expense{Fore.RESET}
{Fore.CYAN}2️⃣  View All Expenses{Fore.RESET}
{Fore.CYAN}3️⃣  Total Expenses{Fore.RESET}
{Fore.CYAN}4️⃣  Category Summary{Fore.RESET}
{Fore.CYAN}5️⃣  Search Expense by Category{Fore.RESET}
{Fore.CYAN}6️⃣  Delete Expense{Fore.RESET}
{Fore.CYAN}7️⃣  Exit{Fore.RESET}
"""
    print(menu)


def get_float(prompt: str) -> float:
    """Prompt the user for a floating‑point number with validation."""
    while True:
        try:
            value = float(input(prompt).strip())
            if value < 0:
                raise ValueError
            return value
        except ValueError:
            print(f"{Fore.RED}❌ Invalid amount. Please enter a positive number.")


def get_nonempty(prompt: str) -> str:
    """Prompt until a non‑empty string is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print(f"{Fore.RED}❌ Input cannot be empty.")

# ---------------------------------------------------------------------------
# Core Features
# ---------------------------------------------------------------------------

def add_expense() -> None:
    """Add a new expense to the list and persist it."""
    amount = get_float("Enter Amount: ")
    category = get_nonempty("Enter Category: ")
    description = get_nonempty("Enter Description: ")
    expense = {
        "amount": amount,
        "category": category.title(),
        "description": description,
    }
    expenses.append(expense)
    save_expenses()
    print(f"{Fore.GREEN}✅ Expense added successfully!\n")


def view_expenses() -> None:
    """Show all expenses in a neat table."""
    if not expenses:
        print(f"{Fore.YELLOW}📂 No expenses recorded yet.\n")
        return
    # Header
    header = f"{Fore.MAGENTA}{'ID':<4} {'Amount':<10} {'Category':<15} {'Description'}{Style.RESET_ALL}"
    print(header)
    print("-" * 50)
    for idx, exp in enumerate(expenses, start=1):
        print(
            f"{Fore.BLUE}{idx:<4}{Fore.CYAN}{exp['amount']:<10.2f}{Fore.YELLOW}{exp['category']:<15}{Fore.WHITE}{exp['description']}{Style.RESET_ALL}"
        )
    print()


def total_expenses() -> None:
    """Calculate and display the sum of all expense amounts."""
    total = sum(exp["amount"] for exp in expenses)
    print(f"{Fore.GREEN}💰 Total Expenses: {Fore.YELLOW}{total:.2f}\n")


def category_summary() -> None:
    """Display total amount spent per category."""
    if not expenses:
        print(f"{Fore.YELLOW}📂 No expenses to summarise.\n")
        return
    summary: Dict[str, float] = {}
    for exp in expenses:
        cat = exp["category"]
        summary[cat] = summary.get(cat, 0) + exp["amount"]
    print(f"{Fore.CYAN}📊 Expenses by Category:{Style.RESET_ALL}")
    for cat, amt in summary.items():
        print(f"  {Fore.MAGENTA}{cat:<12}{Fore.GREEN}{amt:.2f}")
    print()


def search_by_category() -> None:
    """Show expenses that match a user‑provided category."""
    if not expenses:
        print(f"{Fore.YELLOW}📂 No expenses to search.\n")
        return
    query = get_nonempty("Enter Category to search: ").title()
    matches = [exp for exp in expenses if exp["category"] == query]
    if not matches:
        print(f"{Fore.RED}❌ No expenses found for category '{query}'.\n")
        return
    print(f"{Fore.CYAN}🔎 Expenses for category '{query}':{Style.RESET_ALL}")
    for idx, exp in enumerate(matches, start=1):
        print(f"  {Fore.BLUE}{idx}. {Fore.YELLOW}{exp['amount']:.2f}{Fore.WHITE} – {exp['description']}")
    print()


def delete_expense() -> None:
    """Delete an expense by its displayed ID."""
    if not expenses:
        print(f"{Fore.YELLOW}📂 No expenses to delete.\n")
        return
    view_expenses()
    while True:
        try:
            idx = int(input("Enter the ID of the expense to delete: ").strip())
            if 1 <= idx <= len(expenses):
                removed = expenses.pop(idx - 1)
                save_expenses()
                print(f"{Fore.GREEN}🗑️  Deleted expense: {removed['description']} ({removed['amount']:.2f})\n")
                break
            else:
                raise ValueError
        except ValueError:
            print(f"{Fore.RED}❌ Invalid ID. Please enter a number between 1 and {len(expenses)}.")

# ---------------------------------------------------------------------------
# Main Loop
# ---------------------------------------------------------------------------

def main() -> None:
    load_expenses()
    while True:
        print_banner()
        print_menu()
        choice = input("Enter your choice (1-7): ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            total_expenses()
        elif choice == "4":
            category_summary()
        elif choice == "5":
            search_by_category()
        elif choice == "6":
            delete_expense()
        elif choice == "7":
            print(f"{Fore.CYAN}👋 Goodbye! Happy budgeting!{Style.RESET_ALL}")
            sys.exit(0)
        else:
            print(f"{Fore.RED}❌ Invalid option. Please choose a number between 1 and 7.\n")
        input(f"{Fore.LIGHTBLACK_EX}Press Enter to continue...{Style.RESET_ALL}")

if __name__ == "__main__":
    main()

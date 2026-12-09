from datetime import date

from manager import ExpenseManager

manager = ExpenseManager()


def show_menu():
    print("\n=== Smart Expense Manager ===")
    print(" 1. Add expense")
    print(" 2. Show all expenses + total")
    print(" 3. Delete an expense")
    print(" 4. Edit an expense")
    print(" 5. Search expenses")
    print(" 6. Top 3 biggest expenses")
    print(" 7. Last 2 expenses")
    print(" 8. Category-wise total")
    print(" 9. Monthly summary")
    print("10. Set category budget")
    print("11. Budget status")
    print("12. Analysis charts (pandas + seaborn)")
    print("13. Exit")


def show_list(items):
    if len(items) == 0:
        print("Nothing to show.")
        return
    for i, e in enumerate(items, start=1):
        print(f"{i}. {e}")


def pick(message):
    """List dikhakar user se number leta hai; index return karta hai."""
    show_list(manager.expenses)
    try:
        number = int(input(message))
        if 1 <= number <= len(manager.expenses):
            return number - 1
    except ValueError:
        pass
    print("Invalid number.")
    return None


def add_expense():
    item = input("Item: ")
    category = input("Category (Enter = auto-detect): ")
    amount = input("Amount: ")
    when = input("Date YYYY-MM-DD (Enter = today): ")
    try:
        e = manager.add(item, category, amount, when)
    except ValueError as err:
        print("Could not add:", err)
        return
    print(f"Added: {e}")
    for message in manager.warnings(e):
        print(message)


def show_total():
    show_list(manager.expenses)
    if manager.expenses:
        print(f"\nTotal spent: ${manager.total():,.0f}")
        print(f"Balance: ${manager.balance():,.0f}")


def delete_expense():
    if not manager.expenses:
        print("No expenses yet.")
        return
    index = pick("Number to delete: ")
    if index is not None:
        print("Deleted:", manager.delete(index))


def edit_expense():
    if not manager.expenses:
        print("No expenses yet.")
        return
    index = pick("Number to edit: ")
    if index is None:
        return
    print("Press Enter to keep the old value.")
    try:
        e = manager.edit(index, input("Item: "), input("Category: "),
                         input("Amount: "), input("Date: "))
    except ValueError as err:
        print("Could not edit:", err)
        return
    print("Updated:", e)


def search():
    found = manager.search(input("Search word: "))
    show_list(found)
    if found:
        print(f"Total of results: ${manager.total(found):,.0f}")


def category_totals():
    totals = manager.category_totals()
    grand = sum(totals.values())
    for cat, amt in totals.items():
        print(f"{cat:<15} ${amt:>9,.0f}  {amt / grand * 100:>3.0f}%")


def monthly_summary():
    month = input("Month YYYY-MM (Enter = this month): ") or str(date.today())[:7]
    items = manager.month_expenses(month)
    if not items:
        print("No expenses in", month)
        return
    biggest = max(items, key=lambda e: e.amount)
    print(f"{month}: {len(items)} expenses, total ${manager.total(items):,.0f}")
    print(f"Biggest: {biggest}")


def set_budget():
    category = input("Category: ")
    try:
        manager.set_budget(category, input("Monthly budget: "))
        print("Budget saved.")
    except ValueError:
        print("Invalid amount.")


def budget_status():
    budgets = manager.settings["budgets"]
    if not budgets:
        print("No budgets yet. Use option 10.")
        return
    month = str(date.today())[:7]
    for cat, limit in budgets.items():
        used = manager.category_spent(cat, month)
        bar = "#" * min(int(used / limit * 10), 10)
        print(f"{cat:<14} ${used:>8,.0f} / ${limit:<8,.0f} [{bar:<10}] {'OVER!' if used > limit else 'ok'}")


def run_analysis():
    import analysis
    analysis.run()


# ---------- pehli baar setup ----------
if manager.settings["name"] == "":
    manager.settings["name"] = input("Enter your name: ")
    try:
        manager.settings["income"] = float(input("Monthly income: "))
    except ValueError:
        manager.settings["income"] = 0
    manager.save()

print(f"\nWelcome {manager.settings['name']}!")

actions = {
    "1": add_expense, "2": show_total, "3": delete_expense, "4": edit_expense,
    "5": search, "6": lambda: show_list(manager.top(3)),
    "7": lambda: show_list(manager.last(2)), "8": category_totals,
    "9": monthly_summary, "10": set_budget, "11": budget_status, "12": run_analysis,
}

choice = ""
while choice != "13":
    show_menu()
    choice = input("Choose (1-13): ").strip()
    if choice in actions:
        actions[choice]()
    elif choice == "13":
        print(f"Bye {manager.settings['name']}! Balance: ${manager.balance():,.0f}")
    else:
        print("Invalid option, try again.")
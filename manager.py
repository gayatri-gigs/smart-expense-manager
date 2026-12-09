import csv
import json
import os

from expense import Expense

DATA_DIR = "data"
CSV_FILE = os.path.join(DATA_DIR, "expenses.csv")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
FIELDS = ["date", "item", "category", "amount"]


class ExpenseManager:
    """Saara logic: add, delete, edit, search, totals, budgets, saving."""

    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.expenses = []
        self.settings = {"name": "", "income": 0, "budgets": {}}
        self.load()

    # ----- saving / loading -----
    def load(self):
        if os.path.exists(CSV_FILE):
            with open(CSV_FILE, newline="") as f:
                for row in csv.DictReader(f):
                    self.expenses.append(
                        Expense(row["item"], row["category"], row["amount"], row["date"]))
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE) as f:
                self.settings.update(json.load(f))

    def save(self):
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for e in self.expenses:
                writer.writerow(e.to_dict())
        with open(SETTINGS_FILE, "w") as f:
            json.dump(self.settings, f, indent=2)

    # ----- add / delete / edit / search -----
    def add(self, item, category, amount, when=None):
        e = Expense(item, category, amount, when)
        self.expenses.append(e)
        self.save()
        return e

    def delete(self, index):
        removed = self.expenses.pop(index)
        self.save()
        return removed

    def edit(self, index, item="", category="", amount="", when=""):
        old = self.expenses[index]
        new = Expense(item or old.item, category or old.category,
                      amount or old.amount, when or old.date)
        self.expenses[index] = new
        self.save()
        return new

    def search(self, word):
        word = word.lower()
        return [e for e in self.expenses
                if word in e.item.lower() or word in e.category.lower()]

    # ----- numbers -----
    def total(self, items=None):
        items = self.expenses if items is None else items
        return sum(e.amount for e in items)

    def balance(self):
        return self.settings["income"] - self.total()

    def top(self, n=3):
        return sorted(self.expenses, key=lambda e: e.amount, reverse=True)[:n]

    def last(self, n=2):
        return self.expenses[-n:]

    def category_totals(self):
        totals = {}
        for e in self.expenses:
            totals[e.category] = totals.get(e.category, 0) + e.amount
        return dict(sorted(totals.items(), key=lambda x: x[1], reverse=True))

    def month_expenses(self, month):
        return [e for e in self.expenses if e.date.startswith(month)]

    # ----- budgets -----
    def set_budget(self, category, limit):
        self.settings["budgets"][category.strip().title()] = float(limit)
        self.save()

    def category_spent(self, category, month):
        return sum(e.amount for e in self.month_expenses(month) if e.category == category)

    def warnings(self, expense):
        """Expense add hone ke baad dikhne wale warning messages."""
        messages = []
        income = self.settings["income"]
        if income > 0:
            if self.total() > income:
                messages.append("WARNING: You have exceeded your income!")
            elif self.total() > 0.8 * income:
                messages.append("Pay attention: more than 80% of income used.")
        limit = self.settings["budgets"].get(expense.category)
        if limit:
            used = self.category_spent(expense.category, expense.date[:7])
            if used > limit:
                messages.append(f"WARNING: {expense.category} budget crossed! ${used:,.0f} / ${limit:,.0f}")
            elif used > 0.8 * limit:
                messages.append(f"Heads up: {expense.category} is at {used / limit * 100:.0f}% of budget.")
        return messages
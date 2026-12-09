from datetime import date

# words -> category (apne words yahan add kar sakte ho)
KEYWORDS = {
    "Food": ["zomato", "swiggy", "lunch", "dinner", "pizza", "coffee", "tea", "snack", "burger"],
    "Transport": ["uber", "ola", "petrol", "bus", "metro", "auto", "fuel", "rapido"],
    "Shopping": ["amazon", "flipkart", "clothes", "shoes", "mall"],
    "Bills": ["rent", "wifi", "electricity", "recharge", "bill"],
    "Health": ["doctor", "medicine", "gym", "hospital"],
    "Entertainment": ["movie", "netflix", "spotify", "game"],
}


def detect_category(item):
    """Item ke naam se category guess karta hai."""
    words = item.lower().split()
    for category, keys in KEYWORDS.items():
        for word in words:
            if word in keys:
                return category
    return "Other"


class Expense:
    """Ek expense: date, item, category, amount."""

    def __init__(self, item, category, amount, when=None):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be more than 0.")
        if when:
            date.fromisoformat(when)          # date galat ho to error deta hai
        category = category.strip()

        self.item = item.strip()
        self.category = category.title() if category else detect_category(item)
        self.amount = amount
        self.date = when or str(date.today())

    def to_dict(self):
        return {"date": self.date, "item": self.item,
                "category": self.category, "amount": self.amount}

    def __str__(self):
        return f"{self.date} | {self.item} | {self.category} | ${self.amount:,.0f}"
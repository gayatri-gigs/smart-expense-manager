import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

CSV_FILE = os.path.join("data", "expenses.csv")
REPORT_FILE = os.path.join("data", "analysis_report.png")


def run():
    if not os.path.exists(CSV_FILE):
        print("No data yet. Add expenses first.")
        return
    df = pd.read_csv(CSV_FILE)
    if len(df) < 5:
        print("Add at least 5 expenses to see the analysis.")
        return

    # ---- cleaning ----
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["weekday"] = df["date"].dt.day_name()
    df = df.dropna().drop_duplicates()

    # ---- numbers ----
    print("\n--- Basic statistics ---")
    print(df["amount"].describe().round(2))
    print("\n--- Category-wise total ---")
    print(df.groupby("category")["amount"].sum().sort_values(ascending=False))
    print("\n--- Monthly total ---")
    print(df.groupby("month")["amount"].sum())

    q1, q3 = np.percentile(df["amount"], [25, 75])      # outliers (IQR rule)
    limit = q3 + 1.5 * (q3 - q1)
    big = df[df["amount"] > limit]
    print(f"\n--- Unusually big expenses (above {limit:.0f}) ---")
    print(big[["date", "item", "category", "amount"]].to_string(index=False))

    # ---- charts ----
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle("Smart Expense Manager - Analysis", fontsize=16)

    cat_total = df.groupby("category")["amount"].sum().reset_index()
    sns.barplot(data=cat_total, x="category", y="amount", ax=axes[0, 0])
    axes[0, 0].set_title("Total by category")
    axes[0, 0].tick_params(axis="x", rotation=30)

    monthly = df.groupby("month")["amount"].sum().reset_index()
    sns.lineplot(data=monthly, x="month", y="amount", marker="o", ax=axes[0, 1])
    axes[0, 1].set_title("Monthly trend")

    sns.histplot(df["amount"], bins=20, kde=True, ax=axes[0, 2])
    axes[0, 2].set_title("Distribution of amounts")

    sns.boxplot(data=df, x="category", y="amount", ax=axes[1, 0])
    axes[1, 0].set_title("Amount range per category")
    axes[1, 0].tick_params(axis="x", rotation=30)

    pivot = df.pivot_table(index="category", columns="month", values="amount",
                           aggfunc="sum", fill_value=0)
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu", ax=axes[1, 1])
    axes[1, 1].set_title("Category vs month")

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    sns.barplot(data=df, x="weekday", y="amount", order=order, estimator=np.sum,
                errorbar=None, ax=axes[1, 2])
    axes[1, 2].set_title("Spending by weekday")
    axes[1, 2].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(REPORT_FILE, dpi=150)
    print(f"\nChart saved: {REPORT_FILE}")
    plt.show()


if __name__ == "__main__":
    run()
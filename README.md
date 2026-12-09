# Smart Expense Manager

Python expense tracker with a command-line menu and data analysis report.

## Features
- Add, edit, delete and search expenses
- Auto-detects category from the item name
- Category totals and monthly summaries
- Category budgets with warnings at 80% and when crossed
- Data analysis with pandas, NumPy, Matplotlib and Seaborn

## Files
- main.py: menu and user input
- manager.py: ExpenseManager class with all the logic
- expense.py: Expense class and category detection
- analysis.py: charts and statistics

## How to run
pip install -r requirements.txt
python main.py

## Analysis report
![Analysis]
(screenshots/analysis_report.png)
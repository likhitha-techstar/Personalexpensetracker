from app.database import SessionLocal
from app.models.expense import Expense, ExpenseType
from datetime import date

db = SessionLocal()

expenses = [
    # June 2026
    Expense(user_id=1, category_id=7, title="Monthly Salary", amount=20000, type=ExpenseType.income, date=date(2026,6,1)),
    Expense(user_id=1, category_id=1, title="Grocery Shopping", amount=2500, type=ExpenseType.expense, date=date(2026,6,3)),
    Expense(user_id=1, category_id=2, title="Uber Rides", amount=800, type=ExpenseType.expense, date=date(2026,6,5)),
    Expense(user_id=1, category_id=3, title="Online Shopping", amount=1500, type=ExpenseType.expense, date=date(2026,6,7)),
    Expense(user_id=1, category_id=6, title="Electricity Bill", amount=1200, type=ExpenseType.expense, date=date(2026,6,10)),
    Expense(user_id=1, category_id=5, title="Pharmacy", amount=600, type=ExpenseType.expense, date=date(2026,6,12)),
    Expense(user_id=1, category_id=4, title="Netflix & Spotify", amount=500, type=ExpenseType.expense, date=date(2026,6,15)),
    # May 2026
    Expense(user_id=1, category_id=7, title="Monthly Salary", amount=20000, type=ExpenseType.income, date=date(2026,5,1)),
    Expense(user_id=1, category_id=1, title="Grocery Shopping", amount=2300, type=ExpenseType.expense, date=date(2026,5,3)),
    Expense(user_id=1, category_id=2, title="Bus Pass", amount=500, type=ExpenseType.expense, date=date(2026,5,5)),
    Expense(user_id=1, category_id=6, title="Water Bill", amount=400, type=ExpenseType.expense, date=date(2026,5,8)),
    Expense(user_id=1, category_id=5, title="Doctor Visit", amount=800, type=ExpenseType.expense, date=date(2026,5,15)),
]

for e in expenses:
    db.add(e)
db.commit()
print(f"Added {len(expenses)} expenses!")
db.close()
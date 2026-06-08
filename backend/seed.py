# backend/seed.py
import sys, os, random
sys.path.insert(0, os.path.dirname(__file__))
from app.database import SessionLocal, engine, Base
from app.models import User, Category, Expense, Budget
from app.auth import hash_password
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ── Clean up existing demo user ────────────────────────────────
existing = db.query(User).filter_by(email='demo@example.com').first()
if existing:
    db.delete(existing)
    db.commit()

# ── Demo User ──────────────────────────────────────────────────
user = User(
    name='Rahul Sharma',
    email='demo@example.com',
    password=hash_password('demo1234')
)
db.add(user); db.commit(); db.refresh(user)

# ── Categories ─────────────────────────────────────────────────
cats_data = [
    ('Food & Dining',  '#f59e0b', 'utensils'),
    ('Transport',      '#3b82f6', 'car'),
    ('Shopping',       '#ec4899', 'shopping-bag'),
    ('Entertainment',  '#8b5cf6', 'film'),
    ('Health',         '#10b981', 'heart'),
    ('Utilities',      '#6b7280', 'zap'),
    ('Salary',         '#22c55e', 'briefcase'),
    ('Freelance',      '#06b6d4', 'code'),
    ('Education',      '#f97316', 'book'),
    ('Other',          '#64748b', 'tag'),
]
cats = {}
for name, color, icon in cats_data:
    c = Category(user_id=user.id, name=name, color=color, icon=icon)
    db.add(c); db.commit(); db.refresh(c)
    cats[name] = c

# ── Helper ─────────────────────────────────────────────────────
def month_start(months_ago):
    today = date.today()
    return (today.replace(day=1) - relativedelta(months=months_ago))

# ── Salary progression: ₹20,000 → ₹1,00,000 over 6 months ────
# Month 5 (oldest) = 20k, Month 0 (current) = ~1L
salary_by_month = {
    5: 20000,
    4: 35000,
    3: 50000,
    2: 65000,
    1: 82000,
    0: 100000,
}

# ── Seed 6 months of data ──────────────────────────────────────
for offset in range(5, -1, -1):
    ms = month_start(offset)
    salary = salary_by_month[offset]

    # ---- Income entries ----
    incomes = [
        (1,  f'Monthly Salary - {ms.strftime("%b %Y")}', salary,         'Salary'),
        (15, 'Freelance Project Payment',                 random.randint(5000, 15000), 'Freelance'),
    ]
    # Add bonus in high-salary months
    if salary >= 65000:
        incomes.append((20, 'Performance Bonus', random.randint(3000, 8000), 'Salary'))

    for day, title, amt, cat in incomes:
        db.add(Expense(
            user_id=user.id,
            category_id=cats[cat].id,
            title=title,
            amount=amt,
            type='income',
            date=ms.replace(day=day)
        ))

    # ---- Expense entries (scale with salary) ----
    expense_scale = salary / 100000   # 0.2 → 1.0

    expenses = [
        # day, title, base_amount, variance, category
        (2,  'Grocery Shopping',           int(2500 * expense_scale), 300,  'Food & Dining'),
        (4,  'Electricity & Water Bill',   int(1500 * expense_scale), 200,  'Utilities'),
        (5,  'Uber / Ola Rides',           int(800  * expense_scale), 100,  'Transport'),
        (7,  'Restaurant Dinner',          int(1200 * expense_scale), 200,  'Food & Dining'),
        (9,  'Mobile Recharge',            int(399  * expense_scale), 0,    'Utilities'),
        (10, 'Online Shopping (Amazon)',   int(3000 * expense_scale), 500,  'Shopping'),
        (11, 'Monthly Bus / Metro Pass',   int(500  * expense_scale), 50,   'Transport'),
        (12, 'Zomato / Swiggy Order',      int(600  * expense_scale), 100,  'Food & Dining'),
        (14, 'Netflix + Hotstar',          int(649  * expense_scale), 0,    'Entertainment'),
        (16, 'Gym Membership',             int(1000 * expense_scale), 100,  'Health'),
        (18, 'Pharmacy / Medicine',        int(400  * expense_scale), 100,  'Health'),
        (19, 'Petrol / Fuel',              int(1200 * expense_scale), 200,  'Transport'),
        (21, 'Weekend Movie + Snacks',     int(800  * expense_scale), 150,  'Entertainment'),
        (23, 'Clothes / Accessories',      int(2000 * expense_scale), 500,  'Shopping'),
        (25, 'Internet Broadband Bill',    int(699  * expense_scale), 0,    'Utilities'),
        (26, 'Eating Out (Lunch)',         int(500  * expense_scale), 100,  'Food & Dining'),
        (28, 'Miscellaneous',              int(800  * expense_scale), 200,  'Other'),
    ]

    # Add education expense in early (low salary) months — shows upskilling
    if salary <= 50000:
        expenses.append((13, 'Online Course / Udemy', int(1500 * expense_scale), 200, 'Education'))

    # Add higher lifestyle expenses in higher salary months
    if salary >= 65000:
        expenses.append((8,  'Weekend Trip / Travel',  int(4000 * expense_scale), 1000, 'Entertainment'))
        expenses.append((22, 'Electronics / Gadget',   int(3500 * expense_scale), 500,  'Shopping'))

    for day, title, base_amt, variance, cat in expenses:
        amt = max(100, base_amt + random.randint(-variance, variance))
        db.add(Expense(
            user_id=user.id,
            category_id=cats[cat].id,
            title=title,
            amount=amt,
            type='expense',
            date=ms.replace(day=min(day, 28))
        ))

db.commit()

# ── Budgets for current month (proportional to current salary) ──
budgets = [
    ('Food & Dining',  12000),
    ('Transport',       5000),
    ('Shopping',        8000),
    ('Entertainment',   5000),
    ('Health',          3000),
    ('Utilities',       3500),
    ('Education',       2000),
]
today = date.today()
for cat_name, amt in budgets:
    db.add(Budget(
        user_id=user.id,
        category_id=cats[cat_name].id,
        amount=amt,
        month=today.month,
        year=today.year
    ))
db.commit()
db.close()

print(" Seed complete!")
print("   Login  : demo@example.com")
print("   Password: demo1234")
print(f"   Salary range: ₹20,000 (5 months ago) → ₹1,00,000 (current month)")
print(f"   Data   : 6 months of income + expenses with realistic progression")
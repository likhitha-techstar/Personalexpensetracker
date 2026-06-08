# app/models/__init__.py
# Import all models here so Alembic / create_all() can discover them
from app.models.user     import User
from app.models.category import Category
from app.models.expense  import Expense, ExpenseType
from app.models.budget   import Budget
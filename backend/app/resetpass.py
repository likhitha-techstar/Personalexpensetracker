from app.database import SessionLocal
from app.models.user import User
from app.auth import hash_password

db = SessionLocal()
user = db.query(User).filter(User.email == "demo@example.com").first()
user.password = hash_password("Demo@123")
db.commit()
print("Password reset successfully!")
print(f"Email: {user.email}")
print(f"Password: Demo@123")
db.close()
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.api.database import Base, engine, SessionLocal
from src.helpdesk.api.user_model import User
from src.helpdesk.api.security import hash_password


Base.metadata.create_all(bind=engine)

db = SessionLocal()


def create_user(employee_id, full_name, password, role):

    existing = db.query(User).filter(
        User.employee_id == employee_id
    ).first()

    if existing:
        print(f"{employee_id} already exists.")
        return

    user = User(
        employee_id=employee_id,
        full_name=full_name,
        password_hash=hash_password(password),
        role=role
    )

    db.add(user)
    db.commit()

    print(f"Created {role}: {employee_id}")


try:

    create_user(
        "EMP001",
        "Test Employee",
        "Employee@123",
        "employee"
    )

    create_user(
        "ADMIN001",
        "Test Administrator",
        "Admin@123",
        "admin"
    )

finally:
    db.close()
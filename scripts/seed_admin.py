"""Seed admin user for initial setup."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bcrypt
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.user import Role, User


def seed_admin():
    """Create admin user if not exists."""
    db = SessionLocal()
    try:
        admin = db.execute(select(User).where(User.email == "admin@example.com")).scalar_one_or_none()
        if admin:
            print("Admin user already exists.")
            print("Email: admin@example.com")
            print("Use the password you set previously, or reset via DB.")
            return

        role = db.execute(select(Role).where(Role.name == "admin")).scalar_one_or_none()
        if not role:
            role = Role(name="admin")
            db.add(role)
            db.flush()

        user = User(
            email="admin@example.com",
            hashed_password=bcrypt.hashpw(b"Admin123!", bcrypt.gensalt()).decode(),
            full_name="Gym Admin",
            phone=None,
            role_id=role.id,
        )
        db.add(user)
        db.commit()
        print("Admin user created successfully.")
        print("")
        print("Credentials:")
        print("  Email:    admin@example.com")
        print("  Password: Admin123!")
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()

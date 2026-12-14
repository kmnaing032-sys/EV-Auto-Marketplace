"""Secure interactive CLI script to create an ADMIN user."""

import asyncio
import getpass
import os
import re
import sys

from app.core.security import hash_password
from app.crud.user import create_user, get_user_by_email, get_user_by_phone
from app.database.database import AsyncSessionLocal, engine
from app.models.user import UserRole


def _validate_password_strength(password: str) -> str | None:
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least one digit."
    if not re.search(r"[^A-Za-z0-9]", password):
        return "Password must contain at least one special character."
    return None


async def main() -> None:
    env_email = os.environ.get("ADMIN_EMAIL", "").strip()
    env_password = os.environ.get("ADMIN_PASSWORD", "").strip()

    if env_email and env_password:
        full_name = os.environ.get("ADMIN_FULL_NAME", "System Administrator").strip()
        email = env_email
        phone = os.environ.get("ADMIN_PHONE", "+1000000000").strip()
        password = env_password
    else:
        full_name = input("Admin Full Name: ").strip()
        if len(full_name) < 2:
            print("ERROR: Full name must be at least 2 characters.")
            sys.exit(1)

        email = input("Admin Email: ").strip().lower()
        if "@" not in email:
            print("ERROR: Invalid email address.")
            sys.exit(1)

        phone = input("Admin Phone (e.g. +1555000000): ").strip()
        if not re.fullmatch(r"^\+?[0-9\-\s]{7,20}$", phone):
            print("ERROR: Invalid phone number format.")
            sys.exit(1)

        password = getpass.getpass("Admin Password (hidden): ")
        confirm = getpass.getpass("Confirm Password (hidden): ")
        if password != confirm:
            print("ERROR: Passwords do not match.")
            sys.exit(1)

    pwd_err = _validate_password_strength(password)
    if pwd_err:
        print(f"ERROR: {pwd_err}")
        sys.exit(1)

    async with AsyncSessionLocal() as db:
        if await get_user_by_email(db, email):
            print(f"ERROR: An account with email '{email}' already exists.")
            sys.exit(1)

        if await get_user_by_phone(db, phone):
            print(f"ERROR: An account with phone '{phone}' already exists.")
            sys.exit(1)

        admin = await create_user(
            db,
            full_name=full_name,
            email=email,
            phone=phone,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
        )
        admin.is_verified = True
        await db.commit()
        print(f"Created initial admin user: {admin.email} (id={admin.id}, role={admin.role.value})")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

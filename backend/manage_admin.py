"""CLI utility to list, create, promote, or demote Yukti Platform Administrators.

Usage examples (from backend/ with virtualenv activated):
  python manage_admin.py list
  python manage_admin.py promote you@company.com
  python manage_admin.py demote other@company.com
  python manage_admin.py create admin@company.com --name "Platform Admin" --password "StrongPassword123!"
"""
import argparse
import sys

from api.auth import password_context
from core.database import SessionLocal, ensure_schema
from core.database_models import User


def cmd_list() -> int:
    db = SessionLocal()
    try:
        users = db.query(User).order_by(User.id.asc()).all()
        if not users:
            print("No users found in database.")
            return 0
        print(f"{'ID':<5} {'ROLE':<10} {'ACTIVE':<8} {'EMAIL':<34} NAME")
        print("-" * 78)
        for u in users:
            role = u.role or ("admin" if u.is_admin else "owner")
            active = "yes" if getattr(u, "is_active", True) else "no"
            print(f"{u.id:<5} {role:<10} {active:<8} {u.email:<34} {u.name}")
        return 0
    finally:
        db.close()


def cmd_promote(email: str) -> int:
    target_email = email.strip().lower()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == target_email).first()
        if not user:
            print(f"Error: No account found for '{target_email}'. Register first or use 'create'.", file=sys.stderr)
            return 1
        user.role = "admin"
        user.is_admin = True
        user.is_active = True
        user.workspace_owner_id = None
        db.commit()
        print(f"Success: Promoted {user.email} (id={user.id}) to Platform Admin.")
        return 0
    finally:
        db.close()


def cmd_demote(email: str) -> int:
    target_email = email.strip().lower()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == target_email).first()
        if not user:
            print(f"Error: No account found for '{target_email}'.", file=sys.stderr)
            return 1
        admin_count = db.query(User).filter((User.role == "admin") | (User.is_admin == True)).count()
        if (user.role == "admin" or user.is_admin) and admin_count <= 1:
            print("Error: Cannot demote the last remaining Platform Admin.", file=sys.stderr)
            return 1
        user.role = "owner"
        user.is_admin = False
        db.commit()
        print(f"Success: Demoted {user.email} (id={user.id}) to Workspace Owner.")
        return 0
    finally:
        db.close()


def cmd_create(email: str, name: str, password: str) -> int:
    target_email = email.strip().lower()
    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.", file=sys.stderr)
        return 1
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == target_email).first()
        if existing:
            existing.role = "admin"
            existing.is_admin = True
            existing.is_active = True
            existing.hashed_password = password_context.hash(password)
            if name:
                existing.name = name.strip()
            db.commit()
            print(f"Success: Updated existing user {existing.email} (id={existing.id}) as Platform Admin.")
            return 0

        user = User(
            email=target_email,
            name=(name or "Administrator").strip(),
            hashed_password=password_context.hash(password),
            auth_provider="local",
            is_admin=True,
            is_active=True,
            role="admin",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Success: Created Platform Admin {user.email} (id={user.id}).")
        return 0
    finally:
        db.close()


def main() -> int:
    ensure_schema()
    parser = argparse.ArgumentParser(description="Manage Yukti Platform Admin accounts")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List all users and their current roles")

    p_prom = sub.add_parser("promote", help="Promote an existing account to Platform Admin")
    p_prom.add_argument("email", help="Account email address")

    p_dem = sub.add_parser("demote", help="Demote an Admin account back to Workspace Owner")
    p_dem.add_argument("email", help="Account email address")

    p_create = sub.add_parser("create", help="Create (or update) a Platform Admin account")
    p_create.add_argument("email", help="Admin email address")
    p_create.add_argument("--name", default="Platform Admin", help="Display name")
    p_create.add_argument("--password", required=True, help="Password (min. 8 characters)")

    args = parser.parse_args()
    if args.command == "list":
        return cmd_list()
    if args.command == "promote":
        return cmd_promote(args.email)
    if args.command == "demote":
        return cmd_demote(args.email)
    if args.command == "create":
        return cmd_create(args.email, args.name, args.password)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Command-line tasks.

    python -m app.cli create-admin --name "Admin" --email admin@example.com --password "..."
    python -m app.cli seed-demo        # adds a handful of sample upcoming events
"""
import argparse

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings
from app.database import Base, build_engine, build_session_factory
from app.models import Role, User
from app.services.auth_service import AuthService


def create_admin(session_factory: sessionmaker[Session], name: str, email: str, password: str) -> User:
    """Create an admin account, or promote the existing account with that email."""
    email = email.strip().lower()
    with session_factory() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is not None:
            existing.role = Role.ADMIN
            db.commit()
            return existing
        return AuthService(db).register(name, email, password, role=Role.ADMIN)


def _session_factory() -> sessionmaker[Session]:
    engine = build_engine(Settings().database_url)
    Base.metadata.create_all(engine)
    return build_session_factory(engine)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)

    admin = commands.add_parser("create-admin", help="create or promote an admin user")
    admin.add_argument("--name", default="Admin")
    admin.add_argument("--email", required=True)
    admin.add_argument("--password", required=True)

    args = parser.parse_args()
    if args.command == "create-admin":
        user = create_admin(_session_factory(), args.name, args.email, args.password)
        print(f"Admin ready: {user.email}")


if __name__ == "__main__":
    main()

"""Command-line tasks.

    python -m app.cli create-admin --name "Admin" --email admin@example.com --password "..."
    python -m app.cli seed-demo        # adds a handful of sample upcoming events
"""
import argparse
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings
from app.database import Base, build_engine, build_session_factory
from app.models import Category, Event, Role, User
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


DEMO_EVENTS = [
    # (code, name, venue, category, days from now, hour (UTC), price, seats, description)
    ("SUNBURN-27", "Sunburn Arena Live", "Mahalaxmi Racecourse, Mumbai", Category.CONCERT, 9, 14, "2499", 400,
     "Headline electronic set with a full light show."),
    ("JAZZ-BLR", "Jazz by the Lake", "Ulsoor Amphitheatre, Bengaluru", Category.CONCERT, 16, 13, "899", 120,
     "An evening of standards and new compositions."),
    ("PYCON-IN", "PyCon India", "NIMHANS Convention Centre, Bengaluru", Category.CONFERENCE, 30, 4, "3500", 600,
     "Talks, workshops and sprints for the Python community."),
    ("DEVSUMMIT", "Frontend DevSummit", "HICC, Hyderabad", Category.CONFERENCE, 45, 4, "1999", 250,
     "React, performance and design systems."),
    ("IPL-FINAL", "T20 League Final", "Wankhede Stadium, Mumbai", Category.SPORTS, 21, 14, "1500", 3,
     "Almost sold out - only a few seats left."),
    ("ISL-DERBY", "Football Derby Night", "Salt Lake Stadium, Kolkata", Category.SPORTS, 12, 13, "650", 800,
     "The biggest rivalry of the season."),
    ("HAMLET-26", "Hamlet", "Prithvi Theatre, Mumbai", Category.THEATRE, 7, 13, "750", 0,
     "A modern staging of the classic. Sold out - an admin can add seats."),
    ("COMEDY-NT", "Stand-up Comedy Night", "The Habitat, Mumbai", Category.OTHER, 4, 15, "499", 80,
     "Five comics, one mic."),
]


def seed_demo_events(session_factory: sessionmaker[Session]) -> int:
    """Insert the demo events whose codes are not present yet; return how many were added."""
    today = datetime.now(timezone.utc).date()
    added = 0
    with session_factory() as db:
        existing = set(db.scalars(select(Event.event_code)))
        for code, name, venue, category, days, hour, price, seats, description in DEMO_EVENTS:
            if code in existing:
                continue
            starts_at = datetime.combine(today + timedelta(days=days), time(hour), tzinfo=timezone.utc)
            db.add(Event(event_code=code, name=name, venue=venue, category=category, description=description,
                         starts_at=starts_at, ticket_price=Decimal(price), seats_available=seats))
            added += 1
        db.commit()
    return added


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

    commands.add_parser("seed-demo", help="add sample upcoming events")

    args = parser.parse_args()
    if args.command == "create-admin":
        user = create_admin(_session_factory(), args.name, args.email, args.password)
        print(f"Admin ready: {user.email}")
    elif args.command == "seed-demo":
        print(f"Added {seed_demo_events(_session_factory())} demo events")


if __name__ == "__main__":
    main()

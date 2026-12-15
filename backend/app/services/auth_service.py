"""Use cases for registering and authenticating users."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import AuthenticationError, ConflictError
from app.models import Role, User
from app.security import hash_password, verify_password

DUPLICATE_EMAIL = "An account with this email already exists"
INVALID_CREDENTIALS = "Invalid email or password"


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, name: str, email: str, password: str, role: Role = Role.USER) -> User:
        if self._find_by_email(email) is not None:
            raise ConflictError(DUPLICATE_EMAIL)

        user = User(name=name, email=email, password_hash=hash_password(password), role=role)
        self.db.add(user)
        try:
            self.db.commit()
        except IntegrityError:  # lost a race with a concurrent registration
            self.db.rollback()
            raise ConflictError(DUPLICATE_EMAIL)
        self.db.refresh(user)
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self._find_by_email(email)
        # Same message for "no such user" and "wrong password" so the API
        # does not reveal which emails are registered.
        if user is None or not verify_password(password, user.password_hash):
            raise AuthenticationError(INVALID_CREDENTIALS)
        return user

    def _find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email.strip().lower()))

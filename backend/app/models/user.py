from datetime import datetime, timezone
from app.extensions import db, bcrypt


class UserRole:
    ADMIN = "admin"
    RESEARCHER = "researcher"
    REVIEWER = "reviewer"


class User(db.Model):
    """
    User model supporting three roles:
      - admin      : manage KB, review approvals, view analytics
      - researcher : upload requirements, generate questions
      - reviewer   : approve/reject workflows
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum(UserRole.ADMIN, UserRole.RESEARCHER, UserRole.REVIEWER, name="user_roles"),
        nullable=False,
        default=UserRole.RESEARCHER,
    )
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── Relationships ─────────────────────────────────────────────
    research_sessions = db.relationship(
        "ResearchSession", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    approvals_given = db.relationship(
        "Approval", back_populates="reviewer", lazy="dynamic", foreign_keys="Approval.reviewer_id"
    )

    # ── Password helpers ──────────────────────────────────────────
    def set_password(self, raw_password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, raw_password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<User {self.email} [{self.role}]>"

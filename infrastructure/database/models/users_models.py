import uuid
from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, ForeignKey, JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.database.database import Base


class Users(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        default=uuid.uuid4,
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True)
    username: Mapped[str | None] = mapped_column(String, default=None, nullable=True)
    phone_number: Mapped[int | None] = mapped_column(BigInteger, default=None, nullable=True)
    role: Mapped[str | None] = mapped_column(String, default="user", nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    context: Mapped["UsersContext | None"] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class UsersContext(Base):
    __tablename__ = "users_context"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        default=uuid.uuid4,
        primary_key=True,
    )
    chat_history: Mapped[list | dict | None] = mapped_column(
        JSON,
        default=None,
        nullable=True,
    )
    summary: Mapped[str | None] = mapped_column(Text, default=None, nullable=True)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    user: Mapped["Users"] = relationship(back_populates="context")

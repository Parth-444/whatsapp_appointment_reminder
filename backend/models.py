"""SQLAlchemy models for the reminder system."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base, engine


class Appointment(Base):
    """Represents a scheduled appointment."""

    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False)
    appointment_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    def __repr__(self) -> str:
        return (
            "Appointment("
            f"id={self.id!r}, "
            f"name={self.name!r}, "
            f"phone_number={self.phone_number!r}, "
            f"appointment_date={self.appointment_date!r}"
            ")"
        )


def create_tables() -> None:
    """Create all tables defined in this module."""

    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Created appointments table successfully.")

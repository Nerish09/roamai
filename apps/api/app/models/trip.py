from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    destination: Mapped[str] = mapped_column(String(100))
    days: Mapped[int] = mapped_column(Integer)
    budget_usd: Mapped[float] = mapped_column(Float)
    travelers: Mapped[int] = mapped_column(Integer)
    interests: Mapped[list[str]] = mapped_column(JSON)
    pace: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    stops: Mapped[list["Stop"]] = relationship(
        back_populates="trip",
        cascade="all, delete-orphan",
        order_by="(Stop.day, Stop.position)",
    )


class Stop(Base):
    __tablename__ = "stops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id"))
    day: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))
    lat: Mapped[float] = mapped_column(Float)
    lon: Mapped[float] = mapped_column(Float)
    est_cost_usd: Mapped[float] = mapped_column(Float, default=0)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    trip: Mapped[Trip] = relationship(back_populates="stops")

from datetime import datetime

from sqlalchemy import JSON, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PlacesCacheEntry(Base):
    __tablename__ = "places_cache"

    key: Mapped[str] = mapped_column(String(200), primary_key=True)
    places: Mapped[list[dict]] = mapped_column(JSON)
    fetched_at: Mapped[datetime] = mapped_column(DateTime)

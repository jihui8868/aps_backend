from sqlalchemy import Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ScheduleHistory(Base):
    __tablename__ = "schedule_histories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_time: Mapped[str] = mapped_column(String(50))
    stats: Mapped[dict] = mapped_column(JSON)
    schedule: Mapped[list] = mapped_column(JSON)
    order_count: Mapped[int] = mapped_column(Integer)
    late_count: Mapped[int] = mapped_column(Integer)

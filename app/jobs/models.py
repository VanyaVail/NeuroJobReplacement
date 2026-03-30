from app.core.database import Base

from sqlalchemy import DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

import datetime


class AllJobs(Base):
    __tablename__ = "all_jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    response_count: Mapped[int]
    max_chance: Mapped[int] = mapped_column(server_default="0")

    responses: Mapped[list["JobsResponse"]] = relationship(back_populates="job")

class JobsResponse(Base):
    __tablename__ = "jobs_response"

    id: Mapped[int] = mapped_column(primary_key=True)
    response: Mapped[dict] = mapped_column(JSONB,nullable=False)
    job_id: Mapped[int] = mapped_column(ForeignKey("all_jobs.id"))
    create_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())

    job: Mapped["AllJobs"] = relationship(back_populates="responses")
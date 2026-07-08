from sqlalchemy import Column, Integer, String, Float, Date, Numeric, DateTime, func
from sqlalchemy.sql import expression
from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    project_name = Column(String(255), nullable=False, index=True)
    department = Column(String(100), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    budget = Column(Numeric(15, 2), nullable=False)
    spent_amount = Column(Numeric(15, 2), nullable=False, default=0)
    project_status = Column(String(50), nullable=False, index=True)
    team_size = Column(Integer, nullable=False)
    priority = Column(String(20), nullable=False)
    manager = Column(String(100), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

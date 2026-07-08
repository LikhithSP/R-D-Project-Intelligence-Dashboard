from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    project_name: str
    department: str
    start_date: date
    end_date: date
    budget: Decimal = Field(gt=0)
    spent_amount: Decimal = Field(ge=0)
    project_status: str
    team_size: int = Field(gt=0)
    priority: str
    manager: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    project_name: Optional[str] = None
    department: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget: Optional[Decimal] = Field(default=None, gt=0)
    spent_amount: Optional[Decimal] = Field(default=None, ge=0)
    project_status: Optional[str] = None
    team_size: Optional[int] = Field(default=None, gt=0)
    priority: Optional[str] = None
    manager: Optional[str] = None


class ProjectInDB(ProjectBase):
    id: int
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}

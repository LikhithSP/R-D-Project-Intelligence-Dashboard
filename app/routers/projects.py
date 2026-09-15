import os
import uuid
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectInDB
from app.models.project import Project
from app.services.ingestion import ingest_file, ALLOWED_EXTENSIONS
from app.services.kpi_engine import (
    compute_kpis,
    status_distribution,
    department_projects,
    budget_vs_actual,
    completion_trends,
    resource_allocation,
    department_performance,
    team_utilization,
)
from app.services.forecast import expected_budget_consumption, expected_completion_dates, forecast_project
import os
from app.core.config import settings
from datetime import date

router = APIRouter()


@router.get("/projects", response_model=List[ProjectInDB])
def list_projects(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
):
    q = db.query(Project)
    if department:
        q = q.filter(Project.department == department)
    if project_status:
        q = q.filter(Project.project_status == project_status)
    if priority:
        q = q.filter(Project.priority == priority)
    if manager:
        q = q.filter(Project.manager == manager)
    if year:
        q = q.filter((date(year, 1, 1) <= Project.start_date) & (Project.start_date <= date(year, 12, 31)))
    return q.offset(skip).limit(limit).all()


@router.post("/projects", response_model=ProjectInDB)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    db_project = Project(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.put("/projects/{project_id}", response_model=ProjectInDB)
def update_project(project_id: int, project: ProjectUpdate, db: Session = Depends(get_db)):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in project.model_dump(exclude_unset=True).items():
        setattr(db_project, field, value)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(db_project)
    db.commit()
    return {"detail": "Deleted"}


@router.post("/upload")
def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}. Allowed: {ALLOWED_EXTENSIONS}")
    save_path = os.path.join(settings.PROJECT_UPLOAD_DIR, f"{uuid.uuid4()}{ext}")
    with open(save_path, "wb") as f:
        f.write(file.file.read())
    try:
        result = ingest_file(save_path, db)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def _build_filters(
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
) -> dict:
    return {
        k: v
        for k, v in {
            "department": department,
            "project_status": project_status,
            "priority": priority,
            "manager": manager,
            "year": year,
        }.items()
        if v is not None
    }


@router.get("/kpi")
def get_kpis(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
):
    filters = _build_filters(department, project_status, priority, manager, year)
    return compute_kpis(db, filters)


@router.get("/dashboard/executive")
def executive_dashboard(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
):
    filters = _build_filters(department, project_status, priority, manager, year)
    kpis = compute_kpis(db, filters)
    return {"kpis": kpis}


@router.get("/dashboard/health")
def project_health_dashboard(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
):
    filters = _build_filters(department, project_status, priority, manager, year)
    return {
        "status_distribution": status_distribution(db, filters),
        "department_projects": department_projects(db, filters),
        "budget_vs_actual": budget_vs_actual(db, filters),
        "completion_trends": completion_trends(db, filters),
    }


@router.get("/dashboard/resources")
def resource_dashboard(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
):
    filters = _build_filters(department, project_status, priority, manager, year)
    return {
        "team_utilization": team_utilization(db),
        "resource_allocation": resource_allocation(db, filters),
        "department_performance": department_performance(db, filters),
    }


@router.get("/dashboard/forecast")
def forecast_dashboard(
    db: Session = Depends(get_db),
    department: Optional[str] = None,
    project_status: Optional[str] = None,
    priority: Optional[str] = None,
    manager: Optional[str] = None,
    year: Optional[int] = None,
):
    filters = _build_filters(department, project_status, priority, manager, year)
    return {
        "expected_budget_consumption": expected_budget_consumption(db, filters),
        "expected_completion_dates": expected_completion_dates(db, filters),
    }


@router.get("/forecast/project/{project_id}")
def get_project_forecast(project_id: int, db: Session = Depends(get_db)):
    return forecast_project(db, project_id)


@router.get("/filters")
def get_filter_options(db: Session = Depends(get_db)):
    departments = [r[0] for r in db.query(Project.department).distinct().all()]
    statuses = [r[0] for r in db.query(Project.project_status).distinct().all()]
    priorities = [r[0] for r in db.query(Project.priority).distinct().all()]
    managers = [r[0] for r in db.query(Project.manager).filter(Project.manager.is_not(None)).distinct().all()]
    years = [r[0] for r in db.query(func.extract("year", Project.start_date).label("y")).distinct().order_by("y").all()]
    return {"departments": departments, "statuses": statuses, "priorities": priorities, "managers": managers, "years": [int(y) for y in years]}

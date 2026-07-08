from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import func, case, and_
from sqlalchemy.orm import Session
from app.models.project import Project


def d(val: Decimal, places: int = 2) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compute_kpis(db: Session, filters: dict = None) -> dict:
    query = db.query(Project)
    if filters:
        if "department" in filters and filters["department"]:
            query = query.filter(Project.department == filters["department"])
        if "project_status" in filters and filters["project_status"]:
            query = query.filter(Project.project_status == filters["project_status"])
        if "priority" in filters and filters["priority"]:
            query = query.filter(Project.priority == filters["priority"])
        if "manager" in filters and filters["manager"]:
            query = query.filter(Project.manager == filters["manager"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))

    projects = query.all()
    total_projects = len(projects)
    total_budget = sum((p.budget for p in projects), Decimal("0"))
    total_spent = sum((p.spent_amount for p in projects), Decimal("0"))
    completed = sum(1 for p in projects if p.project_status.lower() in ("completed", "done", "closed"))
    active = sum(1 for p in projects if p.project_status.lower() in ("active", "in progress", "ongoing"))
    cancelled = sum(1 for p in projects if p.project_status.lower() in ("cancelled", "canceled"))

    today = date.today()
    delayed = sum(
        1
        for p in projects
        if p.end_date < today and p.project_status.lower() not in ("completed", "done", "closed", "cancelled", "canceled")
    )

    budget_utilization = d((total_spent / total_budget * 100)) if total_budget > 0 else Decimal("0")
    completion_rate = d((Decimal(completed) / Decimal(total_projects) * 100)) if total_projects > 0 else Decimal("0")
    on_time = sum(
        1
        for p in projects
        if p.project_status.lower() in ("completed", "done", "closed") and p.end_date >= p.start_date
    )
    on_time_delivery_rate = d((Decimal(on_time) / Decimal(completed) * 100)) if completed > 0 else Decimal("0")
    total_team_size = sum(p.team_size for p in projects)
    avg_budget_per_team = d(total_budget / Decimal(total_team_size)) if total_team_size > 0 else Decimal("0")
    avg_spent_per_team = d(total_spent / Decimal(total_team_size)) if total_team_size > 0 else Decimal("0")
    resource_utilization = d((avg_spent_per_team / avg_budget_per_team * 100)) if avg_budget_per_team > 0 else Decimal("0")
    cost_variance = d(total_budget - total_spent)
    health_score = d(
        (completion_rate * Decimal("0.3"))
        + ((Decimal("100") - budget_utilization) * Decimal("0.4"))
        + ((Decimal("100") - (Decimal(delayed) / Decimal(total_projects) * Decimal("100"))) * Decimal("0.3"))
    ) if total_projects > 0 else Decimal("0")

    return {
        "total_projects": total_projects,
        "active_projects": active,
        "completed_projects": completed,
        "cancelled_projects": cancelled,
        "delayed_projects": delayed,
        "total_budget": float(d(total_budget)),
        "total_spent": float(d(total_spent)),
        "budget_utilization_pct": float(budget_utilization),
        "project_completion_pct": float(completion_rate),
        "on_time_delivery_rate_pct": float(on_time_delivery_rate),
        "resource_utilization_pct": float(resource_utilization),
        "cost_variance": float(cost_variance),
        "health_score": float(health_score),
    }


def status_distribution(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(Project.project_status, func.count(Project.id).label("count"))
    if filters:
        if "department" in filters and filters["department"]:
            query = query.filter(Project.department == filters["department"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
    rows = query.group_by(Project.project_status).all()
    return [{"status": r.project_status, "count": r.count} for r in rows]


def department_projects(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(
        Project.department,
        func.count(Project.id).label("total"),
        func.sum(case((Project.project_status.in_(["completed", "done", "closed"]), 1), else_=0)).label("completed"),
        func.sum(Project.budget).label("budget"),
        func.sum(Project.spent_amount).label("spent"),
    )
    if filters:
        if "project_status" in filters and filters["project_status"]:
            query = query.filter(Project.project_status == filters["project_status"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
    rows = query.group_by(Project.department).all()
    return [
        {
            "department": r.department,
            "total_projects": r.total,
            "completed_projects": r.completed or 0,
            "budget": float(d(r.budget or Decimal("0"))),
            "spent": float(d(r.spent or Decimal("0"))),
        }
        for r in rows
    ]


def budget_vs_actual(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(
        Project.project_name,
        Project.department,
        Project.budget,
        Project.spent_amount,
        Project.project_status,
    )
    if filters:
        if "department" in filters and filters["department"]:
            query = query.filter(Project.department == filters["department"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
    rows = query.all()
    return [
        {
            "project_name": p.project_name,
            "department": p.department,
            "budget": float(d(p.budget)),
            "spent": float(d(p.spent_amount)),
            "status": p.project_status,
        }
        for p in rows
    ]


def completion_trends(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(
        func.to_char(Project.end_date, "YYYY-MM").label("month"),
        func.count(Project.id).label("completed"),
    )
    query = query.filter(Project.project_status.in_(["completed", "done", "closed"]))
    if filters:
        if "department" in filters and filters["department"]:
            query = query.filter(Project.department == filters["department"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.end_date) == int(filters["year"]))
    rows = query.group_by("month").order_by("month").all()
    return [{"month": r.month, "completed_projects": r.completed} for r in rows]


def resource_allocation(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(
        Project.department,
        func.sum(Project.team_size).label("total_team"),
        func.count(Project.id).label("project_count"),
        func.sum(Project.budget).label("budget"),
    )
    if filters:
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
    rows = query.group_by(Project.department).all()
    return [
        {
            "department": r.department,
            "total_team_size": int(r.total_team or 0),
            "project_count": r.project_count,
            "budget": float(d(r.budget or Decimal("0"))),
        }
        for r in rows
    ]


def department_performance(db: Session, filters: dict = None) -> list[dict]:
    query = db.query(
        Project.department,
        func.count(Project.id).label("total"),
        func.sum(case((Project.project_status.in_(["completed", "done", "closed"]), 1), else_=0)).label("completed"),
        func.sum(Project.budget).label("budget"),
        func.sum(Project.spent_amount).label("spent"),
    )
    if filters:
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
    rows = query.group_by(Project.department).all()
    return [
        {
            "department": r.department,
            "completion_pct": float(d((Decimal(r.completed or 0) / Decimal(r.total) * 100))) if r.total else 0,
            "budget_utilization_pct": float(d((r.spent or Decimal("0")) / (r.budget or Decimal("1")) * 100)),
        }
        for r in rows
    ]


def team_utilization(db: Session) -> list[dict]:
    projects = db.query(Project).filter(Project.project_status.in_(["active", "in progress", "ongoing"])).all()
    if not projects:
        return []
    total_team = sum(p.team_size for p in projects)
    total_budget = sum(p.budget for p in projects)
    total_spent = sum(p.spent_amount for p in projects)
    return [
        {
            "total_team_size": total_team,
            "total_budget": float(d(total_budget)),
            "total_spent": float(d(total_spent)),
            "utilization_pct": float(d((total_spent / total_budget) * 100)) if total_budget > 0 else 0.0,
        }
    ]

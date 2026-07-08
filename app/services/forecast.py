from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict
import numpy as np
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.project import Project
from app.services.kpi_engine import d


def _linear_regression(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    if len(x) < 2:
        return float(y[0]) if len(y) else 0.0, 0.0
    slope, intercept = np.polyfit(x, y, 1)
    return float(slope), float(intercept)


def forecast_project(db: Session, project_id: int) -> Dict:
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        return {"error": "Project not found"}
    elapsed = (p.end_date - p.start_date).days
    if elapsed <= 0:
        return {"error": "Invalid date range"}
    remaining_days = max(0, (p.end_date - date.today()).days)
    completion_pct = max(Decimal("0"), min(Decimal("100"), Decimal("100") - (Decimal(remaining_days) / Decimal(elapsed) * 100)))
    if p.budget > 0:
        budget_ratio = float(p.spent_amount / p.budget)
    else:
        budget_ratio = 0.0
    total_projects = db.query(Project).all()
    x_completion = np.array([float((p.end_date - pr.start_date).days) for pr in total_projects])
    y_completion = np.array([float((pr.end_date - date.today()).days) for pr in total_projects])
    positive_mask = y_completion > 0
    if positive_mask.sum() >= 2:
        slope, intercept = _linear_regression(x_completion[positive_mask], y_completion[positive_mask])
        est_completion_days = max(0, slope * elapsed + intercept)
        expected_end = p.start_date + timedelta(days=int(est_completion_days))
    else:
        expected_end = p.end_date

    x_spend = np.array([float(pr.budget) for pr in total_projects])
    y_spend = np.array([float(pr.spent_amount) for pr in total_projects])
    positive_spend = y_spend >= 0
    if positive_spend.sum() >= 2:
        slope_s, intercept_s = _linear_regression(x_spend[positive_spend], y_spend[positive_spend])
        projected_final_spend = float(slope_s * float(p.budget) + intercept_s)
    else:
        projected_final_spend = float(p.spent_amount)

    return {
        "project_id": p.id,
        "project_name": p.project_name,
        "current_completion_pct": float(d(completion_pct)),
        "expected_completion_date": expected_end.isoformat(),
        "projected_final_spend": float(d(Decimal(str(projected_final_spend)))),
        "budget": float(d(p.budget)),
        "spent_so_far": float(d(p.spent_amount)),
        "is_over_budget": projected_final_spend > float(p.budget),
        "remaining_days": remaining_days,
    }


def forecast_all(db: Session, filters: dict = None) -> List[Dict]:
    query = db.query(Project)
    if filters:
        if "department" in filters and filters["department"]:
            query = query.filter(Project.department == filters["department"])
        if "year" in filters and filters["year"]:
            query = query.filter(func.extract("year", Project.start_date) == int(filters["year"]))
        if "project_status" in filters and filters["project_status"]:
            query = query.filter(Project.project_status == filters["project_status"])
    projects = query.all()
    return [forecast_project(db, p.id) for p in projects]


def expected_budget_consumption(db: Session, filters: dict = None) -> List[Dict]:
    results = forecast_all(db, filters)
    return [
        {
            "project_id": r["project_id"],
            "project_name": r["project_name"],
            "budget": r["budget"],
            "projected_final_spend": r["projected_final_spend"],
            "variance": r["projected_final_spend"] - r["budget"],
            "is_over_budget": r["is_over_budget"],
        }
        for r in results
        if "error" not in r
    ]


def expected_completion_dates(db: Session, filters: dict = None) -> List[Dict]:
    results = forecast_all(db, filters)
    return [
        {
            "project_id": r["project_id"],
            "project_name": r["project_name"],
            "expected_completion_date": r["expected_completion_date"],
            "remaining_days": r["remaining_days"],
            "current_completion_pct": r["current_completion_pct"],
        }
        for r in results
        if "error" not in r
    ]

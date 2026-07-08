import os
import uuid
from datetime import datetime, date
from typing import List, Optional
import pandas as pd
from decimal import Decimal, InvalidOperation
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.project import Project
from app.schemas.project import ProjectCreate


ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
REQUIRED_COLUMNS = {
    "project_name",
    "department",
    "start_date",
    "end_date",
    "budget",
    "spent_amount",
    "project_status",
    "team_size",
    "priority",
}


def ensure_upload_dir():
    os.makedirs(settings.PROJECT_UPLOAD_DIR, exist_ok=True)


def parse_date(val):
    if isinstance(val, (datetime, date)):
        return val.date() if isinstance(val, datetime) else val
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(val).strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unparseable date: {val}")


def to_decimal(val):
    if isinstance(val, Decimal):
        return val
    return Decimal(str(val).replace(",", "").strip())


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce").dt.date
    df["end_date"] = pd.to_datetime(df["end_date"], errors="coerce").dt.date
    df["budget"] = pd.to_numeric(df["budget"], errors="coerce")
    df["spent_amount"] = pd.to_numeric(df["spent_amount"], errors="coerce")
    df["team_size"] = pd.to_numeric(df["team_size"], errors="coerce").astype("Int64")
    null_dates = df[df["start_date"].isna() | df["end_date"].isna()].index
    df.drop(index=null_dates, inplace=True)
    null_budget = df[df["budget"].isna() | df["spent_amount"].isna()].index
    df.drop(index=null_budget, inplace=True)
    df.drop_duplicates(subset=["project_name", "department"], keep="last", inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


def ingest_file(file_path: str, db: Session) -> dict:
    ensure_upload_dir()
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {ext}")

    if ext == ".csv":
        df = pd.read_csv(file_path, dtype=str, keep_default_na=False, na_values=["", "NA", "N/A"])
        df.replace({"": pd.NA, "NA": pd.NA, "N/A": pd.NA}, inplace=True)
        df.dropna(how="all", inplace=True)
    else:
        df = pd.read_excel(file_path, dtype=str, keep_default_na=False, na_values=["", "NA", "N/A"])
        df.replace({"": pd.NA, "NA": pd.NA, "N/A": pd.NA}, inplace=True)
        df.dropna(how="all", inplace=True)

    df = clean_dataframe(df)
    projects: List[Project] = []
    for _, row in df.iterrows():
        p = Project(
            project_name=str(row["project_name"]).strip(),
            department=str(row["department"]).strip(),
            start_date=row["start_date"],
            end_date=row["end_date"],
            budget=to_decimal(row["budget"]),
            spent_amount=to_decimal(row["spent_amount"]),
            project_status=str(row["project_status"]).strip(),
            team_size=int(row["team_size"]) if pd.notna(row["team_size"]) else 1,
            priority=str(row["priority"]).strip(),
            manager=str(row["manager"]).strip() if pd.notna(row.get("manager")) else None,
        )
        projects.append(p)

    db.add_all(projects)
    db.commit()
    return {"ingested": len(projects), "status": "success"}

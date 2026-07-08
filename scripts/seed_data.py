#!/usr/bin/env python3
from datetime import date, timedelta
from decimal import Decimal
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models.project import Project, Base
from app.core.config import settings

Base.metadata.create_all(bind=engine)

SAMPLE = [
    Project(
        project_name="AI Chatbot Platform",
        department="Engineering",
        start_date=date(2024, 1, 15),
        end_date=date(2024, 12, 31),
        budget=Decimal("150000.00"),
        spent_amount=Decimal("142000.00"),
        project_status="Active",
        team_size=8,
        priority="High",
        manager="Alice Johnson",
    ),
    Project(
        project_name="Cloud Migration",
        department="IT Infrastructure",
        start_date=date(2024, 3, 1),
        end_date=date(2024, 9, 30),
        budget=Decimal("200000.00"),
        spent_amount=Decimal("195000.00"),
        project_status="Active",
        team_size=6,
        priority="High",
        manager="Bob Smith",
    ),
    Project(
        project_name="Mobile App v2.0",
        department="Product",
        start_date=date(2024, 2, 1),
        end_date=date(2024, 8, 31),
        budget=Decimal("90000.00"),
        spent_amount=Decimal("85000.00"),
        project_status="Delayed",
        team_size=5,
        priority="Medium",
        manager="Carol White",
    ),
    Project(
        project_name="Data Lake Setup",
        department="Data Analytics",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 30),
        budget=Decimal("120000.00"),
        spent_amount=Decimal("118000.00"),
        project_status="Completed",
        team_size=4,
        priority="High",
        manager="David Lee",
    ),
    Project(
        project_name="Security Audit Tool",
        department="Cybersecurity",
        start_date=date(2024, 4, 15),
        end_date=date(2024, 10, 15),
        budget=Decimal("75000.00"),
        spent_amount=Decimal("30000.00"),
        project_status="Active",
        team_size=3,
        priority="Medium",
        manager="Eve Brown",
    ),
    Project(
        project_name="DevOps Pipeline",
        department="Engineering",
        start_date=date(2024, 5, 1),
        end_date=date(2024, 11, 30),
        budget=Decimal("100000.00"),
        spent_amount=Decimal("95000.00"),
        project_status="Delayed",
        team_size=5,
        priority="High",
        manager="Alice Johnson",
    ),
    Project(
        project_name="Customer Portal",
        department="Product",
        start_date=date(2024, 3, 15),
        end_date=date(2024, 9, 15),
        budget=Decimal("60000.00"),
        spent_amount=Decimal("58000.00"),
        project_status="Active",
        team_size=4,
        priority="Low",
        manager="Frank Green",
    ),
    Project(
        project_name="ML Recommendation Engine",
        department="Data Analytics",
        start_date=date(2024, 6, 1),
        end_date=date(2025, 3, 1),
        budget=Decimal("180000.00"),
        spent_amount=Decimal("45000.00"),
        project_status="Active",
        team_size=7,
        priority="High",
        manager="David Lee",
    ),
]

def seed():
    db = SessionLocal()
    if db.query(Project).count() > 0:
        print("Database already seeded.")
        db.close()
        return
    db.add_all(SAMPLE)
    db.commit()
    print(f"Seeded {len(SAMPLE)} projects.")
    db.close()

if __name__ == "__main__":
    seed()

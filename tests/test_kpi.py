import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
from app.models.project import Project
from app.services.kpi_engine import compute_kpis, d
from datetime import date

TEST_DB_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DB_URL)
Session = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def _seed(db: Session):
    db.add_all([
        Project(
            project_name="P1", department="Eng", start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31), budget=Decimal("1000"),
            spent_amount=Decimal("800"), project_status="Completed",
            team_size=5, priority="High", manager="A",
        ),
        Project(
            project_name="P2", department="Eng", start_date=date(2024, 6, 1),
            end_date=date(2025, 1, 1), budget=Decimal("500"),
            spent_amount=Decimal("200"), project_status="Active",
            team_size=3, priority="Medium", manager="B",
        ),
    ])
    db.commit()


def test_kpi_basics():
    db = Session()
    _seed(db)
    result = compute_kpis(db)
    assert result["total_projects"] == 2
    assert result["completed_projects"] == 1
    assert result["active_projects"] == 1
    assert abs(result["budget_utilization_pct"] - (1000 / 1500 * 100)) < 0.01

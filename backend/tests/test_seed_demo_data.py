from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import seed_demo_data
from app.models import MonthlyBudget, Transaction


@pytest.fixture
def demo_db(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'demo.db'}")
    session_factory = sessionmaker(bind=engine)

    class DemoDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 2, 2)

    monkeypatch.setattr(seed_demo_data, "date", DemoDate)
    monkeypatch.setattr(seed_demo_data, "engine", engine)
    monkeypatch.setattr(seed_demo_data, "SessionLocal", session_factory)
    yield session_factory
    engine.dispose()


def test_seed_fills_empty_database_without_future_dates_or_duplicates(demo_db):
    seed_demo_data.seed_demo_data()
    seed_demo_data.seed_demo_data()

    with demo_db() as db:
        transactions = db.scalars(select(Transaction)).all()
        budget = db.scalar(select(MonthlyBudget))

    assert len(transactions) == 19
    assert all(t.note == "Synthetic demo transaction" for t in transactions)
    assert all(
        date(2026, 2, 1) <= t.transaction_date <= date(2026, 2, 2) for t in transactions
    )
    assert budget.amount == Decimal("16000.00")


def test_seed_leaves_existing_student_data_untouched(demo_db):
    seed_demo_data.Base.metadata.create_all(bind=seed_demo_data.engine)
    with demo_db() as db:
        db.add(
            Transaction(
                title="Existing sample",
                amount=Decimal("25.00"),
                kind="expense",
                category="Food",
                transaction_date=date(2026, 2, 1),
            )
        )
        db.add(MonthlyBudget(year=2026, month=2, amount=Decimal("500.00")))
        db.commit()

    seed_demo_data.seed_demo_data()

    with demo_db() as db:
        assert db.scalars(select(Transaction.title)).all() == ["Existing sample"]
        assert db.scalars(select(MonthlyBudget.amount)).all() == [Decimal("500.00")]

import csv
from datetime import datetime
from pathlib import Path


def test_documented_synthetic_statement_import(client):
    sample_path = (
        Path(__file__).resolve().parents[2]
        / "frontend/public/samples/sample-student-statement.csv"
    )
    with sample_path.open(encoding="utf-8", newline="") as statement:
        rows = list(csv.DictReader(statement))

    assert len(rows) == 6
    assert [
        row["Credit"]
        for row in rows
        if row["Description"] == "Self transfer from savings"
    ] == ["2500.00"]
    # Reproduce the payload for the five rows selected in the walkthrough.
    transactions = [
        {
            "title": row["Description"],
            "amount": row["Debit"] or row["Credit"],
            "kind": "expense" if row["Debit"] else "income",
            "category": row["Category"],
            "transaction_date": datetime.strptime(row["Date"], "%d/%m/%Y")
            .date()
            .isoformat(),
            "note": row["Note"],
        }
        for row in rows
        if row["Description"] != "Self transfer from savings"
    ]

    path = "/api/v1/transactions/import"
    first = client.post(path, json={"transactions": transactions})
    assert first.status_code == 200
    assert first.json()["imported_count"] == 5

    repeated = client.post(path, json={"transactions": transactions})
    assert repeated.status_code == 200
    assert repeated.json()["imported_count"] == 0
    assert repeated.json()["duplicate_count"] == 5
    assert repeated.json()["requires_confirmation"] is True

    summary = client.get(
        "/api/v1/dashboard/summary", params={"year": 2026, "month": 11}
    )
    assert summary.status_code == 200
    results = summary.json()
    assert results["transaction_count"] == 5
    assert (results["income"], results["expenses"], results["net_cash_flow"]) == (
        "12000.00",
        "1615.00",
        "10385.00",
    )

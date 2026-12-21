"""Tests for AML / CDD Compliance 3-Way Audit & Profiler."""
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.aml_audit import (
    compute_income_coalescing_lift,
    find_missing_roles_sql,
    profile_column_anomalies,
    reconcile_gross_liability,
)


def test_role_bifurcated_anti_join_catches_dropped_roles():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE customer_master (customer_key TEXT)")
    conn.execute("CREATE TABLE account_customer_mapping (customer_key TEXT, role_code TEXT)")
    conn.executemany("INSERT INTO customer_master VALUES (?)", [("K1",), ("K2",)])
    conn.executemany(
        "INSERT INTO account_customer_mapping VALUES (?, ?)",
        [("K1", "PRIMARY"), ("K2", "PRIMARY"), ("K3", "GUARANTOR"), ("K4", "CO_APPLICANT"), ("K5", "B"), ("K6", "C")],
    )
    missing = find_missing_roles_sql(conn)
    assert missing == {"GUARANTOR": 1, "CO_APPLICANT": 1, "B": 1, "C": 1}


def test_income_coalescing_and_dq_profiler_and_liability():
    customers = [
        {"primary_income": 500000, "coborrower_income": None, "dob": "1990-05-12", "pincode": "560001", "dpd": 0, "branch_code": "BR01"},
        {"primary_income": None, "coborrower_income": 300000, "dob": "1900-01-01", "pincode": "5600A1", "dpd": -5, "branch_code": "BR02    "},
    ]
    lift = compute_income_coalescing_lift(customers)
    assert lift == {"before_pct": 50.0, "after_pct": 100.0, "lift_pct": 50.0}

    flags = profile_column_anomalies(customers)
    assert flags == {"sentinel_date": 1, "invalid_pincode": 1, "negative_value": 1, "untrimmed_char": 1}

    liab = reconcile_gross_liability(["100.10", "200.20"], ["300.30"], ["150.15", "150.15"])
    assert liab["max_variance"] == Decimal("0.00")

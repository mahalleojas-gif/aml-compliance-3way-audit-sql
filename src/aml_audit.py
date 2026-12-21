"""AML / CDD Compliance 3-Way Audit & Column DQ Profiler (Synthetic Demo)."""
from __future__ import annotations

import re
import sqlite3
from decimal import Decimal
from typing import Any

PINCODE_RE = re.compile(r"^\d{6}$")
SENTINEL_DATES = {"1900-01-01", "1970-01-01", "9999-12-31", "2099-12-31"}


def find_missing_roles_sql(conn: sqlite3.Connection) -> dict[str, int]:
    """Run role-bifurcated LEFT JOIN anti-join against SQLite synthetic compliance mart."""
    cur = conn.execute(
        """
        SELECT m.role_code, COUNT(*) AS missing_cnt
        FROM account_customer_mapping m
        LEFT JOIN customer_master c ON m.customer_key = c.customer_key
        WHERE c.customer_key IS NULL
        GROUP BY m.role_code
        """
    )
    return {row[0]: row[1] for row in cur.fetchall()}


def compute_income_coalescing_lift(customers: list[dict[str, Any]]) -> dict[str, float]:
    total = len(customers)
    if total == 0:
        return {"before_pct": 0.0, "after_pct": 0.0, "lift_pct": 0.0}
    before = sum(1 for c in customers if c.get("primary_income") is not None)
    after = sum(
        1 for c in customers if c.get("primary_income") is not None or c.get("coborrower_income") is not None
    )
    before_pct = round(before / total * 100, 2)
    after_pct = round(after / total * 100, 2)
    return {"before_pct": before_pct, "after_pct": after_pct, "lift_pct": round(after_pct - before_pct, 2)}


def profile_column_anomalies(rows: list[dict[str, Any]]) -> dict[str, int]:
    """Flag sentinel dates, invalid pincodes, negative delinquency/balance & untrimmed CHAR padding."""
    flags = {"sentinel_date": 0, "invalid_pincode": 0, "negative_value": 0, "untrimmed_char": 0}
    for r in rows:
        if r.get("dob") in SENTINEL_DATES:
            flags["sentinel_date"] += 1
        pin = r.get("pincode")
        if pin is not None and not PINCODE_RE.match(str(pin)):
            flags["invalid_pincode"] += 1
        if r.get("dpd") is not None and int(r["dpd"]) < 0:
            flags["negative_value"] += 1
        bc = r.get("branch_code")
        if isinstance(bc, str) and bc != bc.strip():
            flags["untrimmed_char"] += 1
    return flags


def reconcile_gross_liability(
    silver_amt: list[str], gold_amt: list[str], rds_amt: list[str]
) -> dict[str, Decimal]:
    s = sum((Decimal(x) for x in silver_amt), Decimal("0.00"))
    g = sum((Decimal(x) for x in gold_amt), Decimal("0.00"))
    r = sum((Decimal(x) for x in rds_amt), Decimal("0.00"))
    return {"silver": s, "gold": g, "rds": r, "max_variance": max(abs(s - g), abs(g - r))}

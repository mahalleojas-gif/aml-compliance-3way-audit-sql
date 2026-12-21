# AML / CDD Compliance 3-Way Audit SQL & Profiler

[![CI - AML Compliance 3-Way Audit](https://github.com/mahalleojas-gif/aml-compliance-3way-audit-sql/actions/workflows/ci.yml/badge.svg)](https://github.com/mahalleojas-gif/aml-compliance-3way-audit-sql/actions/workflows/ci.yml)
![Synthetic Data](https://img.shields.io/badge/data-100%25%20synthetic-0d9488)
![Python](https://img.shields.io/badge/python-3.11%2B-3b6cf0)

**Pillar 4 — BFSI Domain & Regulatory Assurance** | Parameterized Spark SQL, PostgreSQL & Python audit suite verifying end-to-end 3-way reconciliation across **Silver ODS**, **Gold Compliance Marts**, and an **External Compliance PostgreSQL RDS**.

> **Confidentiality Notice:** All schemas, table names, customer IDs, liability amounts, and rules are **100% synthetic mock data**. Zero proprietary employer or compliance-vendor data is included.

## Architecture Flow

```mermaid
flowchart LR
    A["4 Lending Systems<br/>(16 Channels)"] --> B["Silver ODS"]
    B --> C["Gold Compliance Mart<br/>(Co-Borrower Coalescing)"]
    C --> D["External Compliance<br/>PostgreSQL RDS"]
    B & C & D --> E["3-Way Audit SQL &amp;<br/>DQ Profiler Gate"]
```

## Core Validations
1. **Role-Bifurcated `LEFT ANTI JOIN` Entity Coverage:** Detects dropped `GUARANTOR`, `CO_APPLICANT`, and corporate entity role codes (`B`, `C`, `R`, `S`).
2. **Co-Borrower Income Coalescing Verification:** Measures exact completeness lift when coalescing primary and co-borrower income fields.
3. **Customer Key Uniqueness & 3-Way Count Parity:** Ensures zero duplicate customer keys and full/incremental parity across Silver, Gold & RDS.
4. **Automated Column & LOB DQ Profiler:** Flags mostly-null columns, malformed IDs/pincodes, sentinel dates (`1900-01-01` / `9999-12-31`), and negative balances/delinquency.
5. **Exact `DECIMAL(18,2)` Gross Liability Reconciliation:** Reconciles gross liability across all active accounts to zero variance.

## Quickstart

```bash
pip install -r requirements.txt
pytest -v
```

---
*Built by **Ojas Mahalle** — Data QA & ETL Automation Engineer*

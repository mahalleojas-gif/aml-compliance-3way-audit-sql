-- Synthetic AML / CDD Compliance 3-Way Audit Queries (Spark SQL / PostgreSQL compatible)

-- 1. Role-Bifurcated LEFT ANTI JOIN: Missing Guarantors / Co-Applicants / Corporate Roles (B, C, R, S)
SELECT m.role_code, COUNT(*) AS missing_in_customer_master
FROM compliance_mart.account_customer_mapping m
LEFT JOIN compliance_mart.customer_master c
  ON m.customer_key = c.customer_key
WHERE c.customer_key IS NULL
GROUP BY m.role_code
ORDER BY missing_in_customer_master DESC;

-- 2. Zero Duplicate Customer Keys Check
SELECT customer_key, COUNT(*) AS dup_cnt
FROM compliance_mart.customer_master
GROUP BY customer_key
HAVING COUNT(*) > 1;

-- 3. Co-Borrower Income Coalescing Completeness Check
SELECT
  COUNT(*) AS total_customers,
  SUM(CASE WHEN primary_income IS NOT NULL THEN 1 ELSE 0 END) AS populated_before,
  SUM(CASE WHEN COALESCE(primary_income, coborrower_income) IS NOT NULL THEN 1 ELSE 0 END) AS populated_after
FROM compliance_mart.customer_master;

-- 4. Exact Decimal Gross Liability 3-Way Reconciliation
SELECT
  CAST(SUM(CAST(liability_amt AS DECIMAL(18,2))) AS DECIMAL(18,2)) AS gross_liability
FROM compliance_mart.active_accounts
WHERE is_active = 1;

-- 5. Fixed-Width CHAR Trailing Whitespace Hygiene Check
SELECT customer_key, branch_code, LENGTH(branch_code) AS raw_len, LENGTH(TRIM(branch_code)) AS trimmed_len
FROM compliance_mart.customer_master
WHERE branch_code <> TRIM(branch_code);

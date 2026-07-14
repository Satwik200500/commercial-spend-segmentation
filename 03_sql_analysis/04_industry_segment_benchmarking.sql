-- 04_industry_segment_benchmarking.sql
-- -----------------------------------------------------------------------
-- Purpose: Portfolio-level benchmarking view -- average spend, spend per
-- company, and category mix aggregated by Industry and Company_Size.
-- This is the kind of summary a leadership report would open with: not
-- individual accounts, but "how is each segment of the book performing."
-- -----------------------------------------------------------------------

WITH company_totals AS (
    SELECT
        Company_ID,
        SUM(Amount) AS total_spend,
        COUNT(*) AS txn_count
    FROM transactions
    GROUP BY Company_ID
),

segment_base AS (
    SELECT
        co.Industry,
        co.Company_Size,
        ct.Company_ID,
        ct.total_spend,
        ct.txn_count
    FROM company_totals ct
    JOIN companies co ON ct.Company_ID = co.Company_ID
)

SELECT
    Industry,
    Company_Size,
    COUNT(DISTINCT Company_ID) AS num_companies,
    ROUND(AVG(total_spend), 2) AS avg_spend_per_company,
    ROUND(SUM(total_spend), 2) AS total_segment_spend,
    ROUND(AVG(txn_count), 1) AS avg_txns_per_company,
    ROUND(SUM(total_spend) / SUM(txn_count), 2) AS avg_txn_value
FROM segment_base
GROUP BY Industry, Company_Size
ORDER BY total_segment_spend DESC;

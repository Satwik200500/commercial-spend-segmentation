-- 01_wallet_share_by_company.sql
-- -----------------------------------------------------------------------
-- Purpose: For each company, compute what % of their total commercial
-- card spend falls into each category (Travel, Meetings & Entertainment,
-- Office Supplies, Raw Materials). This is the foundation for cross-sell
-- analysis -- a company heavily concentrated in one category is a target
-- for expanding usage into others.
-- -----------------------------------------------------------------------

WITH company_category_spend AS (
    SELECT
        t.Company_ID,
        t.Category,
        SUM(t.Amount) AS category_spend
    FROM transactions t
    GROUP BY t.Company_ID, t.Category
),

company_total_spend AS (
    SELECT
        Company_ID,
        SUM(category_spend) AS total_spend
    FROM company_category_spend
    GROUP BY Company_ID
)

SELECT
    c.Company_ID,
    co.Company_Name,
    co.Industry,
    co.Company_Size,
    c.Category,
    c.category_spend,
    t.total_spend,
    ROUND(100.0 * c.category_spend / t.total_spend, 2) AS wallet_share_pct
FROM company_category_spend c
JOIN company_total_spend t ON c.Company_ID = t.Company_ID
JOIN companies co ON c.Company_ID = co.Company_ID
ORDER BY c.Company_ID, wallet_share_pct DESC;

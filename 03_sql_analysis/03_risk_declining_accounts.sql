-- 03_risk_declining_accounts.sql
-- -----------------------------------------------------------------------
-- Purpose: Identify high-value accounts showing declining engagement --
-- these are retention/risk targets, the mirror image of the cross-sell
-- list. Compares first-quarter vs. last-quarter spend directly (rather
-- than relying on the simulation's hidden trend label) so the query is
-- genuinely data-driven, not just reading back a label we assigned.
-- -----------------------------------------------------------------------

WITH first_quarter AS (
    SELECT Company_ID, SUM(Amount) AS q1_spend
    FROM transactions
    WHERE Transaction_Date BETWEEN '2023-01-01' AND '2023-03-31'
    GROUP BY Company_ID
),

last_quarter AS (
    SELECT Company_ID, SUM(Amount) AS q_last_spend
    FROM transactions
    WHERE Transaction_Date BETWEEN '2024-10-01' AND '2024-12-31'
    GROUP BY Company_ID
),

comparison AS (
    SELECT
        f.Company_ID,
        f.q1_spend,
        COALESCE(l.q_last_spend, 0) AS q_last_spend,
        ROUND(
            100.0 * (COALESCE(l.q_last_spend, 0) - f.q1_spend) / f.q1_spend,
            2
        ) AS pct_change
    FROM first_quarter f
    LEFT JOIN last_quarter l ON f.Company_ID = l.Company_ID
)

SELECT
    c.Company_ID,
    co.Company_Name,
    co.Industry,
    co.Company_Size,
    co.Card_Product_Tier,
    c.q1_spend,
    c.q_last_spend,
    c.pct_change AS spend_change_pct
FROM comparison c
JOIN companies co ON c.Company_ID = co.Company_ID
WHERE c.pct_change <= -25   -- flag accounts down 25%+ from Q1'23 to Q4'24
  AND c.q1_spend >= 5000    -- exclude trivially small accounts
ORDER BY c.pct_change ASC;

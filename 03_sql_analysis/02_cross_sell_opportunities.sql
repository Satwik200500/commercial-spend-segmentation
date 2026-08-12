

WITH company_category_spend AS (
    SELECT
        Company_ID,
        Category,
        SUM(Amount) AS category_spend
    FROM transactions
    GROUP BY Company_ID, Category
),

company_totals AS (
    SELECT Company_ID, SUM(category_spend) AS total_spend
    FROM company_category_spend
    GROUP BY Company_ID
),

dominant_category AS (
    SELECT
        ccs.Company_ID,
        ccs.Category AS dominant_category,
        ccs.category_spend AS dominant_spend,
        ct.total_spend,
        ROUND(100.0 * ccs.category_spend / ct.total_spend, 2) AS dominant_share_pct,
        ROW_NUMBER() OVER (PARTITION BY ccs.Company_ID ORDER BY ccs.category_spend DESC) AS rn
    FROM company_category_spend ccs
    JOIN company_totals ct ON ccs.Company_ID = ct.Company_ID
),

spend_median AS (
    SELECT total_spend AS median_spend
    FROM company_totals
    ORDER BY total_spend
    LIMIT 1
    OFFSET (SELECT COUNT(*) FROM company_totals) / 2
)

SELECT
    dc.Company_ID,
    co.Company_Name,
    co.Industry,
    co.Company_Size,
    co.Card_Product_Tier,
    dc.dominant_category,
    dc.dominant_share_pct,
    ROUND(dc.total_spend, 2) AS total_spend,
    co.Engagement_Trend
FROM dominant_category dc
JOIN companies co ON dc.Company_ID = co.Company_ID
CROSS JOIN spend_median sm
WHERE dc.rn = 1
  AND dc.dominant_share_pct >= 65
  AND dc.total_spend >= sm.median_spend
ORDER BY dc.total_spend DESC;

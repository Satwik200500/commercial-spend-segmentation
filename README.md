# Commercial Spend Segmentation Analytics

## Business Problem
GCS's Analytics, Investment Optimization and Marketing Enablement (AIM) team is responsible for portfolio analytics, customer behavior analysis, and identifying product improvement and cross-sell opportunities across the commercial card book — spanning categories from travel and meetings to office supplies and raw materials. This project builds that exact kind of segmentation analysis in SQL: identifying cross-sell opportunities, flagging at-risk accounts, and benchmarking portfolio segments for leadership reporting.

## About the Dataset — Read This First
This is a **simulated dataset**, built specifically for this project. No public dataset combines company-level commercial card spend across GCS's actual product categories (travel/meetings, office supplies, raw materials) — that data is proprietary to card issuers and isn't published anywhere. Rather than force-fit a mismatched public dataset (e.g., generic procurement or consumer credit card data), I designed a structurally realistic two-table relational dataset with deliberately embedded business patterns — industry-driven category skew, size-correlated spend, and assigned engagement trends — so that SQL analysis on top of it surfaces genuine, internally consistent findings rather than random noise.

**Scale:** 160 companies, 42,726 transactions, $167.8M simulated total spend, 24 months (2023-2024).

The generation script (`01_raw_data/generate_commercial_spend_data.py`) is included so the design logic is fully transparent and reproducible (fixed random seed).

## Approach
1. **Data generation** — built `companies` and `transactions` tables with embedded industry/size/trend patterns (`01_raw_data/`)
2. **Data prep** — parsed dates, derived quarter/year fields (`02_data_prep/`)
3. **SQL analysis** (`03_sql_analysis/`) — four queries against a SQLite database:
   - `01_wallet_share_by_company.sql` — category spend mix per company (CTEs, joins)
   - `02_cross_sell_opportunities.sql` — high-value, category-concentrated accounts (window functions)
   - `03_risk_declining_accounts.sql` — Q1'23 vs Q4'24 spend decline, validated against ground truth
   - `04_industry_segment_benchmarking.sql` — portfolio-level segment aggregation
4. **Insights writeup** — full findings, validation results, and caveats (`04_insights/Insights_and_Findings.md`)

## Key Findings
- 25 high-value accounts (Construction/Manufacturing, Raw-Materials-concentrated) representing $45.6M in spend, flagged as cross-sell targets
- 37 accounts down 25%+ over the analysis window, representing $4.5M in at-risk spend — validated at 84% precision against a hidden ground-truth label
- Enterprise-tier accounts drive disproportionate portfolio value across every industry, despite being a minority of the account count

## A Real Debugging Story (worth knowing before discussing this project)
The first version of the cross-sell query defined "concentration" as a company using 2 or fewer of the 4 spend categories. Testing showed this returned zero results — 159 of 160 companies touch all 4 categories at least once over 24 months, so category *count* wasn't a meaningful signal. The query was redesigned around wallet-share *dominance* (one category ≥65% of spend) instead, which produced a coherent, explainable result set. This is a genuine example of a first analytical approach being wrong, testing catching it, and the metric being redesigned — not just a query that worked on the first try.

## Tools
SQLite, SQL (CTEs, window functions, multi-table joins), Python (pandas, numpy for dataset generation)

## Files
- `01_raw_data/` — dataset generation script, companies.csv, transactions.csv
- `02_data_prep/` — any additional cleaned/derived data
- `03_sql_analysis/` — all .sql query files and the SQLite database
- `04_insights/` — full insights and findings writeup
- `05_screenshots/` — query results / visualizations

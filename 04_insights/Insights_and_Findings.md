# Insights & Findings — Commercial Spend Segmentation Analytics

## About the Dataset
This is a **simulated commercial card spend dataset**, deliberately designed to mirror American Express Global Commercial Services' stated product categories (travel and meetings, office supplies, and raw materials). No public dataset combines company-level commercial card spend across exactly these categories — that data is proprietary to issuers — so this was built as a structurally realistic two-table relational dataset (`companies` + `transactions`) with embedded, intentional business patterns rather than random noise: industry-driven category skew, size-correlated spend, and assigned growth/decline engagement trends.

**Scale:** 160 companies, 42,726 transactions, $167.8M in total simulated spend across 24 months (2023-2024).

**On honesty:** every finding below is real output from SQL run against this data — the *patterns* are genuine and internally consistent (validated against hidden ground-truth labels, see below), but the underlying transactions are synthetic, not observed real-world behavior.

## Key Findings

### 1. Category mix is strongly industry-driven — as designed, and confirmed in the data
Construction and Manufacturing companies concentrate 70-76% of spend in Raw Materials; Consulting firms concentrate 79% combined in Travel + Meetings & Entertainment; Retail leans Office Supplies (46%). This isn't a discovery so much as a validation step — but it confirms the simulation behaves the way a real commercial card book plausibly would, which matters for trusting the downstream analysis.

### 2. Cross-sell opportunity: 25 high-value, single-category-concentrated accounts
Filtering for companies with total spend above the portfolio median AND a single category representing 65%+ of their spend surfaced **25 accounts, collectively representing $45.6M in spend**. Every one of these is a Construction or Manufacturing company dominated by Raw Materials — a coherent, explainable pattern, not noise. These are the strongest targets for expanding card usage into Travel, Meetings, or Office Supplies categories they haven't yet adopted.

*(Methodology note: an initial version of this query used "number of distinct categories touched" to define concentration, but testing showed 159/160 companies touch all 4 categories at least once over 24 months of data — the metric was too blunt. It was corrected to use wallet-share dominance instead, which produced a real, explainable signal.)*

### 3. Risk segmentation: 37 accounts down 25%+ from Q1'23 to Q4'24
Comparing first-quarter-2023 spend to last-quarter-2024 spend directly (not relying on any hidden label) flagged 37 accounts with significant spend decline, representing $4.5M in original Q1'23 spend at risk.

**Validation check:** cross-referencing these 37 flagged accounts against the simulation's hidden "Engagement_Trend" label (never used in the query itself) showed **31 of 37 (84%) were genuinely labeled "declining"** — confirming the SQL logic captures a real signal rather than coincidence. The remaining 6 (5 "stable," 1 "growing") reflect expected quarter-to-quarter noise in a single-window comparison — worth flagging as a real limitation of this specific method, not hidden.

### 4. Portfolio benchmarking shows Enterprise accounts drive concentration
Enterprise-tier companies represent a minority of the account count but a large majority of total spend across every industry (e.g., Technology Enterprise: 10 companies averaging $3.18M each vs. Technology Small Business: 9 companies averaging $241K each). Average transaction value is stable across nearly all segments ($3,400-$4,100), suggesting spend intensity scales through transaction frequency, not larger per-transaction amounts. One segment (Healthcare Enterprise) has only 1 company — flagged as too small a sample to generalize from.

## Recommended Actions (framed as an AIM analyst would present them)
1. **Prioritize the 25 cross-sell accounts** for targeted outreach — Raw-Materials-concentrated Construction/Manufacturing clients are a clean, well-defined segment for expanding into Travel/Meetings/Office Supplies card usage.
2. **Flag the 37 at-risk accounts** for retention review, particularly the 31 with confirmed declining engagement — early intervention before further spend erosion.
3. **Treat Enterprise accounts as the core of portfolio value** — benchmarking shows this segment disproportionately drives total spend across every industry; retention/growth here has outsized portfolio impact.

## Caveats (worth stating upfront in an interview)
- This is simulated data designed to mirror GCS's product categories, not observed real-world transactions — explicitly disclosed here and in the README.
- The risk-flagging method (single Q1-vs-Q4 comparison) has a measured ~16% false-positive rate against the ground-truth label; a production version would use a rolling trend (e.g., 3-month moving average) rather than a two-point comparison.
- Small-sample segments (e.g., Healthcare Enterprise, n=1) are noted rather than treated as reliable benchmarks.

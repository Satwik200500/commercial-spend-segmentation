"""
generate_commercial_spend_data.py
----------------------------------
Generates a realistic SIMULATED commercial card spend dataset, deliberately
modeled on American Express Global Commercial Services' actual product
categories: "travel and meetings to everyday office supplies and raw
materials" (per their public JD/business description).

WHY SIMULATED: No public dataset combines company-level commercial card
spend across exactly these categories -- this data doesn't exist publicly
because it's proprietary issuer data. This script builds a structurally
realistic two-table relational dataset (companies + transactions) with
deliberately embedded business patterns (industry-driven category skew,
growth/decline trends, size-correlated spend) so that SQL analysis on top
of it surfaces genuine, defensible segmentation findings rather than noise.

Output:
    01_raw_data/companies.csv
    01_raw_data/transactions.csv

Reproducible via a fixed random seed.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ---------------------------------------------------------------------------
# 1. COMPANIES TABLE
# ---------------------------------------------------------------------------

INDUSTRIES = ["Manufacturing", "Consulting", "Retail", "Technology", "Healthcare", "Construction"]
REGIONS = ["North", "South", "East", "West", "Central"]
SIZE_TIERS = ["Small Business", "Mid-Market", "Enterprise"]

# Category spend propensity by industry (weights sum to 1 per industry)
# Categories: Travel, Meetings & Entertainment, Office Supplies, Raw Materials
INDUSTRY_CATEGORY_WEIGHTS = {
    "Manufacturing":  {"Travel": 0.10, "Meetings & Entertainment": 0.05, "Office Supplies": 0.15, "Raw Materials": 0.70},
    "Consulting":     {"Travel": 0.45, "Meetings & Entertainment": 0.35, "Office Supplies": 0.15, "Raw Materials": 0.05},
    "Retail":         {"Travel": 0.10, "Meetings & Entertainment": 0.10, "Office Supplies": 0.45, "Raw Materials": 0.35},
    "Technology":     {"Travel": 0.30, "Meetings & Entertainment": 0.25, "Office Supplies": 0.35, "Raw Materials": 0.10},
    "Healthcare":     {"Travel": 0.15, "Meetings & Entertainment": 0.10, "Office Supplies": 0.30, "Raw Materials": 0.45},
    "Construction":   {"Travel": 0.10, "Meetings & Entertainment": 0.05, "Office Supplies": 0.10, "Raw Materials": 0.75},
}

CARD_TIERS_BY_SIZE = {
    "Small Business": ["Business Green"],
    "Mid-Market": ["Business Green", "Business Gold"],
    "Enterprise": ["Business Gold", "Business Platinum", "Corporate Purchasing Card"],
}

N_COMPANIES = 160

companies = []
for i in range(1, N_COMPANIES + 1):
    company_id = f"C{i:04d}"
    industry = np.random.choice(INDUSTRIES)
    size = np.random.choice(SIZE_TIERS, p=[0.45, 0.35, 0.20])
    region = np.random.choice(REGIONS)
    card_tier = np.random.choice(CARD_TIERS_BY_SIZE[size])

    onboard_start = datetime(2021, 1, 1)
    onboard_days_range = (datetime(2023, 6, 1) - onboard_start).days
    onboarding_date = onboard_start + timedelta(days=int(np.random.uniform(0, onboard_days_range)))

    # Revenue bracket correlates with size
    if size == "Small Business":
        revenue_bracket = np.random.choice(["<$5M", "$5M-$10M"], p=[0.6, 0.4])
        base_monthly_spend = np.random.uniform(3000, 15000)
    elif size == "Mid-Market":
        revenue_bracket = np.random.choice(["$10M-$50M", "$50M-$100M"], p=[0.6, 0.4])
        base_monthly_spend = np.random.uniform(15000, 60000)
    else:
        revenue_bracket = np.random.choice(["$100M-$500M", "$500M+"], p=[0.55, 0.45])
        base_monthly_spend = np.random.uniform(60000, 250000)

    # Assign an engagement trend: growing (cross-sell success), stable, or declining (risk)
    trend_type = np.random.choice(["growing", "stable", "declining"], p=[0.30, 0.45, 0.25])

    companies.append({
        "Company_ID": company_id,
        "Company_Name": f"{industry.split()[0]}Corp_{i}",
        "Industry": industry,
        "Company_Size": size,
        "Annual_Revenue_Bracket": revenue_bracket,
        "Region": region,
        "Card_Product_Tier": card_tier,
        "Onboarding_Date": onboarding_date.strftime("%Y-%m-%d"),
        "Base_Monthly_Spend": round(base_monthly_spend, 2),
        "Engagement_Trend": trend_type,
    })

companies_df = pd.DataFrame(companies)

# ---------------------------------------------------------------------------
# 2. TRANSACTIONS TABLE
# ---------------------------------------------------------------------------

CATEGORIES = ["Travel", "Meetings & Entertainment", "Office Supplies", "Raw Materials"]
MONTHS = pd.period_range("2023-01", "2024-12", freq="M")

transactions = []
txn_counter = 1

for _, comp in companies_df.iterrows():
    industry_weights = INDUSTRY_CATEGORY_WEIGHTS[comp["Industry"]]
    base_spend = comp["Base_Monthly_Spend"]
    trend = comp["Engagement_Trend"]

    for month_idx, month in enumerate(MONTHS):
        # Apply trend multiplier over time (24 months)
        progress = month_idx / (len(MONTHS) - 1)  # 0 to 1
        if trend == "growing":
            trend_multiplier = 1.0 + (0.8 * progress)   # up to +80% by end
        elif trend == "declining":
            trend_multiplier = 1.0 - (0.55 * progress)  # down to -55% by end
        else:
            trend_multiplier = 1.0 + np.random.uniform(-0.05, 0.05)

        # Small chance a company has zero activity in a given month (dormancy)
        if np.random.random() < 0.03:
            continue

        month_spend_target = base_spend * trend_multiplier * np.random.uniform(0.85, 1.15)

        # Number of transactions this month (more for larger base spend)
        n_txns = max(1, int(np.random.poisson(lam=max(2, month_spend_target / 4000))))

        cats = np.random.choice(
            list(industry_weights.keys()),
            size=n_txns,
            p=list(industry_weights.values())
        )

        # Split month's spend across the transactions with some randomness
        raw_splits = np.random.dirichlet(np.ones(n_txns)) * month_spend_target

        for cat, amt in zip(cats, raw_splits):
            txn_date = month.to_timestamp() + timedelta(days=int(np.random.uniform(0, 27)))
            transactions.append({
                "Transaction_ID": f"T{txn_counter:07d}",
                "Company_ID": comp["Company_ID"],
                "Transaction_Date": txn_date.strftime("%Y-%m-%d"),
                "Category": cat,
                "Amount": round(max(amt, 15.0), 2),  # floor small amounts at a realistic minimum
            })
            txn_counter += 1

transactions_df = pd.DataFrame(transactions)

# ---------------------------------------------------------------------------
# 3. SAVE
# ---------------------------------------------------------------------------

companies_df.to_csv("companies.csv", index=False)
transactions_df.to_csv("transactions.csv", index=False)

print("Companies:", companies_df.shape)
print("Transactions:", transactions_df.shape)
print()
print(companies_df.head())
print()
print(transactions_df.head())

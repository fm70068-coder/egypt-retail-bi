"""Generate the sample Egypt retail dataset used by the dashboard.

Run once:  python generate_data.py
Output:    data/egypt_retail_sales.csv

NOTE: This is a SYNTHETIC dataset (random but realistic). If your instructor
requires a real dataset, replace the CSV with one from Kaggle and keep the same
column names (or edit the column names in app.py).
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

branches = ["Cairo", "Alexandria", "Giza", "New Capital", "Mansoura"]
categories = {
    # category: (avg order value EGP, margin)
    "Electronics": (9000, 0.19),
    "Home Appliances": (6500, 0.23),
    "Groceries": (900, 0.13),
    "Fashion": (1500, 0.36),
    "Beauty & Care": (700, 0.42),
}
channels = ["Online", "In-Store"]
branch_weight = {"Cairo": 1.0, "Alexandria": 0.78, "Giza": 0.68, "New Capital": 0.6, "Mansoura": 0.46}

dates = pd.date_range("2025-01-01", "2026-06-30", freq="D")
rows = []
for d in dates:
    for b in branches:
        for cat, (aov, margin) in categories.items():
            n_orders = rng.poisson(2.2 * branch_weight[b])
            if n_orders == 0:
                continue
            season = 1.15 if d.month in (6, 7, 8, 12) else 1.0
            growth = 1 + 0.25 * (d - dates[0]).days / len(dates)
            revenue = n_orders * aov * rng.uniform(0.8, 1.2) * season * growth
            m = margin + rng.normal(0, 0.02)
            # built-in business story: Giza Electronics margin drops in Q1 2026
            if b == "Giza" and cat == "Electronics" and d.year == 2026 and d.month <= 3:
                m -= 0.05
            rating = np.clip(rng.normal(4.4, 0.35), 1, 5)
            if b == "Giza" and cat == "Electronics" and d.year == 2026 and d.month <= 3:
                rating = np.clip(rng.normal(3.6, 0.4), 1, 5)
            rows.append(
                {
                    "Date": d.date(),
                    "Branch": b,
                    "Category": cat,
                    "Channel": rng.choice(channels, p=[0.4, 0.6]),
                    "Orders": n_orders,
                    "Revenue_EGP": round(revenue, 2),
                    "Profit_EGP": round(revenue * m, 2),
                    "Marketing_Spend_EGP": round(revenue * rng.uniform(0.05, 0.14), 2),
                    "Customer_Rating": round(float(rating), 2),
                }
            )

out = Path(__file__).parent / "data"
out.mkdir(exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv(out / "egypt_retail_sales.csv", index=False)
print(f"Saved {len(df):,} rows -> {out / 'egypt_retail_sales.csv'}")

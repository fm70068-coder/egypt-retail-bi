# 📊 Egypt Retail Executive BI Dashboard

**Course:** Business Intelligence & Data Mining (BIDM) – Assignment 3
**Live app:** _paste your Streamlit Cloud link here_
**Screenshot:** _add `screenshot.png` here after you deploy_

## Business Problem
A retail chain with 5 branches (Cairo, Alexandria, Giza, New Capital, Mansoura) wants one place to monitor
revenue, profit margin, marketing return and customer satisfaction, and to find problem areas quickly.

## Dataset
`data/egypt_retail_sales.csv` – 10,518 daily rows (Jan 2025 – Jun 2026).
Columns: Date, Branch, Category, Channel, Orders, Revenue_EGP, Profit_EGP, Marketing_Spend_EGP, Customer_Rating.
> The data is **synthetic** (created with `generate_data.py`) for learning purposes.

## Features
- 4 sidebar filters (Branch, Category, Channel, Date range) = OLAP **slice & dice**, with empty-filter handling
- 4 KPI cards with change vs the previous period
- 4 interactive Plotly charts: dual-axis trend, ranked bar, sunburst drill-down, bubble scatter (marketing ROI)
- Automated insight messages (if / else) and a branch scorecard with sparklines
- Download button for the filtered CSV

## Key Insights (all data)
- Total revenue ≈ EGP 92.97M, profit ≈ EGP 20.67M, overall margin ≈ 22.2%.
- **Cairo** is the biggest branch (≈ 29.3% of revenue).
- **Electronics** gives the most revenue (EGP 45.2M) but a low margin (18.8%); **Beauty & Care** (42%) and **Fashion** (36%) have the best margins.
- **Giza Electronics** in Q1 2026: margin fell to ≈ 13.1% and rating to ≈ 3.61 → needs a supplier-price and warranty review.

## Business Recommendations
1. Audit Giza Electronics (supplier cost, discounts, warranty complaints) before cutting costs across the whole branch.
2. Shift marketing budget toward Fashion and Beauty & Care, which turn sales into more profit.
3. Keep Groceries (12.9% margin) as a traffic driver but review its pricing and promotions.

## Run Locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
1. Push this repo to GitHub.
2. Go to https://share.streamlit.io → Create app → choose repo, branch `main`, file `app.py` → Deploy.

## Project Structure
```
app.py                  main dashboard
generate_data.py        creates the CSV
data/                   dataset
requirements.txt        dependencies
.gitignore              hides .venv, __pycache__, .env
.streamlit/config.toml  dark theme
```

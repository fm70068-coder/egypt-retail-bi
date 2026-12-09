"""Egypt Retail Executive BI Dashboard  (BIDM - Assignment 3)

Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from plotly.subplots import make_subplots
import plotly.graph_objects as go

st.set_page_config(page_title="Egypt Retail BI", page_icon="📊", layout="wide")


# ---------------------------------------------------------------
# 1) Load data (relative path + cache)  -> cloud safe & fast
# ---------------------------------------------------------------
@st.cache_data
def load_data():
    path = Path(__file__).parent / "data" / "egypt_retail_sales.csv"
    data = pd.read_csv(path, parse_dates=["Date"])
    data["Month"] = data["Date"].dt.to_period("M").astype(str)
    return data


df = load_data()

# ---------------------------------------------------------------
# 2) Sidebar filters (OLAP Slice / Dice)
# ---------------------------------------------------------------
st.sidebar.header("🔎 Filters")
branches = st.sidebar.multiselect("Branch", sorted(df["Branch"].unique()), default=sorted(df["Branch"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
channels = st.sidebar.multiselect("Channel", sorted(df["Channel"].unique()), default=sorted(df["Channel"].unique()))
date_range = st.sidebar.date_input(
    "Date range", value=(df["Date"].min().date(), df["Date"].max().date()),
    min_value=df["Date"].min().date(), max_value=df["Date"].max().date(),
)

# date_input returns 1 value while the user is still picking the 2nd date
if len(date_range) != 2:
    st.info("Please choose both a start and an end date.")
    st.stop()

start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
filtered = df[
    df["Branch"].isin(branches)
    & df["Category"].isin(categories)
    & df["Channel"].isin(channels)
    & df["Date"].between(start, end)
]

st.title("📊 Egypt Retail Executive BI Dashboard")
st.caption("Jan 2025 – Jun 2026 • Use the sidebar to slice and dice the data")

# Guard against empty filters (no Python traceback for the user)
if filtered.empty:
    st.warning("No data for the selected filters. Please widen your selection.")
    st.stop()

# ---------------------------------------------------------------
# 3) KPI cards with deltas (compare with the previous period)
# ---------------------------------------------------------------
period_days = (end - start).days + 1
prev_start, prev_end = start - pd.Timedelta(days=period_days), start - pd.Timedelta(days=1)
previous = df[
    df["Branch"].isin(branches)
    & df["Category"].isin(categories)
    & df["Channel"].isin(channels)
    & df["Date"].between(prev_start, prev_end)
]


def totals(data):
    rev, prof = data["Revenue_EGP"].sum(), data["Profit_EGP"].sum()
    margin = prof / rev * 100 if rev else 0
    rating = data["Customer_Rating"].mean() if len(data) else 0
    return rev, prof, margin, rating


rev, prof, margin, rating = totals(filtered)
p_rev, p_prof, p_margin, p_rating = totals(previous)


def pct_change(now, before):
    return f"{(now - before) / before * 100:+.1f}% vs prev. period" if before else None


k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"EGP {rev/1e6:.2f}M", pct_change(rev, p_rev))
k2.metric("Net Profit", f"EGP {prof/1e6:.2f}M", pct_change(prof, p_prof))
k3.metric("Profit Margin", f"{margin:.1f}%", f"{margin - p_margin:+.1f} pts" if p_rev else None)
k4.metric("Avg Rating", f"{rating:.2f} / 5", f"{rating - p_rating:+.2f}" if p_rev else None)

# ---------------------------------------------------------------
# 4) Interactive Plotly visuals
# ---------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📈 Trend", "📊 Comparison", "🎯 Marketing ROI"])

with tab1:
    st.subheader("Monthly Revenue and Profit Margin %")
    monthly = filtered.groupby("Month", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    monthly["Margin_Pct"] = monthly["Profit"] / monthly["Revenue"] * 100
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["Month"], y=monthly["Revenue"], name="Revenue (EGP)", marker_color="#3B82F6"), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Margin_Pct"], name="Margin %", mode="lines+markers",
                             line=dict(color="#10B981", width=3)), secondary_y=True)
    fig.update_layout(hovermode="x unified", template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Revenue by Category (color = Profit Margin %)")
    cat = filtered.groupby("Category", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum")).sort_values("Revenue")
    cat["Margin"] = cat["Profit"] / cat["Revenue"] * 100
    fig2 = px.bar(cat, x="Revenue", y="Category", orientation="h", color="Margin",
                  color_continuous_scale="Tealgrn", text_auto=".3s", template="plotly_dark")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Drill-down: Branch → Category → Channel")
    fig3 = px.sunburst(filtered, path=["Branch", "Category", "Channel"], values="Revenue_EGP", template="plotly_dark")
    st.plotly_chart(fig3, use_container_width=True)

with tab3:
    st.subheader("Marketing Spend vs Revenue (bubble size = Profit)")
    roi = filtered.groupby(["Branch", "Category"], as_index=False).agg(
        Spend=("Marketing_Spend_EGP", "sum"), Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    roi["ROAS"] = roi["Revenue"] / roi["Spend"]
    fig4 = px.scatter(roi, x="Spend", y="Revenue", size="Profit", color="Category",
                      hover_name="Branch", hover_data={"ROAS": ":.1f"}, template="plotly_dark")
    st.plotly_chart(fig4, use_container_width=True)

# ---------------------------------------------------------------
# 5) Automated insight callouts (if / else from Section 3)
# ---------------------------------------------------------------
st.subheader("💡 Automated Insights")
by_branch = filtered.groupby("Branch").agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"), Rating=("Customer_Rating", "mean"))
by_branch["Margin"] = by_branch["Profit"] / by_branch["Revenue"] * 100

top = by_branch["Revenue"].idxmax()
st.success(f"🏆 Top performer: **{top}** with EGP {by_branch.loc[top, 'Revenue']/1e6:.2f}M "
           f"({by_branch.loc[top, 'Revenue'] / rev * 100:.1f}% of revenue).")

worst = by_branch["Rating"].idxmin()
if by_branch.loc[worst, "Rating"] < 4.2 or by_branch["Margin"].min() < 22:  # 22% = our margin target
    low_m = by_branch["Margin"].idxmin()
    st.warning(f"⚠️ Action needed: **{low_m}** margin is {by_branch.loc[low_m, 'Margin']:.1f}% "
               f"and **{worst}** rating is {by_branch.loc[worst, 'Rating']:.2f}. Investigate with the drill-down.")
else:
    st.success("✅ All selected branches meet margin and customer-satisfaction targets.")

# ---------------------------------------------------------------
# 6) Scorecard + filtered CSV download
# ---------------------------------------------------------------
st.subheader("🏆 Branch Scorecard")
score = by_branch.reset_index()
trend = filtered.groupby(["Branch", "Month"])["Revenue_EGP"].sum().groupby("Branch").apply(lambda s: (s.tail(6) / 1e6).round(2).tolist())
score["6-Mo Trend"] = score["Branch"].map(trend)
st.dataframe(
    score, use_container_width=True, hide_index=True,
    column_config={
        "Revenue": st.column_config.ProgressColumn("Revenue (EGP)", format="%.0f", min_value=0, max_value=float(score["Revenue"].max())),
        "Profit": st.column_config.NumberColumn("Profit (EGP)", format="%.0f"),
        "Rating": st.column_config.NumberColumn("CSAT", format="⭐ %.2f"),
        "Margin": st.column_config.NumberColumn("Margin %", format="%.1f"),
        "6-Mo Trend": st.column_config.LineChartColumn("6-Mo Trend (M EGP)"),
    },
)

st.download_button("⬇️ Download filtered data (CSV)", filtered.to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")

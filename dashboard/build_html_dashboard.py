"""Build a self-contained interactive Plotly HTML dashboard for Superstore Sales."""
from __future__ import annotations

import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "superstore_sales.csv")
OUT_HTML = os.path.join(BASE_DIR, "dashboard", "index.html")


def build_dashboard() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)

    monthly = df.groupby("YearMonth", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    reg = df.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    sub = df.groupby("Sub-Category", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Profit", ascending=True)
    seg = df.groupby("Segment", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Monthly Sales & Profit Trend",
            "Regional Sales vs Profit",
            "Sub-Category Profit Performance",
            "Customer Segment Sales Share",
        ),
        specs=[[{"type": "xy"}, {"type": "xy"}], [{"type": "xy"}, {"type": "domain"}]],
        vertical_spacing=0.14,
        horizontal_spacing=0.10,
    )

    fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Sales"], name="Sales", mode="lines+markers", line=dict(color="#1f77b4", width=2.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Profit"], name="Profit", mode="lines+markers", line=dict(color="#2ca02c", width=2.2)), row=1, col=1)

    fig.add_trace(go.Bar(x=reg["Region"], y=reg["Sales"], name="Region Sales", marker_color="#1f77b4"), row=1, col=2)
    fig.add_trace(go.Bar(x=reg["Region"], y=reg["Profit"], name="Region Profit", marker_color="#2ca02c"), row=1, col=2)

    sub_colors = ["#d62728" if p < 0 else "#2ca02c" for p in sub["Profit"]]
    fig.add_trace(go.Bar(y=sub["Sub-Category"], x=sub["Profit"], orientation="h", name="Sub-Cat Profit", marker_color=sub_colors), row=2, col=1)

    fig.add_trace(go.Pie(labels=seg["Segment"], values=seg["Sales"], hole=0.45, name="Segment Sales"), row=2, col=2)

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    margin = (total_profit / total_sales) * 100
    orders = df["Order ID"].nunique()

    fig.update_layout(
        title=dict(
            text=f"<b>Superstore Executive Sales & Profit Dashboard</b><br>"
                 f"<sup>Total Sales: ${total_sales:,.0f} | Total Profit: ${total_profit:,.0f} | "
                 f"Margin: {margin:.2f}% | Orders: {orders:,}</sup>",
            x=0.5,
        ),
        height=850,
        template="plotly_white",
        showlegend=True,
    )
    fig.write_html(OUT_HTML, include_plotlyjs="cdn")
    print(f"Generated interactive dashboard at {OUT_HTML}")


if __name__ == "__main__":
    build_dashboard()

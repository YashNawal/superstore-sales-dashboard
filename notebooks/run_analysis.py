"""Superstore Sales EDA, KPI Calculation, and Chart Generation."""
from __future__ import annotations

import json
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "superstore_sales.csv")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.dpi": 150, "axes.titleweight": "bold", "axes.titlesize": 13})


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Year"] = df["Order Date"].dt.year
    df["Profit Margin %"] = (df["Profit"] / df["Sales"]) * 100

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    overall_margin = (total_profit / total_sales) * 100
    total_orders = df["Order ID"].nunique()
    total_qty = int(df["Quantity"].sum())
    avg_discount = df["Discount"].mean() * 100

    print(f"Total Sales: ${total_sales:,.2f}")
    print(f"Total Profit: ${total_profit:,.2f}")
    print(f"Profit Margin: {overall_margin:.2f}%")
    print(f"Total Orders: {total_orders:,}")
    print(f"Total Quantity: {total_qty:,}")
    print(f"Avg Discount: {avg_discount:.2f}%")

    # 1. KPI Overview + Monthly Sales & Profit Trend
    monthly = df.groupby("YearMonth", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    fig = plt.figure(figsize=(14, 7))
    gs = fig.add_gridspec(2, 4, height_ratios=[0.28, 0.72], hspace=0.35, wspace=0.25)

    kpis = [
        ("Total Sales", f"${total_sales/1e6:.2f}M", "#1f77b4"),
        ("Total Profit", f"${total_profit/1e3:,.1f}K", "#2ca02c"),
        ("Profit Margin", f"{overall_margin:.1f}%", "#ff7f0e"),
        ("Total Orders", f"{total_orders:,}", "#9467bd"),
    ]
    for idx, (label, val, color) in enumerate(kpis):
        ax_kpi = fig.add_subplot(gs[0, idx])
        ax_kpi.set_facecolor("#f8f9fa")
        for spine in ax_kpi.spines.values():
            spine.set_edgecolor("#dee2e6")
            spine.set_linewidth(1.2)
        ax_kpi.text(0.5, 0.62, val, ha="center", va="center", fontsize=20, fontweight="bold", color=color)
        ax_kpi.text(0.5, 0.25, label, ha="center", va="center", fontsize=11, color="#495057")
        ax_kpi.set_xticks([])
        ax_kpi.set_yticks([])

    ax_trend = fig.add_subplot(gs[1, :])
    x = np.arange(len(monthly))
    ax_trend.plot(x, monthly["Sales"], marker="o", linewidth=2.2, color="#1f77b4", label="Monthly Sales ($)")
    ax_trend.fill_between(x, monthly["Sales"], alpha=0.12, color="#1f77b4")
    ax_trend.plot(x, monthly["Profit"], marker="s", linewidth=2.0, color="#2ca02c", label="Monthly Profit ($)")
    ax_trend.set_title("Superstore Executive KPIs & Monthly Sales vs Profit Trend (2022-2025)")
    step = max(1, len(monthly) // 12)
    ax_trend.set_xticks(x[::step])
    ax_trend.set_xticklabels(monthly["YearMonth"].iloc[::step], rotation=30, ha="right")
    ax_trend.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_trend.legend(loc="upper left")
    fig.savefig(os.path.join(ASSETS_DIR, "01_kpi_overview_trend.png"), bbox_inches="tight")
    plt.close(fig)

    # 2. Region & Segment Performance
    reg_df = df.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    seg_df = df.groupby("Segment", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    print("\nRegion Performance:\n", reg_df.to_string(index=False))
    print("\nSegment Performance:\n", seg_df.to_string(index=False))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    w = 0.36
    xr = np.arange(len(reg_df))
    ax1.bar(xr - w/2, reg_df["Sales"], width=w, label="Sales", color="#1f77b4")
    ax1.bar(xr + w/2, reg_df["Profit"], width=w, label="Profit", color="#2ca02c")
    ax1.set_xticks(xr)
    ax1.set_xticklabels(reg_df["Region"])
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax1.set_title("Sales & Profit by Region")
    ax1.legend()

    xs = np.arange(len(seg_df))
    ax2.bar(xs - w/2, seg_df["Sales"], width=w, label="Sales", color="#4c72b0")
    ax2.bar(xs + w/2, seg_df["Profit"], width=w, label="Profit", color="#55a868")
    ax2.set_xticks(xs)
    ax2.set_xticklabels(seg_df["Segment"])
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax2.set_title("Sales & Profit by Customer Segment")
    ax2.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "02_region_segment_performance.png"), bbox_inches="tight")
    plt.close(fig)

    # 3. Category & Sub-Category Profit Performance
    sub_df = df.groupby(["Category", "Sub-Category"], as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    sub_df["Margin %"] = (sub_df["Profit"] / sub_df["Sales"]) * 100
    sub_df = sub_df.sort_values("Profit", ascending=True)
    print("\nSub-Category Performance:\n", sub_df.to_string(index=False))

    fig, ax = plt.subplots(figsize=(12, 6.5))
    colors = ["#d62728" if p < 0 else "#2ca02c" for p in sub_df["Profit"]]
    bars = ax.barh(sub_df["Sub-Category"], sub_df["Profit"], color=colors)
    ax.axvline(0, color="#333333", linewidth=1)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Profit by Sub-Category (Highlighting Loss-Making Lines)")
    ax.set_xlabel("Total Profit ($)")
    for bar, margin in zip(bars, sub_df["Margin %"]):
        x_val = bar.get_width()
        offset = 3000 if x_val >= 0 else -3000
        ha = "left" if x_val >= 0 else "right"
        ax.text(x_val + offset, bar.get_y() + bar.get_height()/2, f"{margin:.1f}%", va="center", ha=ha, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "03_category_subcategory_margin.png"), bbox_inches="tight")
    plt.close(fig)

    # 4. Discount Impact on Profit Margin
    disc_df = df.groupby("Discount", as_index=False).agg(
        Orders=("Order ID", "count"),
        Avg_Profit=("Profit", "mean"),
        Total_Profit=("Profit", "sum"),
        Avg_Margin=("Profit Margin %", "mean"),
    )
    print("\nDiscount Impact:\n", disc_df.to_string(index=False))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    sns.boxplot(data=df, x="Discount", y="Profit Margin %", ax=ax1, palette="coolwarm")
    ax1.axhline(0, color="red", linestyle="--", linewidth=1)
    ax1.set_title("Profit Margin % Distribution by Discount Tier")
    ax1.set_xlabel("Discount Rate")

    bar_colors = ["#2ca02c" if v >= 0 else "#d62728" for v in disc_df["Total_Profit"]]
    ax2.bar([f"{int(d*100)}%" for d in disc_df["Discount"]], disc_df["Total_Profit"], color=bar_colors)
    ax2.axhline(0, color="#333333", linewidth=1)
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax2.set_title("Total Profit by Discount Tier")
    ax2.set_xlabel("Discount Tier")
    fig.tight_layout()
    fig.savefig(os.path.join(ASSETS_DIR, "04_discount_profit_impact.png"), bbox_inches="tight")
    plt.close(fig)

    # Export summary JSON for dashboard & verification
    summary = {
        "total_sales": round(float(total_sales), 2),
        "total_profit": round(float(total_profit), 2),
        "overall_margin_pct": round(float(overall_margin), 2),
        "total_orders": int(total_orders),
        "total_quantity": total_qty,
        "avg_discount_pct": round(float(avg_discount), 2),
    }
    with open(os.path.join(ASSETS_DIR, "kpi_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()

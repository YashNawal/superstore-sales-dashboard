# Superstore Sales & Profit Performance Dashboard

## Problem Statement
Retail executives need visibility into revenue growth, profit margins, regional performance, and discount erosion across product categories. While overall sales volume may look strong, heavy discounting in specific regions or sub-categories can silently erode net profitability. This project analyzes 5,000 Superstore orders (2022–2025) to surface actionable KPIs and margin-recovery opportunities.

## Dataset Source
- **File**: [`data/superstore_sales.csv`](data/superstore_sales.csv)
- **Schema**: 19 columns (`Order ID`, `Order Date`, `Ship Date`, `Ship Mode`, `Customer ID`, `Customer Name`, `Segment`, `City`, `State`, `Region`, `Category`, `Sub-Category`, `Product Name`, `Sales`, `Quantity`, `Discount`, `Profit`)
- **Size**: 5,000 order line items across 750 unique customers, 4 US regions, and 13 sub-categories (generated via [`data/generate_data.py`](data/generate_data.py) modeled on the standard Retail Superstore schema).

## Tools Used
- **Python**: `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`
- **Power BI Ready**: DAX measures ([`dashboard/powerbi_dax_measures.md`](dashboard/powerbi_dax_measures.md)) & Power Query M script ([`dashboard/power_query_steps.m`](dashboard/power_query_steps.m))
- **Interactive Web Dashboard**: Self-contained Plotly HTML dashboard ([`dashboard/index.html`](dashboard/index.html))

## Key Insights

### 1. Executive KPIs & Seasonal Revenue Trend
- **Total Sales**: **$6,484,818.67** | **Total Profit**: **$416,911.20** | **Overall Profit Margin**: **6.43%**
- **Total Orders**: **5,000** | **Total Quantity Sold**: **20,114** | **Average Discount**: **11.02%**
- Sales show strong Q4 (Oct–Dec) seasonality each year, with corresponding profit spikes when discount discipline holds.

![KPI Overview and Monthly Trend](assets/01_kpi_overview_trend.png)

### 2. Regional & Customer Segment Performance
- **West** leads both revenue (**$2,146,971.37**) and profit (**$164,114.05**, 7.64% margin).
- **Central** generates **$1,433,583.58** in sales but only **$65,667.11** in profit (4.58% margin) due to heavier discounting.
- **Consumer** is the largest segment (**$3,396,911.67** sales, **$208,656.87** profit), followed by **Corporate** (**$1,888,009.47**) and **Home Office** (**$1,199,897.53**).

![Region and Segment Performance](assets/02_region_segment_performance.png)

### 3. Category & Sub-Category Margin Drivers
- **Top Profit Driver**: **Copiers** (**$330,123.29** profit, **18.78%** margin) and **Appliances** (**$55,172.10** profit, **10.11%** margin).
- **Loss-Making Sub-Categories**: **Tables** (**-$97,290.31**, **-16.27%** margin) and **Bookcases** (**-$33,064.21**, **-8.85%** margin) drag down Furniture profitability.

![Sub-Category Profit Margin](assets/03_category_subcategory_margin.png)

### 4. Discount Erosion Cliff
- Orders with **0% discount** generate **+$523,692.62** in total profit (**15.92%** average margin).
- Orders with **10% discount** remain profitable (**+$53,778.17**, **6.84%** average margin).
- At **20% discount or higher**, every tier turns net-negative, culminating in **-29.77%** average margin at 50% discount. Capping Furniture & Central region discounts at 10–15% is the single highest-ROI lever.

![Discount Impact on Profit Margin](assets/04_discount_profit_impact.png)

## Folder Structure
```text
superstore-sales-dashboard/
├── assets/                     # High-res dashboard & chart screenshots
├── dashboard/
│   ├── build_html_dashboard.py # Interactive Plotly HTML generator
│   ├── index.html              # Interactive web dashboard
│   ├── powerbi_dax_measures.md # Power BI DAX measures & data model
│   └── power_query_steps.m     # Power BI Power Query M transformations
├── data/
│   ├── generate_data.py        # Dataset generator script
│   └── superstore_sales.csv    # 5,000-row Superstore dataset
├── notebooks/
│   └── run_analysis.py         # EDA & chart generation script
└── README.md
```

## How to Run
```bash
# 1. Install dependencies
pip install pandas numpy matplotlib seaborn plotly

# 2. Generate dataset & run analysis (outputs charts to assets/)
python data/generate_data.py
python notebooks/run_analysis.py

# 3. Rebuild and open interactive HTML dashboard
python dashboard/build_html_dashboard.py
# Open dashboard/index.html in any browser
```

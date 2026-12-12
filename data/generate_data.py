"""Generate a realistic Superstore Sales dataset (5,000 orders, 2022-2025)."""
from __future__ import annotations

import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd


def generate_superstore_data(n_rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    regions = {
        "West": [("Los Angeles", "California"), ("San Francisco", "California"), ("Seattle", "Washington"), ("Denver", "Colorado"), ("Phoenix", "Arizona")],
        "East": [("New York City", "New York"), ("Philadelphia", "Pennsylvania"), ("Boston", "Massachusetts"), ("Newark", "New Jersey"), ("Baltimore", "Maryland")],
        "Central": [("Chicago", "Illinois"), ("Houston", "Texas"), ("Dallas", "Texas"), ("Minneapolis", "Minnesota"), ("Detroit", "Michigan")],
        "South": [("Atlanta", "Georgia"), ("Miami", "Florida"), ("Charlotte", "North Carolina"), ("Nashville", "Tennessee"), ("Richmond", "Virginia")],
    }
    region_weights = [0.32, 0.28, 0.23, 0.17]

    categories = {
        "Technology": {
            "Phones": (220, 950, 0.14),
            "Machines": (400, 1800, 0.08),
            "Accessories": (35, 220, 0.22),
            "Copiers": (600, 2600, 0.26),
        },
        "Furniture": {
            "Chairs": (140, 680, 0.10),
            "Tables": (250, 1100, -0.04),
            "Bookcases": (160, 720, 0.03),
            "Furnishings": (30, 190, 0.16),
        },
        "Office Supplies": {
            "Binders": (15, 160, 0.20),
            "Paper": (12, 95, 0.32),
            "Storage": (45, 340, 0.13),
            "Appliances": (80, 480, 0.18),
            "Supplies": (15, 130, 0.06),
        },
    }

    segments = ["Consumer", "Corporate", "Home Office"]
    segment_weights = [0.51, 0.30, 0.19]

    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    ship_weights = [0.59, 0.20, 0.15, 0.06]
    ship_days_map = {"Standard Class": (4, 7), "Second Class": (2, 4), "First Class": (1, 3), "Same Day": (0, 1)}

    start_date = datetime(2022, 1, 1)
    total_days = (datetime(2025, 12, 31) - start_date).days

    # Create 750 unique customers
    customer_ids = [f"CG-{10000 + i}" for i in range(750)]
    first_names = ["Aarav", "Emma", "Liam", "Priya", "Noah", "Olivia", "Rohan", "Sophia", "Ethan", "Ananya", "Lucas", "Mia", "Vikram", "Ava", "Mason"]
    last_names = ["Sharma", "Johnson", "Patel", "Williams", "Brown", "Verma", "Jones", "Garcia", "Miller", "Mehta", "Davis", "Wilson", "Gupta", "Taylor", "Anderson"]
    customer_map = {
        cid: (f"{rng.choice(first_names)} {rng.choice(last_names)}", rng.choice(segments, p=segment_weights))
        for cid in customer_ids
    }

    rows = []
    cat_names = list(categories.keys())
    cat_weights = [0.22, 0.21, 0.57]
    region_names = list(regions.keys())

    for i in range(n_rows):
        # Seasonal bias: Q4 (Oct-Dec) has higher order volume
        day_offset = int(rng.integers(0, total_days))
        order_date = start_date + timedelta(days=day_offset)
        if order_date.month in (10, 11, 12) and rng.random() < 0.35:
            pass
        elif rng.random() < 0.20:
            # Shift some orders into Q4 for realistic retail seasonality
            q4_day = int(rng.integers(274, 365))
            order_date = datetime(order_date.year, 1, 1) + timedelta(days=q4_day)

        ship_mode = rng.choice(ship_modes, p=ship_weights)
        d_min, d_max = ship_days_map[ship_mode]
        ship_date = order_date + timedelta(days=int(rng.integers(d_min, d_max + 1)))

        cid = rng.choice(customer_ids)
        cname, segment = customer_map[cid]

        region = rng.choice(region_names, p=region_weights)
        city, state = regions[region][int(rng.integers(0, len(regions[region])))]

        cat = rng.choice(cat_names, p=cat_weights)
        subcats = list(categories[cat].keys())
        subcat = rng.choice(subcats)
        low_p, high_p, base_margin = categories[cat][subcat]

        unit_price = float(rng.uniform(low_p, high_p))
        qty = int(rng.integers(1, 8))
        # Central region & Furniture tend to get heavier discounts
        if region == "Central" or cat == "Furniture":
            discount = float(rng.choice([0.0, 0.1, 0.2, 0.3, 0.4, 0.5], p=[0.35, 0.15, 0.25, 0.12, 0.08, 0.05]))
        else:
            discount = float(rng.choice([0.0, 0.1, 0.2, 0.3], p=[0.55, 0.18, 0.20, 0.07]))

        gross_sales = unit_price * qty
        sales = round(gross_sales * (1.0 - discount), 2)
        # Profit margin drops sharply with discount
        effective_margin = base_margin - (discount * 0.85) + float(rng.normal(0, 0.05))
        profit = round(sales * effective_margin, 2)

        rows.append({
            "Order ID": f"US-{order_date.year}-{100000 + i}",
            "Order Date": order_date.strftime("%Y-%m-%d"),
            "Ship Date": ship_date.strftime("%Y-%m-%d"),
            "Ship Mode": ship_mode,
            "Customer ID": cid,
            "Customer Name": cname,
            "Segment": segment,
            "Country": "United States",
            "City": city,
            "State": state,
            "Region": region,
            "Product ID": f"{cat[:3].upper()}-{subcat[:2].upper()}-{1000 + (i % 350)}",
            "Category": cat,
            "Sub-Category": subcat,
            "Product Name": f"{subcat} Pro Model {100 + (i % 90)}",
            "Sales": sales,
            "Quantity": qty,
            "Discount": discount,
            "Profit": profit,
        })

    df = pd.DataFrame(rows).sort_values("Order Date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    df = generate_superstore_data()
    out_path = os.path.join(out_dir, "superstore_sales.csv")
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} rows to {out_path}")

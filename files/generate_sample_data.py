"""
data/generate_sample_data.py
Generates realistic synthetic automobile sales data for testing the EDA agent.
"""
import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

# ── Constants ─────────────────────────────────────────────────────────────────
N_RECORDS = 5000

BRANDS = {
    "Toyota":  ["Camry", "Corolla", "RAV4", "Highlander", "Fortuner"],
    "Honda":   ["City", "Civic", "CR-V", "WR-V", "Amaze"],
    "Hyundai": ["Creta", "i20", "Verna", "Venue", "Alcazar"],
    "Maruti":  ["Swift", "Dzire", "Baleno", "Brezza", "Ertiga"],
    "Kia":     ["Seltos", "Sonet", "Carens", "EV6", "Carnival"],
    "Tata":    ["Nexon", "Punch", "Harrier", "Safari", "Altroz"],
}

SEGMENTS = {
    "Camry": "Sedan", "Corolla": "Sedan", "RAV4": "SUV",
    "Highlander": "SUV", "Fortuner": "SUV",
    "City": "Sedan", "Civic": "Sedan", "CR-V": "SUV",
    "WR-V": "Crossover", "Amaze": "Sedan",
    "Creta": "SUV", "i20": "Hatchback", "Verna": "Sedan",
    "Venue": "SUV", "Alcazar": "SUV",
    "Swift": "Hatchback", "Dzire": "Sedan", "Baleno": "Hatchback",
    "Brezza": "SUV", "Ertiga": "MPV",
    "Seltos": "SUV", "Sonet": "SUV", "Carens": "MPV",
    "EV6": "Electric", "Carnival": "MPV",
    "Nexon": "SUV", "Punch": "Crossover", "Harrier": "SUV",
    "Safari": "SUV", "Altroz": "Hatchback",
}

BASE_PRICES = {
    "Camry": 4500000, "Corolla": 2000000, "RAV4": 4000000,
    "Highlander": 5500000, "Fortuner": 4800000,
    "City": 1400000, "Civic": 1900000, "CR-V": 3200000,
    "WR-V": 1300000, "Amaze": 800000,
    "Creta": 1500000, "i20": 800000, "Verna": 1100000,
    "Venue": 900000, "Alcazar": 2000000,
    "Swift": 650000, "Dzire": 750000, "Baleno": 700000,
    "Brezza": 1000000, "Ertiga": 900000,
    "Seltos": 1300000, "Sonet": 800000, "Carens": 1500000,
    "EV6": 6000000, "Carnival": 3500000,
    "Nexon": 900000, "Punch": 650000, "Harrier": 2400000,
    "Safari": 2800000, "Altroz": 700000,
}

REGIONS    = ["North", "South", "East", "West", "Central"]
FUEL_TYPES = ["Petrol", "Diesel", "CNG", "Electric", "Hybrid"]
TRANS      = ["Manual", "Automatic", "CVT", "DCT"]
COLORS     = ["White", "Silver", "Black", "Red", "Blue", "Grey", "Brown"]

SALESPEOPLE = [f"SP_{str(i).zfill(3)}" for i in range(1, 41)]

def generate_sales_data() -> pd.DataFrame:
    records = []
    dates   = pd.date_range("2022-01-01", "2024-12-31", freq="D")

    for _ in range(N_RECORDS):
        brand    = np.random.choice(list(BRANDS.keys()))
        model    = np.random.choice(BRANDS[brand])
        segment  = SEGMENTS[model]
        base_px  = BASE_PRICES[model]

        # Seasonal price variation
        sale_date = np.random.choice(dates)
        month      = sale_date.month
        season_mult = 1.0 + 0.08 * np.sin((month - 3) * np.pi / 6)  # peak Mar–Sep

        unit_price  = base_px * season_mult * np.random.uniform(0.95, 1.05)
        discount    = np.random.choice([0, 2, 3, 5, 7, 10, 12, 15],
                                       p=[0.2, 0.2, 0.15, 0.15, 0.1, 0.1, 0.05, 0.05])
        units_sold  = np.random.randint(1, 5)
        revenue     = units_sold * unit_price * (1 - discount / 100)

        fuel = np.random.choice(FUEL_TYPES,
                                p=[0.45, 0.3, 0.1, 0.07, 0.08])
        if segment == "Electric":
            fuel = "Electric"

        records.append({
            "sale_date":       sale_date.date(),
            "region":          np.random.choice(REGIONS,
                               p=[0.25, 0.25, 0.15, 0.25, 0.10]),
            "salesperson":     np.random.choice(SALESPEOPLE),
            "car_brand":       brand,
            "car_model":       model,
            "car_segment":     segment,
            "units_sold":      units_sold,
            "unit_price":      round(unit_price, 2),
            "discount_pct":    discount,
            "revenue":         round(revenue, 2),
            "customer_age":    int(np.random.normal(38, 10).clip(22, 70)),
            "customer_gender": np.random.choice(["Male", "Female"],
                                                p=[0.65, 0.35]),
            "fuel_type":       fuel,
            "transmission":    np.random.choice(TRANS,
                               p=[0.35, 0.35, 0.15, 0.15]),
            "color":           np.random.choice(COLORS),
            "inventory_days":  int(np.random.exponential(18).clip(1, 90)),
        })

    df = pd.DataFrame(records)
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df = df.sort_values("sale_date").reset_index(drop=True)

    # Inject ~2% anomalies (unusually high revenue)
    anomaly_idx = np.random.choice(df.index, size=int(N_RECORDS * 0.02), replace=False)
    df.loc[anomaly_idx, "revenue"] *= np.random.uniform(3, 6, size=len(anomaly_idx))

    return df


if __name__ == "__main__":
    out_path = Path(__file__).parent / "automobile_sales.csv"
    df = generate_sales_data()
    df.to_csv(out_path, index=False)
    print(f"✅ Generated {len(df):,} records → {out_path}")
    print(df.head())
    print(f"\nColumns: {list(df.columns)}")
    print(f"Date range: {df['sale_date'].min()} → {df['sale_date'].max()}")
    print(f"Total revenue: ₹{df['revenue'].sum():,.0f}")

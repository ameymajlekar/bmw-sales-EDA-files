"""
utils/data_loader.py
Loads, validates, and preprocesses automobile sales CSV data.
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from config import DATA_FILE, EXPECTED_COLUMNS, DATE_COLUMN, VERBOSE


def log(msg: str):
    if VERBOSE:
        print(f"[DataLoader] {msg}")


def load_data(filepath: str = DATA_FILE) -> pd.DataFrame:
    """Load CSV and return a clean DataFrame."""
    path = Path(filepath)
    if not path.exists():
        sys.exit(f"❌  Data file not found: {filepath}\n"
                 f"   Run: python data/generate_sample_data.py")

    log(f"Loading data from {filepath} …")
    df = pd.read_csv(filepath, parse_dates=[DATE_COLUMN])

    # ── Basic validation ──────────────────────────────────────────────────────
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        log(f"⚠️  Missing expected columns: {missing}  (continuing with available columns)")

    # ── Type coercion ─────────────────────────────────────────────────────────
    if DATE_COLUMN in df.columns:
        df[DATE_COLUMN] = pd.to_datetime(df[DATE_COLUMN], errors="coerce")

    numeric_cols = ["units_sold", "unit_price", "discount_pct",
                    "revenue", "customer_age", "inventory_days"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # ── Drop fully empty rows ─────────────────────────────────────────────────
    before = len(df)
    df.dropna(how="all", inplace=True)
    log(f"Dropped {before - len(df)} fully-empty rows.")

    # ── Derived columns ───────────────────────────────────────────────────────
    if DATE_COLUMN in df.columns:
        df["year"]    = df[DATE_COLUMN].dt.year
        df["month"]   = df[DATE_COLUMN].dt.month
        df["quarter"] = df[DATE_COLUMN].dt.quarter
        df["month_name"] = df[DATE_COLUMN].dt.strftime("%b")

    if "unit_price" in df.columns and "discount_pct" in df.columns:
        df["effective_price"] = df["unit_price"] * (1 - df["discount_pct"] / 100)

    log(f"✅  Loaded {len(df):,} rows × {len(df.columns)} columns.")
    return df


def data_summary(df: pd.DataFrame) -> dict:
    """Return a compact meta-summary of the dataset."""
    summary = {
        "n_rows":       len(df),
        "n_cols":       len(df.columns),
        "columns":      list(df.columns),
        "dtypes":       {c: str(t) for c, t in df.dtypes.items()},
        "missing_pct":  (df.isnull().mean() * 100).round(2).to_dict(),
        "date_range":   None,
    }
    if DATE_COLUMN in df.columns:
        summary["date_range"] = {
            "start": str(df[DATE_COLUMN].min().date()),
            "end":   str(df[DATE_COLUMN].max().date()),
        }
    return summary

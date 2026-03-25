"""
agents/eda_agent.py
EDA Agent – performs statistical analysis on automobile sales data
and returns a structured JSON summary consumed by the Insight Agent.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import LabelEncoder
from pathlib import Path

from config import (TOP_N, OUTLIER_ZSCORE_THRESHOLD, CORRELATION_THRESHOLD,
                    VERBOSE, SAVE_INTERMEDIATE, INSIGHTS_JSON)


def log(msg: str):
    if VERBOSE:
        print(f"[EDA Agent] {msg}")


# ── Helper ─────────────────────────────────────────────────────────────────────
def safe_json(obj):
    """Make numpy types JSON-serializable."""
    if isinstance(obj, (np.integer,)):      return int(obj)
    if isinstance(obj, (np.floating,)):     return round(float(obj), 4)
    if isinstance(obj, (np.ndarray,)):      return obj.tolist()
    if isinstance(obj, pd.Timestamp):       return str(obj.date())
    return obj


def to_json_safe(d: dict) -> dict:
    return json.loads(json.dumps(d, default=safe_json))


# ── Sub-analysis functions ─────────────────────────────────────────────────────

def revenue_trends(df: pd.DataFrame) -> dict:
    log("  → Revenue trends …")
    monthly = (df.groupby(["year", "month"])["revenue"]
                 .sum().reset_index()
                 .rename(columns={"revenue": "total_revenue"}))
    monthly["period"] = monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)

    quarterly = (df.groupby(["year", "quarter"])["revenue"]
                   .sum().reset_index())

    yoy = df.groupby("year")["revenue"].sum().to_dict()

    # Growth rate (last full year vs previous)
    years = sorted(yoy.keys())
    yoy_growth = {}
    for i in range(1, len(years)):
        prev, curr = years[i-1], years[i]
        if yoy[prev] > 0:
            yoy_growth[f"{prev}→{curr}"] = round((yoy[curr] - yoy[prev]) / yoy[prev] * 100, 2)

    return {
        "monthly_revenue":   monthly[["period", "total_revenue"]].to_dict(orient="records"),
        "quarterly_revenue": quarterly.to_dict(orient="records"),
        "yearly_revenue":    yoy,
        "yoy_growth_pct":    yoy_growth,
        "peak_month":        monthly.loc[monthly["total_revenue"].idxmax(), "period"],
        "low_month":         monthly.loc[monthly["total_revenue"].idxmin(), "period"],
    }


def top_performers(df: pd.DataFrame, n: int = TOP_N) -> dict:
    log("  → Top performers …")
    result = {}

    for col in ["car_model", "car_brand", "region", "salesperson"]:
        if col not in df.columns:
            continue
        grp = (df.groupby(col)
                 .agg(total_revenue=("revenue", "sum"),
                      units_sold=("units_sold", "sum"),
                      avg_discount=("discount_pct", "mean"))
                 .sort_values("total_revenue", ascending=False)
                 .head(n)
                 .reset_index())
        result[f"top_{col}s"] = grp.to_dict(orient="records")

    # Bottom performers (by revenue)
    if "region" in df.columns:
        bottom_regions = (df.groupby("region")["revenue"]
                            .sum().sort_values().head(3).to_dict())
        result["bottom_regions"] = bottom_regions

    return result


def pricing_analysis(df: pd.DataFrame) -> dict:
    log("  → Pricing analysis …")
    result = {}

    if "discount_pct" in df.columns and "revenue" in df.columns:
        discount_bins = pd.cut(df["discount_pct"],
                               bins=[-1, 0, 5, 10, 15, 100],
                               labels=["0%", "1-5%", "6-10%", "11-15%", ">15%"])
        disc_rev = df.groupby(discount_bins)["revenue"].agg(["sum", "mean", "count"])
        result["revenue_by_discount_band"] = disc_rev.to_dict()

        # Correlation: discount vs revenue per unit
        if len(df) > 30:
            corr, p = stats.pearsonr(
                df["discount_pct"].fillna(0),
                df["revenue"].fillna(0) / df["units_sold"].fillna(1)
            )
            result["discount_revenue_correlation"] = round(corr, 4)
            result["correlation_p_value"]          = round(p, 6)

    if "car_model" in df.columns and "unit_price" in df.columns:
        price_by_model = (df.groupby("car_model")["unit_price"]
                            .agg(["mean", "min", "max"])
                            .round(0).to_dict())
        result["price_stats_by_model"] = price_by_model

    return result


def customer_segmentation(df: pd.DataFrame) -> dict:
    log("  → Customer segmentation …")
    result = {}

    if "customer_age" in df.columns:
        df["age_group"] = pd.cut(df["customer_age"],
                                 bins=[0, 30, 40, 50, 60, 100],
                                 labels=["<30", "30-40", "40-50", "50-60", "60+"])
        age_rev = df.groupby("age_group")["revenue"].agg(["sum", "count"]).to_dict()
        result["revenue_by_age_group"] = age_rev

    if "customer_gender" in df.columns:
        gender_rev = df.groupby("customer_gender")["revenue"].sum().to_dict()
        result["revenue_by_gender"] = gender_rev

    for col in ["fuel_type", "transmission", "car_segment"]:
        if col in df.columns:
            grp = df.groupby(col)["revenue"].agg(["sum", "count"]).to_dict()
            result[f"revenue_by_{col}"] = grp

    return result


def outlier_detection(df: pd.DataFrame) -> dict:
    log("  → Outlier detection …")
    result = {}
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    outliers_summary = {}
    for col in numeric_cols:
        if df[col].dropna().empty:
            continue
        z = np.abs(stats.zscore(df[col].dropna()))
        n_outliers = (z > OUTLIER_ZSCORE_THRESHOLD).sum()
        if n_outliers > 0:
            outliers_summary[col] = int(n_outliers)

    result["outlier_counts_per_column"]   = outliers_summary
    result["outlier_zscore_threshold"]    = OUTLIER_ZSCORE_THRESHOLD

    # Top revenue outliers
    if "revenue" in df.columns:
        z_rev = np.abs(stats.zscore(df["revenue"].dropna()))
        outlier_rows = df[df.index.isin(df["revenue"].dropna().index)][z_rev > OUTLIER_ZSCORE_THRESHOLD]
        if not outlier_rows.empty:
            cols = [c for c in ["sale_date", "car_model", "region", "revenue", "salesperson"] if c in outlier_rows.columns]
            result["top_revenue_outliers"] = (
                outlier_rows[cols].sort_values("revenue", ascending=False).head(10).to_dict(orient="records")
            )

    return result


def correlation_matrix(df: pd.DataFrame) -> dict:
    log("  → Correlation matrix …")
    numeric_df = df.select_dtypes(include=np.number).drop(
        columns=["year", "month", "quarter"], errors="ignore"
    )
    if numeric_df.shape[1] < 2:
        return {}

    corr = numeric_df.corr()
    # Find strong correlations (excluding self-correlation)
    strong_pairs = []
    cols = corr.columns.tolist()
    for i, c1 in enumerate(cols):
        for c2 in cols[i+1:]:
            val = corr.loc[c1, c2]
            if abs(val) >= CORRELATION_THRESHOLD:
                strong_pairs.append({"col1": c1, "col2": c2, "correlation": round(val, 4)})

    strong_pairs.sort(key=lambda x: abs(x["correlation"]), reverse=True)
    return {"strong_correlations": strong_pairs}


def inventory_analysis(df: pd.DataFrame) -> dict:
    log("  → Inventory analysis …")
    result = {}
    if "inventory_days" not in df.columns:
        return result

    result["avg_inventory_days"]  = round(df["inventory_days"].mean(), 1)
    result["max_inventory_days"]  = int(df["inventory_days"].max())

    slow_movers_threshold = 45
    if "car_model" in df.columns:
        slow = (df[df["inventory_days"] > slow_movers_threshold]
                  .groupby("car_model")
                  .size()
                  .sort_values(ascending=False)
                  .head(10)
                  .to_dict())
        result["slow_moving_models"] = slow

    return result


def descriptive_stats(df: pd.DataFrame) -> dict:
    log("  → Descriptive statistics …")
    num_df = df.select_dtypes(include=np.number)
    desc   = num_df.describe().round(2)
    return {"descriptive_stats": desc.to_dict()}


# ── Main EDA function ──────────────────────────────────────────────────────────

def run_eda(df: pd.DataFrame) -> dict:
    """
    Run full EDA pipeline and return a structured JSON-serializable dict.
    """
    log("Starting EDA pipeline …")

    eda_results = {
        "dataset_info": {
            "n_rows":     len(df),
            "n_cols":     len(df.columns),
            "date_range": {
                "start": str(df["sale_date"].min().date()) if "sale_date" in df.columns else "N/A",
                "end":   str(df["sale_date"].max().date()) if "sale_date" in df.columns else "N/A",
            },
            "missing_values": df.isnull().sum().to_dict(),
        },
        "revenue_trends":       revenue_trends(df),
        "top_performers":       top_performers(df),
        "pricing_analysis":     pricing_analysis(df),
        "customer_segmentation": customer_segmentation(df),
        "outlier_detection":    outlier_detection(df),
        "correlation_analysis": correlation_matrix(df),
        "inventory_analysis":   inventory_analysis(df),
        "descriptive_stats":    descriptive_stats(df),
    }

    eda_results = to_json_safe(eda_results)

    if SAVE_INTERMEDIATE:
        Path(INSIGHTS_JSON).parent.mkdir(parents=True, exist_ok=True)
        with open(INSIGHTS_JSON.replace(".json", "_raw_eda.json"), "w") as f:
            json.dump(eda_results, f, indent=2, default=str)
        log(f"Saved raw EDA → {INSIGHTS_JSON.replace('.json','_raw_eda.json')}")

    log("✅  EDA complete.")
    return eda_results

"""
utils/visualizer.py
Generates Plotly charts from EDA results and saves them as PNG images.
"""
import os
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

from config import CHARTS_DIR, VERBOSE

Path(CHARTS_DIR).mkdir(parents=True, exist_ok=True)


def log(msg: str):
    if VERBOSE:
        print(f"[Visualizer] {msg}")


PALETTE = ["#1a1a2e", "#16213e", "#0f3460", "#e94560",
           "#533483", "#2b9348", "#f77f00", "#fcbf49"]


def save_fig(fig, name: str):
    path = os.path.join(CHARTS_DIR, f"{name}.png")
    fig.write_image(path, width=900, height=450, scale=2)
    log(f"  Saved → {path}")
    return path


def chart_monthly_revenue(eda: dict) -> str:
    data = eda.get("revenue_trends", {}).get("monthly_revenue", [])
    if not data:
        return ""
    df = pd.DataFrame(data)
    fig = px.line(df, x="period", y="total_revenue",
                  title="Monthly Revenue Trend",
                  labels={"total_revenue": "Revenue (₹)", "period": "Month"},
                  color_discrete_sequence=[PALETTE[3]])
    fig.update_layout(template="plotly_dark", title_font_size=16)
    return save_fig(fig, "monthly_revenue")


def chart_top_models(eda: dict) -> str:
    data = eda.get("top_performers", {}).get("top_car_models", [])
    if not data:
        return ""
    df = pd.DataFrame(data).head(10)
    fig = px.bar(df, x="total_revenue", y="car_model", orientation="h",
                 title="Top 10 Car Models by Revenue",
                 color="total_revenue",
                 color_continuous_scale="Reds",
                 labels={"total_revenue": "Revenue (₹)", "car_model": "Model"})
    fig.update_layout(template="plotly_dark", yaxis={"categoryorder": "total ascending"})
    return save_fig(fig, "top_models")


def chart_revenue_by_region(eda: dict) -> str:
    data = eda.get("top_performers", {}).get("top_regions", [])
    if not data:
        return ""
    df = pd.DataFrame(data)
    fig = px.pie(df, values="total_revenue", names="region",
                 title="Revenue Share by Region",
                 color_discrete_sequence=PALETTE)
    fig.update_layout(template="plotly_dark")
    return save_fig(fig, "revenue_by_region")


def chart_discount_impact(eda: dict) -> str:
    bands = eda.get("pricing_analysis", {}).get("revenue_by_discount_band", {})
    if not bands:
        return ""
    revenue_data = bands.get("sum", {})
    count_data   = bands.get("count", {})
    df = pd.DataFrame({
        "band":    list(revenue_data.keys()),
        "revenue": list(revenue_data.values()),
        "count":   list(count_data.values()),
    })
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=df["band"], y=df["revenue"],
                         name="Revenue", marker_color=PALETTE[3]), secondary_y=False)
    fig.add_trace(go.Scatter(x=df["band"], y=df["count"],
                             name="# Sales", mode="lines+markers",
                             marker_color=PALETTE[6]), secondary_y=True)
    fig.update_layout(title_text="Discount Band vs Revenue & Sales Volume",
                      template="plotly_dark")
    return save_fig(fig, "discount_impact")


def chart_customer_age(eda: dict) -> str:
    data = eda.get("customer_segmentation", {}).get("revenue_by_age_group", {})
    rev  = data.get("sum", {})
    cnt  = data.get("count", {})
    if not rev:
        return ""
    df = pd.DataFrame({"age_group": list(rev.keys()),
                       "revenue":   list(rev.values()),
                       "count":     list(cnt.values())})
    fig = px.bar(df, x="age_group", y="revenue",
                 color="count",
                 title="Revenue by Customer Age Group",
                 labels={"revenue": "Revenue (₹)", "age_group": "Age Group"},
                 color_continuous_scale="Blues")
    fig.update_layout(template="plotly_dark")
    return save_fig(fig, "customer_age")


def chart_fuel_type(eda: dict) -> str:
    data = eda.get("customer_segmentation", {}).get("revenue_by_fuel_type", {})
    rev  = data.get("sum", {})
    if not rev:
        return ""
    df = pd.DataFrame({"fuel": list(rev.keys()), "revenue": list(rev.values())})
    fig = px.bar(df, x="fuel", y="revenue",
                 title="Revenue by Fuel Type",
                 color="fuel",
                 color_discrete_sequence=PALETTE)
    fig.update_layout(template="plotly_dark", showlegend=False)
    return save_fig(fig, "fuel_type")


def generate_all_charts(eda: dict) -> dict:
    """Run all chart generators and return {chart_name: file_path}."""
    log("Generating charts …")
    charts = {
        "monthly_revenue":    chart_monthly_revenue(eda),
        "top_models":         chart_top_models(eda),
        "revenue_by_region":  chart_revenue_by_region(eda),
        "discount_impact":    chart_discount_impact(eda),
        "customer_age":       chart_customer_age(eda),
        "fuel_type":          chart_fuel_type(eda),
    }
    charts = {k: v for k, v in charts.items() if v}   # drop empty
    log(f"✅  {len(charts)} charts generated.")
    return charts

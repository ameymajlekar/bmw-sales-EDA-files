"""
config.py – Central configuration for the Automobile Sales EDA Agent
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Anthropic API ─────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL       = "claude-sonnet-4-20250514"   # Sonnet 4 – best for analysis
MAX_TOKENS         = 4096

# ── Data ──────────────────────────────────────────────────────────────────────
DATA_FILE          = "data/automobile_sales.csv"   # Path to your sales CSV
DATE_COLUMN        = "sale_date"
REVENUE_COLUMN     = "revenue"
QUANTITY_COLUMN    = "units_sold"

# Columns expected in the CSV (adjust to match your real data)
EXPECTED_COLUMNS = [
    "sale_date", "region", "salesperson", "car_model", "car_brand",
    "car_segment", "units_sold", "unit_price", "discount_pct",
    "revenue", "customer_age", "customer_gender", "fuel_type",
    "transmission", "color", "inventory_days"
]

# ── EDA Settings ──────────────────────────────────────────────────────────────
OUTLIER_ZSCORE_THRESHOLD = 3.0    # z-score threshold for outlier detection
TOP_N                    = 10     # Top N items in rankings
CORRELATION_THRESHOLD    = 0.3    # Minimum correlation to report

# ── Output ────────────────────────────────────────────────────────────────────
OUTPUT_DIR         = "outputs"
REPORT_FILE        = "outputs/sales_report.html"
CHARTS_DIR         = "outputs/charts"
INSIGHTS_JSON      = "outputs/insights.json"

# ── Agent Behavior ────────────────────────────────────────────────────────────
VERBOSE            = True          # Print agent progress to console
SAVE_INTERMEDIATE  = True          # Save EDA JSON before sending to Claude

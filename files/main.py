"""
main.py – Automobile Sales AI EDA Agent
Entry point: orchestrates all agents and utilities in sequence.

Usage:
    python main.py                     # uses default data file from config
    python main.py --data my_file.csv  # custom CSV
    python main.py --no-charts         # skip chart generation
"""
import argparse
import json
import sys
from pathlib import Path

import config  # must be first so env vars are loaded


def parse_args():
    parser = argparse.ArgumentParser(description="Automobile Sales AI EDA Agent")
    parser.add_argument("--data",      default=config.DATA_FILE,
                        help="Path to sales CSV file")
    parser.add_argument("--no-charts", action="store_true",
                        help="Skip chart generation")
    parser.add_argument("--no-claude", action="store_true",
                        help="Skip Claude API calls (EDA only)")
    return parser.parse_args()


def step(n: int, msg: str):
    print(f"\n{'='*60}")
    print(f"  STEP {n}: {msg}")
    print(f"{'='*60}")


def main():
    args = parse_args()
    config.DATA_FILE = args.data

    print("\n🚗  AUTOMOBILE SALES AI EDA AGENT")
    print("   Powered by Claude API + Python\n")

    if not config.ANTHROPIC_API_KEY and not args.no_claude:
        sys.exit("❌  ANTHROPIC_API_KEY is not set.\n"
                 "   Export it: export ANTHROPIC_API_KEY='sk-ant-...'")

    # ── STEP 1: Load Data ──────────────────────────────────────────────────────
    step(1, "Loading & validating sales data")
    from utils.data_loader import load_data, data_summary
    df = load_data(args.data)
    summary = data_summary(df)
    print(f"   Rows: {summary['n_rows']:,}  |  Columns: {summary['n_cols']}")
    if summary["date_range"]:
        print(f"   Period: {summary['date_range']['start']} → {summary['date_range']['end']}")

    # ── STEP 2: EDA Agent ──────────────────────────────────────────────────────
    step(2, "Running EDA Agent (statistical analysis)")
    from agents.eda_agent import run_eda
    eda_results = run_eda(df)
    print(f"   Yearly revenue: { {k: f'₹{v:,.0f}' for k, v in eda_results['revenue_trends']['yearly_revenue'].items()} }")

    # ── STEP 3: Charts ─────────────────────────────────────────────────────────
    charts = {}
    if not args.no_charts:
        step(3, "Generating visualizations")
        try:
            from utils.visualizer import generate_all_charts
            charts = generate_all_charts(eda_results)
        except ImportError as e:
            print(f"   ⚠️  Chart generation skipped: {e}")

    # ── STEP 4: Insight Agent ──────────────────────────────────────────────────
    insights = {}
    if not args.no_claude:
        step(4, "Insight Agent → Claude API")
        from agents.insight_agent import run_insight_agent
        insights = run_insight_agent(eda_results)

        Path(config.INSIGHTS_JSON).parent.mkdir(parents=True, exist_ok=True)
        with open(config.INSIGHTS_JSON, "w") as f:
            json.dump(insights, f, indent=2, default=str)
        print(f"   Health score: {insights.get('health_score')}/100")

    # ── STEP 5: Suggestion Agent ───────────────────────────────────────────────
    suggestions = {}
    if not args.no_claude and insights:
        step(5, "Suggestion Agent → Claude API")
        from agents.suggestion_agent import run_suggestion_agent
        suggestions = run_suggestion_agent(insights)

        sugg_path = config.INSIGHTS_JSON.replace(".json", "_suggestions.json")
        with open(sugg_path, "w") as f:
            json.dump(suggestions, f, indent=2, default=str)
        print(f"   Top 3 priorities: {suggestions.get('top_3_priorities', [])}")

    # ── STEP 6: Build Report ───────────────────────────────────────────────────
    step(6, "Building HTML report")
    from utils.report_builder import build_report
    report_path = build_report(eda_results, insights, suggestions, charts)

    print(f"\n{'='*60}")
    print(f"  ✅  DONE!")
    print(f"{'='*60}")
    print(f"  📄  Report  → {report_path}")
    print(f"  📊  Charts  → {config.CHARTS_DIR}/")
    print(f"  🧠  Insights→ {config.INSIGHTS_JSON}")
    print()


if __name__ == "__main__":
    main()

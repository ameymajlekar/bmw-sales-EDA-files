"""
utils/report_builder.py
Builds a styled HTML report from EDA results, insights, suggestions, and charts.
"""
import base64
import json
from pathlib import Path
from datetime import datetime
from config import REPORT_FILE, VERBOSE


def log(msg: str):
    if VERBOSE:
        print(f"[ReportBuilder] {msg}")


def _img_b64(path: str) -> str:
    """Encode image as base64 data URI."""
    try:
        with open(path, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    except Exception:
        return ""


def _priority_badge(p: str) -> str:
    colors = {"HIGH": "#e94560", "MEDIUM": "#f77f00", "LOW": "#2b9348"}
    c = colors.get(p.upper(), "#888")
    return f'<span style="background:{c};color:#fff;padding:2px 8px;border-radius:12px;font-size:0.75rem;font-weight:700">{p}</span>'


def _insight_list(items: list) -> str:
    if not items:
        return "<p style='color:#888'>No insights available.</p>"
    rows = ""
    for item in items:
        icon = "✅" if "✅" in item else ("⚠️" if "⚠️" in item else ("🔴" if "🔴" in item else "•"))
        clean = item.replace("✅", "").replace("⚠️", "").replace("🔴", "").strip()
        rows += f"<li><span style='margin-right:6px'>{icon}</span>{clean}</li>"
    return f"<ul style='padding-left:1.2em;line-height:2'>{rows}</ul>"


def _suggestion_cards(items: list) -> str:
    if not items:
        return ""
    html = ""
    for s in items:
        badge = _priority_badge(s.get("priority", "MEDIUM"))
        html += f"""
        <div style="background:#1e1e2e;border-left:4px solid #e94560;
                    padding:12px 16px;margin-bottom:10px;border-radius:4px">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px">
            {badge}
            <strong style="color:#f0f0f0">{s.get('action','')}</strong>
          </div>
          <div style="color:#aaa;font-size:0.88rem">
            📈 Expected impact: {s.get('expected_impact','')}
          </div>
        </div>"""
    return html


SECTION_NAMES = {
    "revenue_performance":           "💰 Revenue Performance",
    "product_brand_analysis":        "🚗 Product & Brand Analysis",
    "regional_performance":          "🗺️ Regional Performance",
    "sales_team_performance":        "👥 Sales Team Performance",
    "customer_behavior":             "🧑‍🤝‍🧑 Customer Behavior",
    "pricing_discount_effectiveness":"🏷️ Pricing & Discount Effectiveness",
    "inventory_health":              "📦 Inventory Health",
    "anomalies_risks":               "⚠️ Anomalies & Risks",
}

SUGG_NAMES = {
    "inventory_management":  "📦 Inventory Management",
    "pricing_strategy":      "🏷️ Pricing Strategy",
    "regional_focus":        "🗺️ Regional Focus",
    "sales_coaching":        "🎯 Sales Coaching & Incentives",
    "campaign_timing":       "📅 Campaign Timing",
    "customer_targeting":    "🧑 Customer Targeting",
    "quick_wins":            "⚡ Quick Wins (< 30 days)",
    "strategic_initiatives": "🚀 Strategic Initiatives (3-6 months)",
}


def build_report(eda: dict, insights: dict, suggestions: dict, charts: dict):
    log("Building HTML report …")

    health = insights.get("health_score", "N/A")
    hcolor = "#2b9348" if isinstance(health, int) and health >= 70 else \
             "#f77f00" if isinstance(health, int) and health >= 50 else "#e94560"

    exec_sum = insights.get("executive_summary", "")
    top3     = suggestions.get("top_3_priorities", [])
    kpis     = suggestions.get("kpis_to_track", [])

    # ── Charts HTML ────────────────────────────────────────────────────────────
    charts_html = ""
    chart_titles = {
        "monthly_revenue":   "Monthly Revenue Trend",
        "top_models":        "Top Car Models by Revenue",
        "revenue_by_region": "Revenue by Region",
        "discount_impact":   "Discount Impact on Revenue",
        "customer_age":      "Revenue by Customer Age",
        "fuel_type":         "Revenue by Fuel Type",
    }
    for key, path in charts.items():
        b64 = _img_b64(path)
        if b64:
            charts_html += f"""
            <div style="margin-bottom:32px">
              <h3 style="color:#ccc;margin-bottom:8px">{chart_titles.get(key, key)}</h3>
              <img src="{b64}" style="width:100%;border-radius:8px;border:1px solid #333">
            </div>"""

    # ── Insights HTML ──────────────────────────────────────────────────────────
    insights_html = ""
    for key, title in SECTION_NAMES.items():
        items = insights.get("insights", {}).get(key, [])
        insights_html += f"""
        <div style="margin-bottom:28px">
          <h3 style="color:#e94560;border-bottom:1px solid #333;padding-bottom:6px">{title}</h3>
          {_insight_list(items)}
        </div>"""

    # ── Suggestions HTML ───────────────────────────────────────────────────────
    suggestions_html = ""
    for key, title in SUGG_NAMES.items():
        items = suggestions.get("suggestions", {}).get(key, [])
        if items:
            suggestions_html += f"""
            <div style="margin-bottom:28px">
              <h3 style="color:#f77f00;border-bottom:1px solid #333;padding-bottom:6px">{title}</h3>
              {_suggestion_cards(items)}
            </div>"""

    # ── KPI Table ──────────────────────────────────────────────────────────────
    kpi_rows = "".join(
        f"<tr><td>{k['kpi']}</td><td><strong>{k['target']}</strong></td><td>{k['timeline']}</td></tr>"
        for k in kpis
    ) if kpis else "<tr><td colspan='3'>No KPIs defined.</td></tr>"

    kpi_table = f"""
    <table style="width:100%;border-collapse:collapse;margin-top:12px">
      <thead>
        <tr style="background:#1e1e2e">
          <th style="padding:10px;text-align:left;color:#aaa">KPI</th>
          <th style="padding:10px;text-align:left;color:#aaa">Target</th>
          <th style="padding:10px;text-align:left;color:#aaa">Timeline</th>
        </tr>
      </thead>
      <tbody>{kpi_rows}</tbody>
    </table>"""

    top3_html = "".join(
        f'<li style="margin-bottom:8px;color:#f0f0f0">{p}</li>' for p in top3
    )

    # ── Full HTML ──────────────────────────────────────────────────────────────
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Automobile Sales EDA Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: #0d0d1a;
    color: #c0c0d0;
    line-height: 1.6;
  }}
  .header {{
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
    padding: 48px 64px;
    border-bottom: 3px solid #e94560;
  }}
  .header h1 {{ font-size: 2.4rem; color: #fff; letter-spacing: -0.5px; }}
  .header p  {{ color: #8888aa; margin-top: 6px; }}
  .badge {{
    display: inline-block;
    background: {hcolor};
    color: #fff;
    font-size: 1.4rem;
    font-weight: 700;
    padding: 8px 20px;
    border-radius: 50px;
    margin-top: 16px;
  }}
  .container {{ max-width: 1100px; margin: 0 auto; padding: 48px 32px; }}
  .section {{
    background: #13132a;
    border-radius: 12px;
    padding: 32px;
    margin-bottom: 36px;
    border: 1px solid #1e1e3a;
  }}
  .section h2 {{
    color: #fff;
    font-size: 1.4rem;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  ul {{ list-style: none; }}
  td {{ padding: 10px 12px; border-bottom: 1px solid #1e1e3a; }}
  tbody tr:hover {{ background: #1a1a2e; }}
  .top3 {{
    background: #0f3460;
    border-radius: 8px;
    padding: 20px 24px;
    margin-bottom: 20px;
  }}
  .top3 h3 {{ color: #fcbf49; margin-bottom: 12px; }}
  footer {{
    text-align: center;
    padding: 24px;
    color: #444;
    font-size: 0.85rem;
    border-top: 1px solid #1e1e3a;
    margin-top: 32px;
  }}
</style>
</head>
<body>

<div class="header">
  <h1>🚗 Automobile Sales – AI EDA Report</h1>
  <p>Generated on {datetime.now().strftime("%B %d, %Y at %H:%M")}</p>
  <div class="badge">Business Health Score: {health}/100</div>
</div>

<div class="container">

  <!-- Executive Summary -->
  <div class="section">
    <h2>📋 Executive Summary</h2>
    <p style="font-size:1.05rem;line-height:1.8;color:#d0d0e8">{exec_sum}</p>
  </div>

  <!-- Charts -->
  <div class="section">
    <h2>📊 Visual Analysis</h2>
    {charts_html if charts_html else "<p style='color:#888'>No charts available.</p>"}
  </div>

  <!-- Insights -->
  <div class="section">
    <h2>🔍 EDA Insights</h2>
    {insights_html}
  </div>

  <!-- Suggestions -->
  <div class="section">
    <h2>💡 Sales Team Recommendations</h2>

    <div class="top3">
      <h3>🏆 Top 3 Priorities</h3>
      <ol style="padding-left:1.2em;line-height:2;color:#f0f0f0">{top3_html}</ol>
    </div>

    {suggestions_html}
  </div>

  <!-- KPI Tracker -->
  <div class="section">
    <h2>📈 KPIs to Track</h2>
    {kpi_table}
  </div>

</div>

<footer>Generated by Automobile Sales AI EDA Agent &nbsp;|&nbsp; Powered by Claude API</footer>
</body>
</html>"""

    Path(REPORT_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

    log(f"✅  Report saved → {REPORT_FILE}")
    return REPORT_FILE

"""
agents/insight_agent.py
Insight Agent – sends the EDA results to Claude API and extracts
structured natural-language insights about the automobile sales data.
"""
import json
import anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, MAX_TOKENS, VERBOSE


def log(msg: str):
    if VERBOSE:
        print(f"[Insight Agent] {msg}")


SYSTEM_PROMPT = """You are a Senior Data Analyst specializing in the automobile industry.
You receive a JSON summary of EDA results from automobile sales data.

Your job is to interpret the data and produce clear, precise insights organized under these headings:
1. Revenue Performance
2. Product & Brand Analysis
3. Regional Performance
4. Sales Team Performance
5. Customer Behavior
6. Pricing & Discount Effectiveness
7. Inventory Health
8. Key Anomalies & Risks

Rules:
- Be specific and cite numbers/percentages from the data.
- Avoid vague statements; every insight must be actionable or diagnostic.
- Use ✅ for positive findings, ⚠️ for warnings, and 🔴 for critical issues.
- Return your response as a JSON object with this structure:
{
  "insights": {
    "revenue_performance": ["insight 1", "insight 2", ...],
    "product_brand_analysis": [...],
    "regional_performance": [...],
    "sales_team_performance": [...],
    "customer_behavior": [...],
    "pricing_discount_effectiveness": [...],
    "inventory_health": [...],
    "anomalies_risks": [...]
  },
  "executive_summary": "2-3 sentence overall summary",
  "health_score": <integer 1-100 overall business health score>
}
Return ONLY the JSON object. No markdown fences, no preamble.
"""


def run_insight_agent(eda_results: dict) -> dict:
    """
    Send EDA results to Claude and receive structured insights.
    Returns parsed insight dict.
    """
    log("Sending EDA results to Claude API …")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    # Summarise large arrays to stay within token limits
    eda_trimmed = _trim_for_context(eda_results)

    user_message = (
        "Here is the EDA JSON from our automobile sales dataset:\n\n"
        + json.dumps(eda_trimmed, indent=2, default=str)
        + "\n\nPlease analyze and return the structured JSON insights."
    )

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=MAX_TOKENS,
        messages=[{"role": "user", "content": user_message}],
        system=SYSTEM_PROMPT,
    )

    raw_text = response.content[0].text.strip()
    log("Received response from Claude.")

    # Clean and parse
    raw_text = raw_text.strip("```json").strip("```").strip()
    insights = json.loads(raw_text)

    log(f"✅  Insights parsed. Health score: {insights.get('health_score', 'N/A')}/100")
    return insights


def _trim_for_context(eda: dict) -> dict:
    """Keep token count manageable by trimming large lists."""
    import copy
    trimmed = copy.deepcopy(eda)

    # Keep only first 12 monthly entries
    try:
        trimmed["revenue_trends"]["monthly_revenue"] = \
            trimmed["revenue_trends"]["monthly_revenue"][:12]
    except (KeyError, TypeError):
        pass

    # Keep only top 5 for each performer list
    for key in trimmed.get("top_performers", {}):
        if isinstance(trimmed["top_performers"][key], list):
            trimmed["top_performers"][key] = trimmed["top_performers"][key][:5]

    # Remove huge outlier row dumps
    try:
        del trimmed["outlier_detection"]["top_revenue_outliers"]
    except KeyError:
        pass

    return trimmed

"""
agents/suggestion_agent.py
Suggestion Agent – generates specific, prioritised action items
for the automobile sales team based on insights from the Insight Agent.
"""
import json
import anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, MAX_TOKENS, VERBOSE


def log(msg: str):
    if VERBOSE:
        print(f"[Suggestion Agent] {msg}")


SYSTEM_PROMPT = """You are a Sales Strategy Consultant for the automobile industry.
You receive structured insights from an EDA analysis of automobile sales data.

Generate a prioritized list of concrete, actionable recommendations for the sales team.
Organize suggestions into exactly these categories:

1. Inventory Management – what to stock, what to reduce
2. Pricing Strategy – optimal discounts, price positioning
3. Regional Focus – where to expand or pull back
4. Sales Coaching & Incentives – how to improve underperforming reps
5. Marketing Campaign Timing – best windows for promotions
6. Customer Targeting – which segments to focus on
7. Quick Wins (< 30 days) – things the team can do immediately
8. Strategic Initiatives (3-6 months) – longer-term changes

Return a JSON object with this exact structure:
{
  "suggestions": {
    "inventory_management": [
      {"priority": "HIGH|MEDIUM|LOW", "action": "...", "expected_impact": "..."}
    ],
    "pricing_strategy": [...],
    "regional_focus": [...],
    "sales_coaching": [...],
    "campaign_timing": [...],
    "customer_targeting": [...],
    "quick_wins": [...],
    "strategic_initiatives": [...]
  },
  "top_3_priorities": ["...", "...", "..."],
  "kpis_to_track": [
    {"kpi": "...", "target": "...", "timeline": "..."}
  ]
}

Be extremely specific. Reference actual models, regions, or patterns from the insights.
Return ONLY the JSON object.
"""


def run_suggestion_agent(insights: dict) -> dict:
    """
    Generate sales team action items from Claude-derived insights.
    """
    log("Generating sales team suggestions via Claude API …")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    user_message = (
        "Here are the data insights from our automobile sales EDA:\n\n"
        + json.dumps(insights, indent=2, default=str)
        + "\n\nGenerate prioritized, actionable suggestions for our sales team."
    )

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=MAX_TOKENS,
        messages=[{"role": "user", "content": user_message}],
        system=SYSTEM_PROMPT,
    )

    raw_text = response.content[0].text.strip()
    raw_text = raw_text.strip("```json").strip("```").strip()

    suggestions = json.loads(raw_text)
    log(f"✅  Generated suggestions. Top 3: {suggestions.get('top_3_priorities', [])}")
    return suggestions

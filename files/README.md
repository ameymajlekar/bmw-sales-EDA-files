# 🚗 Automobile Sales AI EDA Agent

An intelligent multi-agent system that performs Exploratory Data Analysis (EDA) on automobile sales data and generates actionable suggestions for the sales team.

---

## 📁 Project Structure

```
auto_eda_agent/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── config.py                    # Configuration & API keys
├── main.py                      # Entry point – run the full pipeline
│
├── data/
│   └── generate_sample_data.py  # Generate synthetic automobile sales data
│
├── agents/
│   ├── eda_agent.py             # EDA Agent – performs statistical analysis
│   ├── insight_agent.py         # Insight Agent – interprets EDA results
│   └── suggestion_agent.py      # Suggestion Agent – generates sales recommendations
│
├── utils/
│   ├── data_loader.py           # Load & validate sales data
│   ├── visualizer.py            # Generate charts and plots
│   └── report_builder.py        # Build final HTML/PDF report
│
├── outputs/                     # Generated reports, charts, insights
└── notebooks/
    └── eda_walkthrough.ipynb    # Jupyter notebook walkthrough
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Your Anthropic API Key
```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

### 3. Generate Sample Data (or bring your own CSV)
```bash
python data/generate_sample_data.py
```

### 4. Run the Full Agent Pipeline
```bash
python main.py
```

### 5. View Report
Open `outputs/sales_report.html` in your browser.

---

## 🤖 Agent Architecture

```
Sales CSV Data
      │
      ▼
┌─────────────┐
│  EDA Agent  │  ← Analyzes distributions, trends, correlations, outliers
└──────┬──────┘
       │  structured JSON summary
       ▼
┌──────────────┐
│ Insight Agent│  ← Interprets findings via Claude API
└──────┬───────┘
       │  natural language insights
       ▼
┌────────────────┐
│Suggestion Agent│  ← Generates specific sales team action items
└──────┬─────────┘
       │
       ▼
  HTML Report + Charts
```

---

## 📊 What the EDA Agent Analyzes

- **Revenue trends** – Monthly/quarterly/yearly patterns
- **Top performers** – Best selling models, regions, salespeople
- **Customer segmentation** – Demographics and purchase patterns
- **Pricing analysis** – Discount impact, price elasticity
- **Inventory insights** – Stock vs. demand mismatches
- **Outlier detection** – Anomalous sales or returns
- **Correlation analysis** – What factors drive conversions

---

## 💡 Suggestion Categories

The Suggestion Agent outputs actionable items for:
1. **Inventory Management** – Which models to stock more/less
2. **Pricing Strategy** – Optimal discount ranges
3. **Regional Focus** – Underperforming territories
4. **Sales Coaching** – Patterns from top performers
5. **Campaign Timing** – Best months/seasons to run promotions

---

## 🛠️ Customization

Edit `config.py` to:
- Point to your own CSV data file
- Adjust which analyses to run
- Tune the Claude model and prompt style
- Set output formats (HTML, PDF, JSON)

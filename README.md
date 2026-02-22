# Finance AI Dashboard

An AI-powered financial analysis dashboard built with Streamlit that automatically processes business financial data and delivers CFO-level insights with interactive visualizations.

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-red?style=flat-square)
![Claude AI](https://img.shields.io/badge/AI-Claude%20Sonnet-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Overview

Upload a CSV file with your financial data, ask questions in plain English, and instantly get a professional financial analysis — complete with KPI metrics, AI-generated insights, and interactive charts.

**Perfect for:** Small business owners, finance managers, and entrepreneurs who need professional financial analysis without a full-time CFO.

---

## Features

- **CSV Upload & Auto-Validation** — Intelligent column detection, data cleaning, and format normalization
- **Financial KPI Metrics** — Instant display of Revenue, Expenses, Net Profit, and Profit Margin
- **AI-Powered Q&A** — Ask natural language questions about your data, powered by Claude (Anthropic)
- **Smart Visualizations** — AI-generated Plotly charts tailored to your dataset
- **Dark Mode UI** — Clean, professional dark theme with gradient styling
- **Sample Data Included** — Three ready-to-use CSV files covering P&L, budget variance, and detailed transactions

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| AI | Anthropic Claude API |
| Report Export | WeasyPrint, Jinja2 |
| Data Validation | Pydantic |
| Excel Export | openpyxl |
| Environment | python-dotenv |

---

## Project Structure

```
AIDashboard/
│
├── app.py                              # Main Streamlit application
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variable template
├── README.md                           # This file
│
├── modules/                            # Core business logic
│   ├── finance_data_processor.py       # CSV loading, validation, cleaning
│   ├── finance_profiler.py             # KPI calculation and financial metrics
│   ├── finance_ai_analyzer.py          # Claude AI integration and analysis
│   ├── finance_visualizer.py           # AI-driven chart generation
│   ├── comparison_engine.py            # Time period / category comparisons
│   ├── report_generator.py             # PDF / HTML report creation
│   └── __init__.py
│
├── utils/                              # Utility helpers
│   ├── finance_prompts.py              # Finance-specific AI prompt templates
│   ├── chart_suggester.py              # Chart type selection logic
│   ├── helpers.py                      # General utility functions
│   └── __init__.py
│
├── sample_data/                        # Sample financial datasets
│   ├── generate_samples.py             # Script to regenerate sample CSVs
│   ├── README.md                       # Sample data documentation
│   └── output/
│       ├── sample_monthly_pl_summary.csv
│       ├── sample_budget_variance_report.csv
│       └── sample_business_finance_detailed.csv
│
├── templates/
│   └── report_template.html            # Jinja2 HTML report template
│
└── .streamlit/
    └── config.toml                     # Streamlit UI configuration
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Anthropic API key — [get one here](https://console.anthropic.com/)

### Installation

**1. Clone the repository:**
```bash
git clone https://github.com/your-username/AIDashboard.git
cd AIDashboard
```

**2. Create and activate a virtual environment:**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies:**
```bash
pip install -r requirements.txt
```

**4. Configure your API key:**
```bash
# Copy the template
cp .env.example .env

# Open .env and add your key
ANTHROPIC_API_KEY=your_api_key_here
```

**5. Run the dashboard:**
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## Usage

### Quick Start with Sample Data

Sample data is already included in `sample_data/output/`. Upload any of these files to try the dashboard immediately:

| File | Description |
|---|---|
| `sample_monthly_pl_summary.csv` | Monthly P&L summary with revenue and expense categories |
| `sample_budget_variance_report.csv` | Quarterly actuals vs. budget comparison |
| `sample_business_finance_detailed.csv` | Transaction-level business finance detail |

To regenerate or customize the sample data:
```bash
cd sample_data
python generate_samples.py
```

### CSV Data Format

The dashboard auto-detects column names. Your CSV should include:

**Required:**

| Column Type | Accepted Names |
|---|---|
| Date / Period | `date`, `month`, `period`, `year` |
| Amount | `amount`, `actual`, `revenue`, `expense`, `value` |
| Category | `category`, `department`, `subcategory`, `type` |

**Optional (unlock additional analysis):**

| Column | Purpose |
|---|---|
| `budget` | Enables budget vs. actual variance analysis |
| `transaction_type` | Classifies rows as Income or Expense |
| `description` | Transaction-level detail |
| `notes` | Additional context |

### Example Prompts

Once your data is loaded, try asking:

```
Analyze overall profitability and identify cost-saving opportunities
Compare Q1 vs Q4 revenue and expenses
Which departments are over budget?
What are the biggest expense categories?
Show revenue trends over time
Analyze marketing expenses and their impact
```

---

## Deployment (Streamlit Cloud)

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo
3. Set your `ANTHROPIC_API_KEY` in **App settings → Secrets**:
   ```toml
   ANTHROPIC_API_KEY = "your_api_key_here"
   ```
4. Deploy — Streamlit Cloud will install dependencies automatically from `requirements.txt`

---

## How It Compares

| Feature | Finance AI Dashboard | Power BI / Tableau | ChatGPT / Claude |
|---|---|---|---|
| No setup or data modeling | ✅ | ❌ | ✅ |
| Natural language interface | ✅ | ❌ | ✅ |
| Interactive visualizations | ✅ | ✅ | ❌ |
| Finance-specific analysis | ✅ | ❌ | ❌ |
| Downloadable reports | ✅ | ✅ | ❌ |
| Free & self-hostable | ✅ | ❌ | ❌ |

---

## Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push and open a pull request


## Acknowledgments

- AI powered by [Claude](https://anthropic.com) from Anthropic
- Charts by [Plotly](https://plotly.com)
- UI framework by [Streamlit](https://streamlit.io)

## 📬 Connect

Feel free to connect with me on [LinkedIn](https://www.linkedin.com/in/yash-shah-97a595175/) or raise an issue if you have suggestions or questions!

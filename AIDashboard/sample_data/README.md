# Sample Financial Data

This directory contains realistic sample financial data for testing the Finance AI Dashboard.

## Quick Start

To generate sample CSV files:

```bash
python generate_samples.py
```

This will create 3 CSV files in the `output/` directory.

## Business Profile

The sample data represents **TechSupply Co.**, a fictional B2B company:

- **Industry:** Office supplies & tech accessories
- **Business Model:** B2B sales (70% products, 30% services)
- **Size:** 15-20 employees
- **Annual Revenue:** ~$2.4M
- **Net Margin:** 12-16% (healthy small business)
- **Time Period:** 2023-2024 (24 months of data)

## Generated Files

### File 1: `sample_business_finance_detailed.csv`

**Transaction-level detail for 2024 (12 months)**

- **Rows:** 550-600 transactions
- **Format:** One row per transaction
- **Use Case:** Detailed analysis, drill-down into specific expenses

**Columns:**
- `date` - Transaction date (YYYY-MM-DD)
- `department` - Sales, Marketing, Operations, Admin
- `category` - Revenue, COGS, Salaries, Advertising, etc.
- `subcategory` - Detailed classification
- `budget` - Budgeted amount
- `actual` - Actual amount spent/received
- `transaction_type` - Income or Expense
- `description` - Transaction description
- `notes` - Additional context

**Sample Row:**
```csv
2024-03-15,Sales,Revenue,Product Sales,52000,54500,Income,Office furniture bundle sale,Strong Q1
```

**Key Patterns:**
- Revenue has slight seasonal variation (Q4 spike, summer dip)
- Fixed costs (salaries, rent) are exact to budget
- Variable costs (marketing, travel) have realistic variance
- Occasional expenses (equipment, trade shows) at realistic intervals

---

### File 2: `sample_monthly_pl_summary.csv`

**Monthly P&L summary for 24 months (Jan 2023 - Dec 2024)**

- **Rows:** 24 monthly summaries
- **Format:** One row per month
- **Use Case:** Trend analysis, year-over-year comparison, executive dashboard

**Columns:**
- `month` - Month (YYYY-MM)
- `month_name` - Month name (e.g., "January 2024")
- `total_revenue` - Total monthly revenue
- `product_revenue` - Revenue from products (70%)
- `service_revenue` - Revenue from services (30%)
- `cogs` - Cost of goods sold
- `gross_profit` - Revenue - COGS
- `gross_margin_pct` - Gross profit as % of revenue
- `marketing_expense` - Marketing spend
- `salaries` - Total salary expenses
- `rent`, `utilities`, `insurance`, `software` - Infrastructure costs
- `professional_services` - Legal, accounting
- `office_supplies` - Office expense
- `travel` - Business travel
- `equipment` - Equipment purchases
- `events` - Trade shows, events
- `total_operating_expenses` - Sum of all operating expenses
- `operating_profit` - Gross profit - operating expenses
- `operating_margin_pct` - Operating profit as % of revenue
- `net_profit` - Final profit
- `net_margin_pct` - Net profit as % of revenue

**Sample Row:**
```csv
2024-03,March 2024,203600,142520,61080,59856,143744,70.60,24950,77750,8000,2400,2000,3100,1500,550,0,5200,125450,18294,8.98,18294,8.98
```

**Key Metrics (2024 Annual):**
- Total Revenue: $2.44M
- Net Profit: $315K
- Net Margin: 12.88%
- Gross Margin: 70.60%

---

### File 3: `sample_budget_variance_report.csv`

**Quarterly budget vs actual variance analysis for 2024**

- **Rows:** 80-90 variance records
- **Format:** One row per category per quarter
- **Use Case:** Budget performance analysis, identifying over/under budget areas

**Columns:**
- `quarter` - Q1-Q4 2024
- `department` - Department name
- `category` - Category name
- `subcategory` - Subcategory name
- `transaction_type` - Income or Expense
- `budget` - Quarterly budget
- `actual` - Quarterly actual
- `variance` - Actual - Budget
- `variance_pct` - Variance as % of budget
- `status` - Over Budget / Under Budget / On Budget / Above Target / Below Target

**Sample Row:**
```csv
Q1 2024,Marketing,Advertising,Digital Ads - Google,Expense,22500,25650,3150,14.00,Over Budget
```

**Variance Patterns:**
- **Marketing:** Typically 10-15% over budget (aggressive growth strategy)
- **Salaries:** Always on budget (fixed costs)
- **Travel:** Usually 10-20% under budget (conservative spending)
- **Revenue:** Slight overperformance (~2% above target)

---

## Data Integrity

All generated files pass the following integrity checks:

✅ **Accounting Balance:** Revenue - Expenses = Profit (exact)
✅ **COGS Percentage:** 40-45% of product revenue (29-30% of total revenue)
✅ **Net Margin:** 10-18% (target: 12-16%)
✅ **No Negative Revenues:** All income transactions are positive
✅ **Realistic Variance:** Budget variance averages < 10%
✅ **Transaction Count:** 500-700 transactions per year

## Using the Sample Data

### Basic Analysis
Upload `sample_business_finance_detailed.csv` and try:
- "Analyze profitability and identify cost savings"
- "Show me expense breakdown by category"
- "Which months had the highest revenue?"

### Time Comparison
Upload `sample_monthly_pl_summary.csv` and try:
- "Compare 2023 vs 2024 performance"
- "Show revenue trends over time"
- "When was profitability highest?"

### Budget Analysis
Upload `sample_budget_variance_report.csv` and try:
- "Which categories are most over budget?"
- "Show me budget performance by quarter"
- "Where are we saving money vs budget?"

## Data Format Requirements

### For Your Own Data

To use your own CSV files with the dashboard:

**Minimum Required Columns:**
1. **Date/Period:** `date`, `month`, `period`, or similar
2. **Amount:** `amount`, `actual`, `revenue`, `expense`, or similar
3. **Category:** `category`, `department`, `type`, or similar

**Recommended Columns:**
- `budget` - Enables budget variance analysis
- `transaction_type` - "Income" or "Expense" for automatic classification
- `description` - Provides context for AI analysis
- `notes` - Additional details

**Flexible Column Names:**
The dashboard auto-detects column names, so you can use variations like:
- Date: `date`, `transaction_date`, `period`, `month`
- Amount: `amount`, `actual`, `value`, `total`
- Category: `category`, `department`, `subcategory`, `type`
- Budget: `budget`, `budgeted`, `planned`

**Data Types:**
- Dates: YYYY-MM-DD, YYYY-MM, or any standard date format
- Amounts: Numeric (no currency symbols in raw data, but OK in uploaded CSV)
- Categories: Text (auto-cleaned and standardized)

## Customizing Sample Data

To generate different sample data, edit `generate_samples.py`:

**Adjust Business Profile:**
```python
ANNUAL_REVENUE = 2_400_000  # Change revenue
MONTHLY_BASE_REVENUE = 200_000  # Change monthly base
EMPLOYEES = 18  # Change employee count
```

**Modify Cost Structure:**
```python
COGS_PCT = 0.42  # Change COGS percentage
FIXED_COSTS = {...}  # Adjust fixed costs
VARIABLE_COSTS = {...}  # Adjust variable costs
```

**Change Seasonality:**
```python
SEASONAL_MULTIPLIERS = {
    'Jan': 0.95,  # Adjust seasonal patterns
    'Feb': 0.93,
    # ...
}
```

**Adjust Variance Patterns:**
```python
VARIANCE_PATTERNS = {
    'marketing': {'mean': 0.14, 'std': 0.05},  # More/less variance
    # ...
}
```

Then regenerate:
```bash
python generate_samples.py
```

## Troubleshooting

### Issue: "Transaction count out of range"
**Solution:** Increase/decrease the number of transactions per month in the generation logic

### Issue: "COGS percentage out of range"
**Solution:** Adjust `COGS_PCT` constant or `PRODUCT_REVENUE_PCT` to change the mix

### Issue: "Net margin out of range"
**Solution:** Reduce `FIXED_COSTS` (especially salaries) or increase `MONTHLY_BASE_REVENUE`

### Issue: Business showing a loss
**Solution:** Expenses are too high. Reduce:
- `FIXED_COSTS['salaries_core']` and `FIXED_COSTS['salaries_sales']`
- Trade show costs
- Equipment purchases
- Or increase `ANNUAL_REVENUE`

## Sample Data Statistics (2024)

```
REVENUE:
  Total Annual Revenue: $2,443,216.92
  Average Monthly Revenue: $203,601.41
  Product Revenue: $1,710,251.87 (70.0%)
  Service Revenue: $732,965.05 (30.0%)

PROFITABILITY:
  Gross Profit: $1,724,911.15
  Gross Margin: 70.60%
  Net Profit: $314,802.09
  Net Margin: 12.65%

MAJOR EXPENSES:
  COGS: $718,305.77 (29.4%)
  Salaries: $852,000.00 (34.9%)
  Marketing: $299,676.14 (12.3%)
  Rent: $96,000.00 (3.9%)
```

## Questions?

If you have questions about the sample data or need help customizing it:
1. Check the comments in `generate_samples.py`
2. Review the business profile constants at the top of the file
3. Run the script and review the integrity check output
4. Open an issue on GitHub

---

**Generated with realistic patterns for small business finance testing**

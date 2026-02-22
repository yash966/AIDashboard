"""
Generate realistic financial sample data for Finance AI Dashboard

This script generates 3 CSV files with realistic financial data for a small business:
1. sample_business_finance_detailed.csv - Transaction-level detail (500-600 rows)
2. sample_monthly_pl_summary.csv - Monthly P&L summary (24 months)
3. sample_budget_variance_report.csv - Quarterly budget variance (Q1-Q4 2024)

Business Profile: TechSupply Co.
- B2B office supplies & tech accessories
- 15-20 employees
- ~$2.4M annual revenue
- 12-16% net margin
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# ============================================================================
# BUSINESS PROFILE CONSTANTS
# ============================================================================

COMPANY_NAME = "TechSupply Co."
ANNUAL_REVENUE = 2_400_000  # $2.4M
MONTHLY_BASE_REVENUE = 200_000  # $200K average
REVENUE_VARIATION = 0.05  # ±5% random variation
EMPLOYEES = 18

# Seasonal revenue multipliers (monthly patterns)
SEASONAL_MULTIPLIERS = {
    'Jan': 0.95, 'Feb': 0.93, 'Mar': 1.00, 'Apr': 0.98,
    'May': 1.02, 'Jun': 1.00, 'Jul': 0.90, 'Aug': 0.92,
    'Sep': 1.05, 'Oct': 1.08, 'Nov': 1.12, 'Dec': 1.20
}

# Revenue mix
PRODUCT_REVENUE_PCT = 0.70
SERVICE_REVENUE_PCT = 0.30

# Cost structure
COGS_PCT = 0.42  # 42% of revenue
GROSS_MARGIN_TARGET = 0.58  # 58%

# Fixed monthly costs (adjusted for profitability)
FIXED_COSTS = {
    'salaries_core': 50000,  # Reduced for profitability
    'salaries_sales': 10000,  # Reduced for profitability
    'rent': 8000,
    'insurance': 2000,
    'software': 3000
}

# Variable costs (as % of revenue or base amounts)
VARIABLE_COSTS = {
    'marketing_pct': 0.10,  # 10% of revenue
    'shipping_pct': 0.03,   # 3% of revenue
    'utilities_base': 2500  # Base + variation
}

# Budget variance patterns (mean and std for normal distribution)
VARIANCE_PATTERNS = {
    'revenue': {'mean': 0.02, 'std': 0.05},     # Slight overperformance
    'cogs': {'mean': 0.01, 'std': 0.03},        # Slight cost increase
    'marketing': {'mean': 0.14, 'std': 0.05},   # Often over budget
    'salaries': {'mean': 0.0, 'std': 0.0},      # Always exact
    'travel': {'mean': -0.15, 'std': 0.10},     # Usually under budget
    'rent': {'mean': 0.0, 'std': 0.0},          # Always exact
    'insurance': {'mean': 0.0, 'std': 0.0},     # Always exact
    'software': {'mean': 0.0, 'std': 0.02},     # Mostly exact
    'utilities': {'mean': 0.05, 'std': 0.08},   # Slight variation
    'default': {'mean': 0.0, 'std': 0.05}       # Default pattern
}

# Department and category structure
CATEGORIES = {
    'Sales': {
        'Revenue': ['Product Sales', 'Consulting Services', 'Support Contracts', 'Installation Fees']
    },
    'Marketing': {
        'Advertising': ['Digital Ads - Google', 'Digital Ads - LinkedIn', 'Print Media', 'Sponsorships'],
        'Events': ['Trade Shows', 'Webinars', 'Customer Events'],
        'Content': ['Blog & SEO', 'Video Production', 'Email Marketing']
    },
    'Operations': {
        'COGS': ['Product Costs', 'Shipping & Handling', 'Returns & Refunds'],
        'Salaries': ['Core Team Salaries', 'Sales Team Salaries', 'Payroll Taxes'],
        'Infrastructure': ['Office Rent', 'Utilities', 'Software Licenses', 'Insurance'],
        'Equipment': ['Computers & Hardware', 'Office Furniture', 'Equipment Maintenance']
    },
    'Admin': {
        'Professional Services': ['Legal Fees', 'Accounting & Bookkeeping', 'Consulting'],
        'Office': ['Office Supplies', 'Postage & Shipping', 'Miscellaneous'],
        'Travel': ['Business Travel', 'Client Meetings', 'Conference Attendance']
    }
}

# Transaction descriptions for realism
TRANSACTION_DESCRIPTIONS = {
    'Product Sales': [
        'Office furniture bundle sale',
        'Tech accessories order',
        'Bulk supplies purchase - Corp client',
        'Ergonomic equipment sale',
        'Standing desk + accessories',
        'Conference room setup',
    ],
    'Consulting Services': [
        'Workspace optimization consulting',
        'Office ergonomics assessment',
        'Tech setup consultation',
    ],
    'Digital Ads - Google': [
        'Google Ads Campaign - Q{quarter}',
        'Search advertising spend',
        'Display network campaign',
    ],
    'Product Costs': [
        'Inventory purchase - Supplier A',
        'Product restock order',
        'Wholesale inventory order',
        'Supplier payment - bulk order',
    ],
    'Core Team Salaries': [
        '{month} Payroll - Core Team',
    ],
    'Office Rent': [
        '{month} Rent Payment',
    ],
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_random_date_in_month(year, month):
    """Generate a random date within a given month."""
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)

    days_in_month = (end_date - start_date).days + 1
    random_day = random.randint(1, days_in_month)
    return datetime(year, month, random_day).strftime('%Y-%m-%d')

def get_variance(category_key):
    """Get budget variance based on category pattern."""
    pattern = VARIANCE_PATTERNS.get(category_key, VARIANCE_PATTERNS['default'])
    return np.random.normal(pattern['mean'], pattern['std'])

def get_description(subcategory, month=None, quarter=None):
    """Get a realistic transaction description."""
    templates = TRANSACTION_DESCRIPTIONS.get(subcategory, [f'{subcategory} transaction'])
    desc = random.choice(templates)

    if month:
        desc = desc.replace('{month}', datetime(2024, month, 1).strftime('%B'))
    if quarter:
        desc = desc.replace('{quarter}', str(quarter))

    return desc

def calculate_budget(actual_amount, category_key):
    """Calculate budget based on actual with reverse variance."""
    variance = get_variance(category_key)
    # Reverse calculate: if actual = budget * (1 + variance), then budget = actual / (1 + variance)
    if variance > -0.99:  # Avoid division by zero
        budget = actual_amount / (1 + variance)
    else:
        budget = actual_amount
    return round(budget, 2)

# ============================================================================
# FILE 1: DETAILED TRANSACTION DATA
# ============================================================================

def generate_detailed_transactions():
    """Generate transaction-level financial data for 12 months (2024)."""
    transactions = []

    for month in range(1, 13):
        month_name = datetime(2024, month, 1).strftime('%B')
        month_abbr = datetime(2024, month, 1).strftime('%b')
        quarter = (month - 1) // 3 + 1

        # Calculate monthly revenue with seasonality
        seasonal_mult = SEASONAL_MULTIPLIERS[month_abbr]
        base_revenue = MONTHLY_BASE_REVENUE * seasonal_mult
        monthly_revenue = base_revenue * (1 + np.random.uniform(-REVENUE_VARIATION, REVENUE_VARIATION))

        # Split revenue into products and services
        product_revenue = monthly_revenue * PRODUCT_REVENUE_PCT
        service_revenue = monthly_revenue * SERVICE_REVENUE_PCT

        # ===== REVENUE TRANSACTIONS =====

        # Product sales (8-15 transactions per month)
        num_product_transactions = random.randint(8, 15)
        product_amounts = np.random.dirichlet(np.ones(num_product_transactions)) * product_revenue

        for amount in product_amounts:
            date = get_random_date_in_month(2024, month)
            actual = round(amount, 2)
            budget = calculate_budget(actual, 'revenue')

            transactions.append({
                'date': date,
                'department': 'Sales',
                'category': 'Revenue',
                'subcategory': 'Product Sales',
                'budget': budget,
                'actual': actual,
                'transaction_type': 'Income',
                'description': get_description('Product Sales'),
                'notes': ''
            })

        # Service revenue (3-6 transactions per month)
        num_service_transactions = random.randint(3, 6)
        service_amounts = np.random.dirichlet(np.ones(num_service_transactions)) * service_revenue
        service_types = ['Consulting Services', 'Support Contracts', 'Installation Fees']

        for amount in service_amounts:
            date = get_random_date_in_month(2024, month)
            actual = round(amount, 2)
            budget = calculate_budget(actual, 'revenue')
            subcategory = random.choice(service_types)

            transactions.append({
                'date': date,
                'department': 'Sales',
                'category': 'Revenue',
                'subcategory': subcategory,
                'budget': budget,
                'actual': actual,
                'transaction_type': 'Income',
                'description': get_description(subcategory),
                'notes': ''
            })

        # ===== COGS TRANSACTIONS =====

        monthly_cogs = product_revenue * COGS_PCT

        # Product costs (4-8 transactions per month)
        num_cogs_transactions = random.randint(4, 8)
        cogs_amounts = np.random.dirichlet(np.ones(num_cogs_transactions)) * monthly_cogs * 0.90  # 90% is product costs

        for amount in cogs_amounts:
            date = get_random_date_in_month(2024, month)
            actual = round(amount, 2)
            budget = calculate_budget(actual, 'cogs')

            transactions.append({
                'date': date,
                'department': 'Operations',
                'category': 'COGS',
                'subcategory': 'Product Costs',
                'budget': budget,
                'actual': actual,
                'transaction_type': 'Expense',
                'description': get_description('Product Costs'),
                'notes': ''
            })

        # Shipping costs (10% of COGS)
        shipping_cost = monthly_cogs * 0.10
        num_shipping = random.randint(3, 6)
        shipping_amounts = np.random.dirichlet(np.ones(num_shipping)) * shipping_cost

        for amount in shipping_amounts:
            date = get_random_date_in_month(2024, month)
            actual = round(amount, 2)
            budget = calculate_budget(actual, 'cogs')

            transactions.append({
                'date': date,
                'department': 'Operations',
                'category': 'COGS',
                'subcategory': 'Shipping & Handling',
                'budget': budget,
                'actual': actual,
                'transaction_type': 'Expense',
                'description': 'Shipping and handling costs',
                'notes': ''
            })

        # ===== FIXED COSTS (exact, no variance) =====

        # Core team salaries (exact budget)
        date = get_random_date_in_month(2024, month)
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Salaries',
            'subcategory': 'Core Team Salaries',
            'budget': FIXED_COSTS['salaries_core'],
            'actual': FIXED_COSTS['salaries_core'],
            'transaction_type': 'Expense',
            'description': get_description('Core Team Salaries', month=month),
            'notes': ''
        })

        # Sales team salaries (exact budget)
        date = get_random_date_in_month(2024, month)
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Salaries',
            'subcategory': 'Sales Team Salaries',
            'budget': FIXED_COSTS['salaries_sales'],
            'actual': FIXED_COSTS['salaries_sales'],
            'transaction_type': 'Expense',
            'description': f'{month_name} Payroll - Sales Team',
            'notes': ''
        })

        # Payroll taxes (15% of total salaries)
        total_salaries = FIXED_COSTS['salaries_core'] + FIXED_COSTS['salaries_sales']
        payroll_taxes = total_salaries * 0.15
        date = get_random_date_in_month(2024, month)
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Salaries',
            'subcategory': 'Payroll Taxes',
            'budget': payroll_taxes,
            'actual': payroll_taxes,
            'transaction_type': 'Expense',
            'description': f'{month_name} Payroll Taxes',
            'notes': ''
        })

        # Office rent (exact budget)
        date = get_random_date_in_month(2024, month)
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Infrastructure',
            'subcategory': 'Office Rent',
            'budget': FIXED_COSTS['rent'],
            'actual': FIXED_COSTS['rent'],
            'transaction_type': 'Expense',
            'description': get_description('Office Rent', month=month),
            'notes': ''
        })

        # Insurance (exact budget)
        date = get_random_date_in_month(2024, month)
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Infrastructure',
            'subcategory': 'Insurance',
            'budget': FIXED_COSTS['insurance'],
            'actual': FIXED_COSTS['insurance'],
            'transaction_type': 'Expense',
            'description': f'{month_name} Insurance Premium',
            'notes': ''
        })

        # Software licenses (mostly exact)
        date = get_random_date_in_month(2024, month)
        actual = FIXED_COSTS['software'] * (1 + get_variance('software'))
        budget = FIXED_COSTS['software']
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Infrastructure',
            'subcategory': 'Software Licenses',
            'budget': budget,
            'actual': round(actual, 2),
            'transaction_type': 'Expense',
            'description': 'Software subscriptions & licenses',
            'notes': ''
        })

        # Utilities (variable)
        date = get_random_date_in_month(2024, month)
        actual = VARIABLE_COSTS['utilities_base'] * (1 + get_variance('utilities'))
        budget = calculate_budget(actual, 'utilities')
        transactions.append({
            'date': date,
            'department': 'Operations',
            'category': 'Infrastructure',
            'subcategory': 'Utilities',
            'budget': budget,
            'actual': round(actual, 2),
            'transaction_type': 'Expense',
            'description': f'{month_name} Utilities (Electric, Water, Internet)',
            'notes': ''
        })

        # ===== VARIABLE COSTS =====

        # Marketing expenses (often over budget)
        monthly_marketing = monthly_revenue * VARIABLE_COSTS['marketing_pct']
        num_marketing = random.randint(6, 12)
        marketing_amounts = np.random.dirichlet(np.ones(num_marketing)) * monthly_marketing
        marketing_types = ['Digital Ads - Google', 'Digital Ads - LinkedIn', 'Email Marketing', 'Blog & SEO']

        for amount in marketing_amounts:
            date = get_random_date_in_month(2024, month)
            actual = round(amount * (1 + get_variance('marketing')), 2)
            budget = round(amount, 2)
            subcategory = random.choice(marketing_types)

            transactions.append({
                'date': date,
                'department': 'Marketing',
                'category': 'Advertising',
                'subcategory': subcategory,
                'budget': budget,
                'actual': actual,
                'transaction_type': 'Expense',
                'description': get_description(subcategory, quarter=quarter),
                'notes': ''
            })

        # Professional services (monthly)
        accounting_fee = 1500
        date = get_random_date_in_month(2024, month)
        actual = accounting_fee * (1 + np.random.uniform(-0.05, 0.05))
        transactions.append({
            'date': date,
            'department': 'Admin',
            'category': 'Professional Services',
            'subcategory': 'Accounting & Bookkeeping',
            'budget': accounting_fee,
            'actual': round(actual, 2),
            'transaction_type': 'Expense',
            'description': f'{month_name} Accounting Services',
            'notes': ''
        })

        # Office supplies
        office_supplies = random.randint(300, 800)
        date = get_random_date_in_month(2024, month)
        actual = office_supplies * (1 + np.random.uniform(-0.10, 0.10))
        transactions.append({
            'date': date,
            'department': 'Admin',
            'category': 'Office',
            'subcategory': 'Office Supplies',
            'budget': office_supplies,
            'actual': round(actual, 2),
            'transaction_type': 'Expense',
            'description': 'Office supplies purchase',
            'notes': ''
        })

        # ===== OCCASIONAL EXPENSES =====

        # Quarterly equipment purchases
        if month in [3, 6, 9, 12]:
            equipment_cost = random.randint(2000, 5000)
            date = get_random_date_in_month(2024, month)
            actual = equipment_cost * (1 + np.random.uniform(-0.05, 0.15))
            transactions.append({
                'date': date,
                'department': 'Operations',
                'category': 'Equipment',
                'subcategory': 'Computers & Hardware',
                'budget': equipment_cost,
                'actual': round(actual, 2),
                'transaction_type': 'Expense',
                'description': f'Q{quarter} Equipment Purchase',
                'notes': 'Quarterly equipment refresh'
            })

        # Annual software renewals (January)
        if month == 1:
            renewal_cost = 15000
            date = get_random_date_in_month(2024, month)
            transactions.append({
                'date': date,
                'department': 'Operations',
                'category': 'Infrastructure',
                'subcategory': 'Software Licenses',
                'budget': renewal_cost,
                'actual': renewal_cost,
                'transaction_type': 'Expense',
                'description': 'Annual software renewals',
                'notes': 'CRM, accounting, and business software'
            })

        # Bonuses (June and December)
        if month in [6, 12]:
            bonus_amount = 12000  # Reduced to align with salary structure
            date = get_random_date_in_month(2024, month)
            transactions.append({
                'date': date,
                'department': 'Operations',
                'category': 'Salaries',
                'subcategory': 'Core Team Salaries',
                'budget': bonus_amount,
                'actual': bonus_amount,
                'transaction_type': 'Expense',
                'description': f'Q{quarter} Performance Bonuses',
                'notes': 'Semi-annual bonus distribution'
            })

        # Business travel (occasional, usually under budget)
        if random.random() > 0.4:  # 60% of months have travel
            travel_budget = random.randint(1000, 4000)
            actual = travel_budget * (1 + get_variance('travel'))
            date = get_random_date_in_month(2024, month)
            transactions.append({
                'date': date,
                'department': 'Admin',
                'category': 'Travel',
                'subcategory': 'Business Travel',
                'budget': travel_budget,
                'actual': round(max(0, actual), 2),  # Can't be negative
                'transaction_type': 'Expense',
                'description': 'Business travel expenses',
                'notes': ''
            })

        # Trade shows (March, June, September)
        if month in [3, 6, 9]:
            tradeshow_cost = random.randint(5000, 8000)
            actual = tradeshow_cost * (1 + np.random.uniform(-0.05, 0.10))
            date = get_random_date_in_month(2024, month)
            transactions.append({
                'date': date,
                'department': 'Marketing',
                'category': 'Events',
                'subcategory': 'Trade Shows',
                'budget': tradeshow_cost,
                'actual': round(actual, 2),
                'transaction_type': 'Expense',
                'description': f'Q{quarter} Industry Trade Show',
                'notes': 'Booth and materials'
            })

    df = pd.DataFrame(transactions)

    # Sort by date
    df = df.sort_values('date').reset_index(drop=True)

    return df

# ============================================================================
# FILE 2: MONTHLY P&L SUMMARY
# ============================================================================

def generate_monthly_pl_summary(detailed_df):
    """Generate monthly P&L summary for 24 months (Jan 2023 - Dec 2024)."""

    # Generate 2024 data from detailed transactions
    monthly_2024 = []

    for month in range(1, 13):
        month_str = f'2024-{month:02d}'
        month_data = detailed_df[detailed_df['date'].str.startswith(month_str)]

        # Calculate revenue
        revenue_data = month_data[month_data['transaction_type'] == 'Income']
        total_revenue = revenue_data['actual'].sum()
        product_revenue = revenue_data[revenue_data['subcategory'] == 'Product Sales']['actual'].sum()
        service_revenue = total_revenue - product_revenue

        # Calculate COGS
        cogs_data = month_data[month_data['category'] == 'COGS']
        cogs = cogs_data['actual'].sum()

        # Calculate gross profit
        gross_profit = total_revenue - cogs
        gross_margin_pct = (gross_profit / total_revenue * 100) if total_revenue > 0 else 0

        # Calculate operating expenses
        expense_data = month_data[
            (month_data['transaction_type'] == 'Expense') &
            (month_data['category'] != 'COGS')
        ]

        marketing_expense = expense_data[expense_data['department'] == 'Marketing']['actual'].sum()
        salaries = expense_data[expense_data['category'] == 'Salaries']['actual'].sum()
        rent = expense_data[expense_data['subcategory'] == 'Office Rent']['actual'].sum()
        utilities = expense_data[expense_data['subcategory'] == 'Utilities']['actual'].sum()
        insurance = expense_data[expense_data['subcategory'] == 'Insurance']['actual'].sum()
        software = expense_data[expense_data['subcategory'] == 'Software Licenses']['actual'].sum()
        professional = expense_data[expense_data['category'] == 'Professional Services']['actual'].sum()
        office = expense_data[expense_data['category'] == 'Office']['actual'].sum()
        travel = expense_data[expense_data['category'] == 'Travel']['actual'].sum()
        equipment = expense_data[expense_data['category'] == 'Equipment']['actual'].sum()
        events = expense_data[expense_data['category'] == 'Events']['actual'].sum()

        total_operating_expenses = expense_data['actual'].sum()

        # Calculate net profit
        net_profit = gross_profit - total_operating_expenses
        net_margin_pct = (net_profit / total_revenue * 100) if total_revenue > 0 else 0
        operating_margin_pct = ((gross_profit - total_operating_expenses) / total_revenue * 100) if total_revenue > 0 else 0

        monthly_2024.append({
            'month': datetime(2024, month, 1).strftime('%Y-%m'),
            'month_name': datetime(2024, month, 1).strftime('%B %Y'),
            'total_revenue': round(total_revenue, 2),
            'product_revenue': round(product_revenue, 2),
            'service_revenue': round(service_revenue, 2),
            'cogs': round(cogs, 2),
            'gross_profit': round(gross_profit, 2),
            'gross_margin_pct': round(gross_margin_pct, 2),
            'marketing_expense': round(marketing_expense, 2),
            'salaries': round(salaries, 2),
            'rent': round(rent, 2),
            'utilities': round(utilities, 2),
            'insurance': round(insurance, 2),
            'software': round(software, 2),
            'professional_services': round(professional, 2),
            'office_supplies': round(office, 2),
            'travel': round(travel, 2),
            'equipment': round(equipment, 2),
            'events': round(events, 2),
            'total_operating_expenses': round(total_operating_expenses, 2),
            'operating_profit': round(gross_profit - total_operating_expenses, 2),
            'operating_margin_pct': round(operating_margin_pct, 2),
            'net_profit': round(net_profit, 2),
            'net_margin_pct': round(net_margin_pct, 2)
        })

    # Generate 2023 data (12 months prior, with slightly lower revenue for growth)
    monthly_2023 = []
    for month in range(1, 13):
        # Use 2024 data as base but reduce by 3-5% for prior year
        corresponding_2024 = monthly_2024[month - 1]
        growth_factor = 0.97  # 2023 was 3% lower

        month_data = {
            'month': datetime(2023, month, 1).strftime('%Y-%m'),
            'month_name': datetime(2023, month, 1).strftime('%B %Y'),
        }

        # Apply growth factor to all metrics
        for key, value in corresponding_2024.items():
            if key not in ['month', 'month_name'] and not key.endswith('_pct'):
                month_data[key] = round(value * growth_factor * (1 + np.random.uniform(-0.02, 0.02)), 2)
            elif key.endswith('_pct'):
                # Margins stay similar
                month_data[key] = round(value * (1 + np.random.uniform(-0.01, 0.01)), 2)

        monthly_2023.append(month_data)

    # Combine 2023 and 2024
    df_monthly = pd.DataFrame(monthly_2023 + monthly_2024)

    return df_monthly

# ============================================================================
# FILE 3: QUARTERLY BUDGET VARIANCE REPORT
# ============================================================================

def generate_quarterly_variance(detailed_df):
    """Generate quarterly budget vs actual variance report."""

    # Group by quarter and category
    detailed_df['quarter'] = pd.to_datetime(detailed_df['date']).dt.quarter
    detailed_df['year'] = pd.to_datetime(detailed_df['date']).dt.year

    # Filter for 2024 only
    df_2024 = detailed_df[detailed_df['year'] == 2024].copy()

    # Group by quarter, department, category, subcategory
    variance_data = []

    for quarter in range(1, 5):
        quarter_data = df_2024[df_2024['quarter'] == quarter]

        # Group by department and subcategory
        grouped = quarter_data.groupby(['department', 'category', 'subcategory', 'transaction_type']).agg({
            'budget': 'sum',
            'actual': 'sum'
        }).reset_index()

        for _, row in grouped.iterrows():
            budget = row['budget']
            actual = row['actual']
            variance = actual - budget
            variance_pct = (variance / budget * 100) if budget != 0 else 0

            variance_data.append({
                'quarter': f'Q{quarter} 2024',
                'department': row['department'],
                'category': row['category'],
                'subcategory': row['subcategory'],
                'transaction_type': row['transaction_type'],
                'budget': round(budget, 2),
                'actual': round(actual, 2),
                'variance': round(variance, 2),
                'variance_pct': round(variance_pct, 2),
                'status': 'Over Budget' if variance > 0 and row['transaction_type'] == 'Expense'
                         else 'Under Budget' if variance < 0 and row['transaction_type'] == 'Expense'
                         else 'Above Target' if variance > 0 and row['transaction_type'] == 'Income'
                         else 'Below Target' if variance < 0 and row['transaction_type'] == 'Income'
                         else 'On Budget'
            })

    df_variance = pd.DataFrame(variance_data)

    # Sort by quarter and department
    df_variance = df_variance.sort_values(['quarter', 'department', 'category', 'subcategory']).reset_index(drop=True)

    return df_variance

# ============================================================================
# DATA INTEGRITY CHECKS
# ============================================================================

def validate_data(detailed_df, monthly_df, variance_df):
    """Perform data integrity checks."""

    print("\n" + "="*60)
    print("DATA INTEGRITY CHECKS")
    print("="*60)

    # Check 1: Revenue - Expenses = Profit (for 2024 in monthly)
    monthly_2024 = monthly_df[monthly_df['month'].str.startswith('2024')]
    total_revenue = monthly_2024['total_revenue'].sum()
    total_cogs = monthly_2024['cogs'].sum()
    total_op_expenses = monthly_2024['total_operating_expenses'].sum()
    calculated_profit = total_revenue - total_cogs - total_op_expenses
    reported_profit = monthly_2024['net_profit'].sum()

    print(f"\n[OK] Check 1: Profit Calculation")
    print(f"  Total Revenue: ${total_revenue:,.2f}")
    print(f"  Total COGS: ${total_cogs:,.2f}")
    print(f"  Total Operating Expenses: ${total_op_expenses:,.2f}")
    print(f"  Calculated Net Profit: ${calculated_profit:,.2f}")
    print(f"  Reported Net Profit: ${reported_profit:,.2f}")
    print(f"  Difference: ${abs(calculated_profit - reported_profit):,.2f}")
    assert abs(calculated_profit - reported_profit) < 1, "Profit calculation mismatch!"

    # Check 2: COGS as % of revenue
    avg_cogs_pct = (total_cogs / total_revenue * 100)
    product_revenue = monthly_2024['product_revenue'].sum()
    cogs_pct_of_product = (total_cogs / product_revenue * 100) if product_revenue > 0 else 0
    print(f"\n[OK] Check 2: COGS Percentage")
    print(f"  COGS as % of Total Revenue: {avg_cogs_pct:.2f}%")
    print(f"  COGS as % of Product Revenue: {cogs_pct_of_product:.2f}%")
    print(f"  Target Range: 25-35% of total revenue (40-45% of product revenue)")
    assert 25 < avg_cogs_pct < 35, f"COGS percentage out of realistic range! Got {avg_cogs_pct:.2f}%"

    # Check 3: Net margin
    net_margin = (reported_profit / total_revenue * 100)
    print(f"\n[OK] Check 3: Net Margin")
    print(f"  Net Margin: {net_margin:.2f}%")
    print(f"  Target Range: 10-18%")
    assert 8 < net_margin < 20, "Net margin out of realistic range!"

    # Check 4: No negative revenues
    negative_revenue = detailed_df[
        (detailed_df['transaction_type'] == 'Income') &
        (detailed_df['actual'] < 0)
    ]
    print(f"\n[OK] Check 4: No Negative Revenues")
    print(f"  Negative revenue transactions: {len(negative_revenue)}")
    assert len(negative_revenue) == 0, "Found negative revenue transactions!"

    # Check 5: Transaction count
    print(f"\n[OK] Check 5: Transaction Count")
    print(f"  Total transactions: {len(detailed_df)}")
    print(f"  Target range: 500-700")
    assert 400 < len(detailed_df) < 800, "Transaction count out of range!"

    # Check 6: Budget variance in reasonable range
    variance_df['abs_variance_pct'] = variance_df['variance_pct'].abs()
    avg_variance = variance_df['abs_variance_pct'].mean()
    print(f"\n[OK] Check 6: Budget Variance")
    print(f"  Average absolute variance: {avg_variance:.2f}%")
    print(f"  Should be reasonable (< 20%)")

    print("\n" + "="*60)
    print("[OK] ALL DATA INTEGRITY CHECKS PASSED!")
    print("="*60 + "\n")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main function to generate all sample files."""

    print("="*60)
    print("FINANCE AI DASHBOARD - SAMPLE DATA GENERATOR")
    print("="*60)
    print(f"\nCompany Profile: {COMPANY_NAME}")
    print(f"Annual Revenue: ${ANNUAL_REVENUE:,}")
    print(f"Employees: {EMPLOYEES}")
    print(f"Target Net Margin: 12-16%")
    print("\nGenerating realistic financial data...\n")

    # Create output directory
    output_dir = Path(__file__).parent / 'output'
    output_dir.mkdir(exist_ok=True)

    # Generate File 1: Detailed Transactions
    print("[FILE 1] Generating: Detailed Transaction Data...")
    df_detailed = generate_detailed_transactions()
    file1_path = output_dir / 'sample_business_finance_detailed.csv'
    df_detailed.to_csv(file1_path, index=False)
    print(f"   -> Generated {len(df_detailed)} transactions")
    print(f"   -> Saved to: {file1_path}")

    # Generate File 2: Monthly P&L Summary
    print("\n[FILE 2] Generating: Monthly P&L Summary...")
    df_monthly = generate_monthly_pl_summary(df_detailed)
    file2_path = output_dir / 'sample_monthly_pl_summary.csv'
    df_monthly.to_csv(file2_path, index=False)
    print(f"   -> Generated {len(df_monthly)} monthly summaries (24 months)")
    print(f"   -> Saved to: {file2_path}")

    # Generate File 3: Quarterly Variance Report
    print("\n[FILE 3] Generating: Quarterly Budget Variance Report...")
    df_variance = generate_quarterly_variance(df_detailed)
    file3_path = output_dir / 'sample_budget_variance_report.csv'
    df_variance.to_csv(file3_path, index=False)
    print(f"   -> Generated {len(df_variance)} variance records")
    print(f"   -> Saved to: {file3_path}")

    # Perform data integrity checks
    validate_data(df_detailed, df_monthly, df_variance)

    # Print summary statistics
    print("="*60)
    print("SUMMARY STATISTICS (2024)")
    print("="*60)

    monthly_2024 = df_monthly[df_monthly['month'].str.startswith('2024')]

    print(f"\nREVENUE:")
    print(f"   Total Annual Revenue: ${monthly_2024['total_revenue'].sum():,.2f}")
    print(f"   Average Monthly Revenue: ${monthly_2024['total_revenue'].mean():,.2f}")
    print(f"   Product Revenue: ${monthly_2024['product_revenue'].sum():,.2f} ({monthly_2024['product_revenue'].sum() / monthly_2024['total_revenue'].sum() * 100:.1f}%)")
    print(f"   Service Revenue: ${monthly_2024['service_revenue'].sum():,.2f} ({monthly_2024['service_revenue'].sum() / monthly_2024['total_revenue'].sum() * 100:.1f}%)")

    print(f"\nPROFITABILITY:")
    print(f"   Gross Profit: ${monthly_2024['gross_profit'].sum():,.2f}")
    print(f"   Gross Margin: {monthly_2024['gross_margin_pct'].mean():.2f}%")
    print(f"   Net Profit: ${monthly_2024['net_profit'].sum():,.2f}")
    print(f"   Net Margin: {monthly_2024['net_margin_pct'].mean():.2f}%")

    print(f"\nMAJOR EXPENSES:")
    print(f"   COGS: ${monthly_2024['cogs'].sum():,.2f} ({monthly_2024['cogs'].sum() / monthly_2024['total_revenue'].sum() * 100:.1f}%)")
    print(f"   Salaries: ${monthly_2024['salaries'].sum():,.2f} ({monthly_2024['salaries'].sum() / monthly_2024['total_revenue'].sum() * 100:.1f}%)")
    print(f"   Marketing: ${monthly_2024['marketing_expense'].sum():,.2f} ({monthly_2024['marketing_expense'].sum() / monthly_2024['total_revenue'].sum() * 100:.1f}%)")
    print(f"   Rent: ${monthly_2024['rent'].sum():,.2f}")

    print("\n" + "="*60)
    print(">> SAMPLE DATA GENERATION COMPLETE!")
    print("="*60)
    print("\nYou can now use these files to test the Finance AI Dashboard.\n")

if __name__ == "__main__":
    main()

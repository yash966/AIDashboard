"""
Finance Profiler Module

This module calculates financial KPIs and metrics.

Key Functions:
- profile_financial_data() - Main entry point, returns complete profile
- calculate_financial_kpis() - Calculate key metrics
- analyze_financial_trends() - Analyze trends over time
- calculate_variances() - Budget vs actual variance
- calculate_financial_health() - Overall health score
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
from datetime import datetime


def profile_financial_data(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate comprehensive financial profile.

    Args:
        df: Input DataFrame with financial data
        column_mapping: Column mapping from data processor

    Returns:
        Dict with overview, kpis, trends, variances, ratios, health_score
    """
    profile = {
        'overview': get_financial_overview(df, column_mapping),
        'kpis': calculate_financial_kpis(df, column_mapping),
        'trends': analyze_financial_trends(df, column_mapping),
        'variances': calculate_variances(df, column_mapping),
        'ratios': calculate_financial_ratios(df, column_mapping),
        'health': calculate_financial_health(df, column_mapping)
    }

    return profile


def get_financial_overview(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate basic financial overview.

    Returns:
        Dict with total revenue, expenses, profit, transaction count, averages
    """
    overview = {
        'total_transactions': len(df),
        'total_revenue': 0,
        'total_expenses': 0,
        'net_profit': 0,
        'date_range': None
    }

    amount_col = column_mapping.get('amount')
    type_col = column_mapping.get('transaction_type')
    date_col = column_mapping.get('date')

    if amount_col:
        # Calculate revenue and expenses
        if type_col:
            revenue_df = df[df[type_col].str.lower().str.contains('income|revenue', na=False)]
            expense_df = df[df[type_col].str.lower().str.contains('expense|cost', na=False)]

            overview['total_revenue'] = revenue_df[amount_col].sum()
            overview['total_expenses'] = expense_df[amount_col].sum()
            overview['net_profit'] = overview['total_revenue'] - overview['total_expenses']
        else:
            # If no transaction type, assume all positive = revenue, negative = expenses
            overview['total_revenue'] = df[df[amount_col] > 0][amount_col].sum()
            overview['total_expenses'] = abs(df[df[amount_col] < 0][amount_col].sum())
            overview['net_profit'] = overview['total_revenue'] - overview['total_expenses']

    # Date range
    if date_col and date_col in df.columns:
        overview['date_range'] = {
            'start': df[date_col].min(),
            'end': df[date_col].max(),
            'days': (df[date_col].max() - df[date_col].min()).days if pd.notna(df[date_col].min()) else 0
        }

    return overview


def calculate_financial_kpis(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate key financial metrics.

    Returns:
        Dict with revenue metrics, expense metrics, margins, growth rates
    """
    kpis = {
        'revenue': {},
        'expenses': {},
        'profitability': {},
        'efficiency': {}
    }

    amount_col = column_mapping.get('amount')
    type_col = column_mapping.get('transaction_type')
    date_col = column_mapping.get('date')

    if not amount_col:
        return kpis

    # Separate revenue and expenses
    if type_col:
        revenue_df = df[df[type_col].str.lower().str.contains('income|revenue', na=False)]
        expense_df = df[df[type_col].str.lower().str.contains('expense|cost', na=False)]
    else:
        revenue_df = df[df[amount_col] > 0]
        expense_df = df[df[amount_col] < 0]

    total_revenue = revenue_df[amount_col].sum()
    total_expenses = expense_df[amount_col].sum()

    # Revenue KPIs
    kpis['revenue'] = {
        'total': total_revenue,
        'average_transaction': revenue_df[amount_col].mean() if len(revenue_df) > 0 else 0,
        'transaction_count': len(revenue_df),
        'median_transaction': revenue_df[amount_col].median() if len(revenue_df) > 0 else 0
    }

    # Expense KPIs
    kpis['expenses'] = {
        'total': total_expenses,
        'average_transaction': expense_df[amount_col].mean() if len(expense_df) > 0 else 0,
        'transaction_count': len(expense_df),
        'expense_ratio': (total_expenses / total_revenue * 100) if total_revenue > 0 else 0
    }

    # Profitability KPIs
    net_profit = total_revenue - total_expenses
    kpis['profitability'] = {
        'net_profit': net_profit,
        'net_margin_pct': (net_profit / total_revenue * 100) if total_revenue > 0 else 0,
        'profit_per_transaction': net_profit / len(df) if len(df) > 0 else 0
    }

    # Try to calculate gross margin if COGS can be identified
    if column_mapping.get('category'):
        cat_col = column_mapping['category'][0] if column_mapping['category'] else None
        if cat_col:
            cogs_df = df[df[cat_col].str.lower().str.contains('cogs|cost of goods', na=False)]
            if len(cogs_df) > 0:
                cogs = cogs_df[amount_col].sum()
                gross_profit = total_revenue - cogs
                kpis['profitability']['gross_profit'] = gross_profit
                kpis['profitability']['gross_margin_pct'] = (gross_profit / total_revenue * 100) if total_revenue > 0 else 0
                kpis['profitability']['operating_expenses'] = total_expenses - cogs
                kpis['profitability']['operating_margin_pct'] = (
                    (gross_profit - (total_expenses - cogs)) / total_revenue * 100
                ) if total_revenue > 0 else 0

    # Growth rate (if date column exists)
    if date_col and date_col in df.columns:
        growth = calculate_growth_rate(df, amount_col, type_col, date_col)
        kpis['growth'] = growth

    return kpis


def calculate_growth_rate(df: pd.DataFrame, amount_col: str, type_col: Optional[str], date_col: str) -> Dict:
    """Calculate growth rate metrics."""
    growth = {}

    # Monthly growth if we have enough data
    if 'month' in df.columns and df['month'].nunique() >= 2:
        monthly_revenue = df.groupby('month')[amount_col].sum().sort_index()

        if len(monthly_revenue) >= 2:
            # Month-over-month growth
            mom_growth = monthly_revenue.pct_change() * 100
            growth['mom_avg'] = mom_growth.mean()
            growth['mom_latest'] = mom_growth.iloc[-1] if len(mom_growth) > 0 else 0

        # Year-over-year if we have multiple years
        if 'year' in df.columns and df['year'].nunique() >= 2:
            yearly_revenue = df.groupby('year')[amount_col].sum().sort_index()
            if len(yearly_revenue) >= 2:
                yoy_growth = yearly_revenue.pct_change() * 100
                growth['yoy_latest'] = yoy_growth.iloc[-1] if len(yoy_growth) > 0 else 0

    return growth


def analyze_financial_trends(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Analyze trends over time.

    Returns:
        Dict with MoM growth, trend direction, seasonal patterns, volatility
    """
    trends = {
        'has_temporal_data': False,
        'direction': 'stable',
        'volatility': 'low',
        'seasonality': 'none'
    }

    amount_col = column_mapping.get('amount')
    date_col = column_mapping.get('date')
    type_col = column_mapping.get('transaction_type')

    if not date_col or not amount_col or date_col not in df.columns:
        return trends

    trends['has_temporal_data'] = True

    # Group by month if available
    if 'month' in df.columns:
        monthly_data = df.groupby(['year', 'month'])[amount_col].sum()

        if len(monthly_data) >= 3:
            # Calculate trend direction
            trend_line = np.polyfit(range(len(monthly_data)), monthly_data.values, 1)
            if trend_line[0] > 0:
                trends['direction'] = 'growing'
            elif trend_line[0] < 0:
                trends['direction'] = 'declining'
            else:
                trends['direction'] = 'stable'

            # Calculate volatility (coefficient of variation)
            cv = (monthly_data.std() / monthly_data.mean() * 100) if monthly_data.mean() > 0 else 0
            if cv < 10:
                trends['volatility'] = 'low'
            elif cv < 25:
                trends['volatility'] = 'moderate'
            else:
                trends['volatility'] = 'high'

            trends['volatility_pct'] = cv

            # Detect seasonality (if we have a full year)
            if len(monthly_data) >= 12:
                monthly_avg = df.groupby('month')[amount_col].mean()
                overall_avg = monthly_avg.mean()
                max_deviation = (monthly_avg.max() - overall_avg) / overall_avg * 100 if overall_avg > 0 else 0

                if max_deviation > 15:
                    trends['seasonality'] = 'strong'
                    trends['peak_month'] = monthly_avg.idxmax()
                    trends['low_month'] = monthly_avg.idxmin()
                elif max_deviation > 5:
                    trends['seasonality'] = 'moderate'

    return trends


def calculate_variances(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate budget vs actual variance.

    Returns:
        Dict with variance by category, significant variances
    """
    variances = {
        'has_budget_data': False,
        'overall': {},
        'by_category': [],
        'significant_variances': []
    }

    amount_col = column_mapping.get('amount')
    budget_col = column_mapping.get('budget')

    if not budget_col or budget_col not in df.columns:
        return variances

    variances['has_budget_data'] = True

    total_budget = df[budget_col].sum()
    total_actual = df[amount_col].sum()
    total_variance = total_actual - total_budget
    variance_pct = (total_variance / total_budget * 100) if total_budget != 0 else 0

    variances['overall'] = {
        'budget': total_budget,
        'actual': total_actual,
        'variance': total_variance,
        'variance_pct': variance_pct
    }

    # Variance by category
    if column_mapping.get('category'):
        cat_col = column_mapping['category'][0] if column_mapping['category'] else None
        if cat_col and cat_col in df.columns:
            cat_variance = df.groupby(cat_col).agg({
                budget_col: 'sum',
                amount_col: 'sum'
            })
            cat_variance['variance'] = cat_variance[amount_col] - cat_variance[budget_col]
            cat_variance['variance_pct'] = (
                cat_variance['variance'] / cat_variance[budget_col] * 100
            ).replace([np.inf, -np.inf], 0)

            variances['by_category'] = cat_variance.to_dict('index')

            # Identify significant variances (> 10%)
            significant = cat_variance[abs(cat_variance['variance_pct']) > 10].copy()
            significant = significant.sort_values('variance_pct', ascending=False)

            variances['significant_variances'] = [
                {
                    'category': cat,
                    'budget': row[budget_col],
                    'actual': row[amount_col],
                    'variance': row['variance'],
                    'variance_pct': row['variance_pct']
                }
                for cat, row in significant.iterrows()
            ]

    return variances


def calculate_financial_ratios(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate financial ratios.

    Returns:
        Dict with profit margins, expense ratios, efficiency metrics
    """
    ratios = {}

    amount_col = column_mapping.get('amount')
    type_col = column_mapping.get('transaction_type')

    if not amount_col:
        return ratios

    # Calculate revenue and expenses
    if type_col:
        revenue = df[df[type_col].str.lower().str.contains('income|revenue', na=False)][amount_col].sum()
        expenses = df[df[type_col].str.lower().str.contains('expense|cost', na=False)][amount_col].sum()
    else:
        revenue = df[df[amount_col] > 0][amount_col].sum()
        expenses = abs(df[df[amount_col] < 0][amount_col].sum())

    # Calculate ratios by category if available
    if column_mapping.get('category') and revenue > 0:
        cat_col = column_mapping['category'][0] if column_mapping['category'] else None
        if cat_col and cat_col in df.columns:
            # Expense ratios by category
            expense_by_category = df[df[amount_col] > 0].groupby(cat_col)[amount_col].sum()

            ratios['expense_ratios'] = {}
            for category, amount in expense_by_category.items():
                ratios['expense_ratios'][category] = {
                    'amount': amount,
                    'pct_of_revenue': (amount / revenue * 100) if revenue > 0 else 0
                }

    # Overall efficiency ratios
    ratios['overall'] = {
        'revenue_per_transaction': revenue / len(df) if len(df) > 0 else 0,
        'expense_per_transaction': expenses / len(df) if len(df) > 0 else 0,
        'profit_per_transaction': (revenue - expenses) / len(df) if len(df) > 0 else 0
    }

    return ratios


def calculate_financial_health(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Calculate overall financial health score.

    Returns:
        Dict with health score (1-100), risk indicators, strengths, concerns
    """
    health = {
        'score': 0,
        'rating': 'Unknown',
        'strengths': [],
        'concerns': [],
        'risk_factors': []
    }

    amount_col = column_mapping.get('amount')
    type_col = column_mapping.get('transaction_type')

    if not amount_col:
        return health

    # Calculate key metrics
    if type_col:
        revenue = df[df[type_col].str.lower().str.contains('income|revenue', na=False)][amount_col].sum()
        expenses = df[df[type_col].str.lower().str.contains('expense|cost', na=False)][amount_col].sum()
    else:
        revenue = df[df[amount_col] > 0][amount_col].sum()
        expenses = abs(df[df[amount_col] < 0][amount_col].sum())

    net_profit = revenue - expenses
    net_margin = (net_profit / revenue * 100) if revenue > 0 else 0

    # Calculate health score (0-100)
    score = 50  # Start with neutral score

    # Profitability (40 points)
    if net_margin > 15:
        score += 40
        health['strengths'].append(f"Strong profitability ({net_margin:.1f}% net margin)")
    elif net_margin > 10:
        score += 30
        health['strengths'].append(f"Good profitability ({net_margin:.1f}% net margin)")
    elif net_margin > 5:
        score += 20
    elif net_margin > 0:
        score += 10
        health['concerns'].append(f"Low profit margin ({net_margin:.1f}%)")
    else:
        score -= 20
        health['concerns'].append(f"Unprofitable ({net_margin:.1f}% net margin)")
        health['risk_factors'].append("Operating at a loss")

    # Budget variance (20 points)
    if column_mapping.get('budget'):
        budget_col = column_mapping['budget']
        budget_variance_pct = ((df[amount_col].sum() - df[budget_col].sum()) / df[budget_col].sum() * 100) if df[budget_col].sum() != 0 else 0

        if abs(budget_variance_pct) < 5:
            score += 20
            health['strengths'].append("Excellent budget control")
        elif abs(budget_variance_pct) < 10:
            score += 15
        elif abs(budget_variance_pct) < 15:
            score += 10
        else:
            health['concerns'].append(f"Significant budget variance ({budget_variance_pct:.1f}%)")

    # Growth trend (20 points)
    if 'month' in df.columns and df['month'].nunique() >= 3:
        monthly_revenue = df.groupby('month')[amount_col].sum()
        trend_line = np.polyfit(range(len(monthly_revenue)), monthly_revenue.values, 1)

        if trend_line[0] > 0:
            score += 20
            health['strengths'].append("Positive growth trend")
        elif trend_line[0] < 0:
            score -= 10
            health['concerns'].append("Declining revenue trend")
            health['risk_factors'].append("Revenue declining over time")

    # Expense control (20 points)
    expense_ratio = (expenses / revenue * 100) if revenue > 0 else 0
    if expense_ratio < 70:
        score += 20
        health['strengths'].append(f"Good expense control ({expense_ratio:.1f}% of revenue)")
    elif expense_ratio < 85:
        score += 10
    else:
        health['concerns'].append(f"High expense ratio ({expense_ratio:.1f}% of revenue)")

    # Normalize score to 0-100
    health['score'] = max(0, min(100, score))

    # Assign rating
    if health['score'] >= 80:
        health['rating'] = 'Excellent'
    elif health['score'] >= 60:
        health['rating'] = 'Good'
    elif health['score'] >= 40:
        health['rating'] = 'Fair'
    else:
        health['rating'] = 'Poor'

    return health

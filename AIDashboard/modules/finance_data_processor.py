"""
Finance Data Processor Module

This module handles loading, validating, and cleaning financial CSV files.

Key Functions:
- load_and_validate_financial_data() - Main entry point for data loading
- validate_amount_column() - Check for monetary columns
- validate_temporal_data() - Check for date/period columns
- validate_categories() - Check for classification columns
- apply_finance_transformations() - Clean and transform data
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, Dict, List
import re


# Column name patterns for auto-detection
AMOUNT_COLUMN_PATTERNS = [
    'amount', 'actual', 'value', 'revenue', 'expense', 'cost', 'sales',
    'total', 'price', 'spent', 'received', 'payment'
]

BUDGET_COLUMN_PATTERNS = [
    'budget', 'budgeted', 'planned', 'forecast', 'target'
]

DATE_COLUMN_PATTERNS = [
    'date', 'transaction_date', 'period', 'month', 'year', 'quarter',
    'time', 'timestamp', 'day'
]

CATEGORY_COLUMN_PATTERNS = [
    'category', 'department', 'type', 'classification', 'subcategory',
    'group', 'segment', 'division', 'class'
]

TRANSACTION_TYPE_PATTERNS = [
    'transaction_type', 'type', 'income_expense', 'direction', 'flow'
]

DESCRIPTION_PATTERNS = [
    'description', 'details', 'notes', 'memo', 'comments', 'summary'
]


def load_and_validate_financial_data(file) -> Tuple[pd.DataFrame, Dict]:
    """
    Load and validate financial CSV file.

    Args:
        file: Uploaded file object (Streamlit file_uploader)

    Returns:
        Tuple of (DataFrame, validation_report dict)
    """
    validation_report = {
        'status': 'success',
        'errors': [],
        'warnings': [],
        'info': [],
        'detected_columns': {}
    }

    df = pd.DataFrame()  # Initialize df to avoid UnboundLocalError

    try:
        # Load CSV
        df = pd.read_csv(file)
        validation_report['info'].append(f"Loaded {len(df)} rows and {len(df.columns)} columns")

        # Basic validation
        if df.empty:
            validation_report['status'] = 'error'
            validation_report['errors'].append("CSV file is empty")
            return df, validation_report

        # Standardize column names
        df.columns = df.columns.str.strip()

        # Detect column types
        column_mapping = detect_column_types(df)
        validation_report['detected_columns'] = column_mapping

        # Validate required columns
        amount_check = validate_amount_column(df, column_mapping)
        temporal_check = validate_temporal_data(df, column_mapping)
        category_check = validate_categories(df, column_mapping)

        validation_report['warnings'].extend(amount_check.get('warnings', []))
        validation_report['warnings'].extend(temporal_check.get('warnings', []))
        validation_report['warnings'].extend(category_check.get('warnings', []))

        if amount_check['status'] == 'error':
            validation_report['status'] = 'error'
            validation_report['errors'].extend(amount_check.get('errors', []))

        if temporal_check['status'] == 'error':
            validation_report['status'] = 'error'
            validation_report['errors'].extend(temporal_check.get('errors', []))

        # If critical errors, return early
        if validation_report['status'] == 'error':
            return df, validation_report

        # Apply transformations
        df = apply_finance_transformations(df, column_mapping)

        # Validate data values
        value_check = validate_amount_values(df, column_mapping)
        validation_report['warnings'].extend(value_check.get('warnings', []))

        # Check accounting balance if applicable
        balance_check = check_accounting_balance(df, column_mapping)
        if balance_check.get('has_balance_data'):
            validation_report['info'].append(balance_check['message'])

        validation_report['info'].append("Data loaded and validated successfully")

    except Exception as e:
        validation_report['status'] = 'error'
        validation_report['errors'].append(f"Error loading file: {str(e)}")

    return df, validation_report


def detect_column_types(df: pd.DataFrame) -> Dict:
    """
    Auto-detect column types based on names and content.

    Args:
        df: Input DataFrame

    Returns:
        Dict mapping column types to column names
    """
    column_mapping = {
        'date': None,
        'amount': None,
        'budget': None,
        'category': [],
        'transaction_type': None,
        'description': None
    }

    columns_lower = {col: col.lower() for col in df.columns}

    # Detect date column
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in DATE_COLUMN_PATTERNS):
            column_mapping['date'] = col
            break

    # Detect amount column
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in AMOUNT_COLUMN_PATTERNS):
            # Prefer 'actual' over 'amount' if both exist
            if column_mapping['amount'] is None or 'actual' in col_lower:
                column_mapping['amount'] = col

    # Detect budget column
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in BUDGET_COLUMN_PATTERNS):
            column_mapping['budget'] = col
            break

    # Detect transaction type column
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in TRANSACTION_TYPE_PATTERNS):
            column_mapping['transaction_type'] = col
            break

    # Detect description column
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in DESCRIPTION_PATTERNS):
            column_mapping['description'] = col
            break

    # Detect category columns (can be multiple)
    for col, col_lower in columns_lower.items():
        if any(pattern in col_lower for pattern in CATEGORY_COLUMN_PATTERNS):
            column_mapping['category'].append(col)

    return column_mapping


def validate_amount_column(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Check for presence of monetary columns.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with validation results
    """
    result = {'status': 'success', 'warnings': [], 'errors': []}

    if column_mapping['amount'] is None:
        result['status'] = 'error'
        result['errors'].append(
            "No amount column detected. Please ensure your CSV has a column named "
            "'amount', 'actual', 'revenue', 'expense', or similar."
        )
    else:
        amount_col = column_mapping['amount']
        non_numeric = df[amount_col].apply(lambda x: not isinstance(x, (int, float)) and not str(x).replace('.', '').replace('-', '').replace(',', '').replace('$', '').isdigit()).sum()

        if non_numeric > len(df) * 0.5:
            result['warnings'].append(
                f"More than 50% of values in '{amount_col}' appear to be non-numeric. "
                "Data cleaning will be attempted."
            )

    return result


def validate_temporal_data(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Check for date/period columns.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with validation results
    """
    result = {'status': 'success', 'warnings': [], 'errors': []}

    if column_mapping['date'] is None:
        result['warnings'].append(
            "No date column detected. Time-based analysis may be limited. "
            "Consider adding a 'date', 'month', or 'period' column."
        )
    else:
        date_col = column_mapping['date']
        # Check if dates can be parsed
        try:
            parsed = pd.to_datetime(df[date_col].head(10), errors='coerce')
            # If most dates failed to parse, add a warning
            if parsed.isna().sum() > len(parsed) * 0.5:
                result['warnings'].append(
                    f"Date column '{date_col}' may not be in a standard date format. "
                    "Time-based analysis may be limited."
                )
        except Exception as e:
            result['warnings'].append(
                f"Date column '{date_col}' may not be in a standard date format. "
                "Date parsing will be attempted."
            )

    return result


def validate_categories(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Check for category/classification columns.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with validation results
    """
    result = {'status': 'success', 'warnings': [], 'errors': []}

    if not column_mapping['category']:
        result['warnings'].append(
            "No category columns detected. Consider adding 'category', 'department', "
            "or similar columns for better analysis."
        )
    else:
        # Check for too many unique categories (might indicate wrong column detection)
        for cat_col in column_mapping['category']:
            unique_count = df[cat_col].nunique()
            if unique_count > len(df) * 0.5:
                result['warnings'].append(
                    f"Column '{cat_col}' has {unique_count} unique values. "
                    "This might not be an ideal category column."
                )

    return result


def validate_amount_values(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Check for unrealistic values, negatives, missing data.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with validation results
    """
    result = {'warnings': []}

    if column_mapping['amount']:
        amount_col = column_mapping['amount']

        # Check for missing values
        missing_count = df[amount_col].isna().sum()
        if missing_count > 0:
            result['warnings'].append(
                f"Found {missing_count} missing values in '{amount_col}'. "
                "These will be filled with 0."
            )

        # Check for negative revenues (if transaction type is detected)
        if column_mapping['transaction_type']:
            type_col = column_mapping['transaction_type']
            negative_revenue = df[
                (df[type_col].str.lower().str.contains('income|revenue', na=False)) &
                (df[amount_col] < 0)
            ]
            if len(negative_revenue) > 0:
                result['warnings'].append(
                    f"Found {len(negative_revenue)} negative income/revenue values. "
                    "This might indicate returns or refunds."
                )

        # Check for extremely large values (potential data entry errors)
        if df[amount_col].max() > df[amount_col].mean() * 100:
            result['warnings'].append(
                "Some values are extremely large compared to the mean. "
                "Please verify these are not data entry errors."
            )

    return result


def check_accounting_balance(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Verify income vs expense balance if applicable.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with balance check results
    """
    result = {'has_balance_data': False}

    if column_mapping['amount'] and column_mapping['transaction_type']:
        amount_col = column_mapping['amount']
        type_col = column_mapping['transaction_type']

        # Calculate totals
        income = df[df[type_col].str.lower().str.contains('income|revenue', na=False)][amount_col].sum()
        expenses = df[df[type_col].str.lower().str.contains('expense|cost', na=False)][amount_col].sum()

        net = income - expenses

        result['has_balance_data'] = True
        result['income'] = income
        result['expenses'] = expenses
        result['net'] = net
        result['message'] = f"Accounting check: Income ${income:,.2f} - Expenses ${expenses:,.2f} = Net ${net:,.2f}"

    return result


def apply_finance_transformations(df: pd.DataFrame, column_mapping: Dict) -> pd.DataFrame:
    """
    Clean and transform financial data.

    Transformations:
    - Remove currency symbols ($, €, £, commas)
    - Parse dates to datetime
    - Standardize category names
    - Calculate variance if budget+actual exist
    - Add month/quarter columns

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Transformed DataFrame
    """
    df = df.copy()

    # Clean amount columns
    if column_mapping['amount']:
        df[column_mapping['amount']] = df[column_mapping['amount']].apply(clean_currency_value)

    if column_mapping['budget']:
        df[column_mapping['budget']] = df[column_mapping['budget']].apply(clean_currency_value)

    # Parse dates
    if column_mapping['date']:
        date_col = column_mapping['date']
        # Try to parse dates - let pandas infer the format
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')

        # Only add derived date columns if:
        # 1. We successfully parsed at least some dates (not all NaT)
        # 2. The column is actually datetime dtype (not object)
        if df[date_col].notna().sum() > 0 and pd.api.types.is_datetime64_any_dtype(df[date_col]):
            # Add derived date columns
            df['year'] = df[date_col].dt.year
            df['month'] = df[date_col].dt.month
            df['month_name'] = df[date_col].dt.strftime('%B')
            df['quarter'] = df[date_col].dt.quarter
            df['day_of_week'] = df[date_col].dt.day_name()
        else:
            # Date parsing failed - don't create derived columns
            # Keep the original date column as-is
            pass

    # Standardize category names
    for cat_col in column_mapping['category']:
        df[cat_col] = df[cat_col].astype(str).str.strip().str.title()

    # Standardize transaction type
    if column_mapping['transaction_type']:
        type_col = column_mapping['transaction_type']
        df[type_col] = df[type_col].astype(str).str.strip().str.title()

    # Calculate variance if budget and actual exist
    if column_mapping['budget'] and column_mapping['amount']:
        budget_col = column_mapping['budget']
        amount_col = column_mapping['amount']

        df['variance'] = df[amount_col] - df[budget_col]
        df['variance_pct'] = ((df['variance'] / df[budget_col]) * 100).round(2)
        df['variance_pct'] = df['variance_pct'].replace([np.inf, -np.inf], 0)

    # Fill missing values
    if column_mapping['amount']:
        df[column_mapping['amount']] = df[column_mapping['amount']].fillna(0)

    if column_mapping['budget']:
        df[column_mapping['budget']] = df[column_mapping['budget']].fillna(0)

    return df


def clean_currency_value(value):
    """
    Clean currency string and convert to float.

    Args:
        value: Currency value (string or numeric)

    Returns:
        Float value
    """
    if pd.isna(value):
        return 0.0

    if isinstance(value, (int, float)):
        return float(value)

    # Remove currency symbols and commas
    cleaned = re.sub(r'[$€£,\s]', '', str(value))

    # Handle parentheses for negative numbers (accounting format)
    if '(' in cleaned and ')' in cleaned:
        cleaned = '-' + cleaned.replace('(', '').replace(')', '')

    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def get_data_summary(df: pd.DataFrame, column_mapping: Dict) -> Dict:
    """
    Get summary statistics of the data.

    Args:
        df: Input DataFrame
        column_mapping: Detected column mapping

    Returns:
        Dict with summary statistics
    """
    summary = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'date_range': None,
        'total_amount': 0,
        'categories': []
    }

    # Date range
    if column_mapping['date'] and column_mapping['date'] in df.columns:
        date_col = column_mapping['date']
        summary['date_range'] = {
            'start': df[date_col].min(),
            'end': df[date_col].max()
        }

    # Total amount
    if column_mapping['amount'] and column_mapping['amount'] in df.columns:
        summary['total_amount'] = df[column_mapping['amount']].sum()

    # Categories
    if column_mapping['category']:
        for cat_col in column_mapping['category']:
            if cat_col in df.columns:
                summary['categories'].append({
                    'column': cat_col,
                    'unique_count': df[cat_col].nunique(),
                    'top_values': df[cat_col].value_counts().head(5).to_dict()
                })

    return summary

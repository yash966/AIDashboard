"""
General Utility Functions

This module contains general helper functions used across the application.
"""

import pandas as pd
import re
from typing import Any


def clean_currency_string(value: Any) -> float:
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
    cleaned = re.sub(r'[$€£,]', '', str(value))
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def format_currency(value: float, currency_symbol: str = '$') -> str:
    """
    Format number as currency string.

    Args:
        value: Numeric value
        currency_symbol: Currency symbol to use

    Returns:
        Formatted currency string
    """
    return f"{currency_symbol}{value:,.2f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format number as percentage string.

    Args:
        value: Numeric value (e.g., 0.15 for 15%)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string
    """
    return f"{value:.{decimals}f}%"


def detect_column_type(df: pd.DataFrame, column: str) -> str:
    """
    Detect the type of a column (date, amount, category).

    Args:
        df: DataFrame
        column: Column name

    Returns:
        Column type ('date', 'amount', 'category', 'unknown')
    """
    # TODO: Implement column type detection
    pass


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names to lowercase with underscores.

    Args:
        df: Input DataFrame

    Returns:
        DataFrame with standardized column names
    """
    df.columns = df.columns.str.lower().str.replace(' ', '_')
    return df

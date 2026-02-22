"""
Chart Suggester Utility

This module contains logic for suggesting appropriate chart types.
"""

from typing import Dict


def suggest_chart_for_insight(insight_type: str, data_characteristics: Dict) -> str:
    """
    Suggest appropriate chart type based on insight and data.

    Args:
        insight_type: Type of insight (trend, composition, comparison, variance)
        data_characteristics: Dict with data properties

    Returns:
        Recommended chart type
    """
    # Basic chart selection logic
    if insight_type == 'trend':
        return 'line'
    elif insight_type == 'composition':
        num_categories = data_characteristics.get('num_categories', 10)
        if num_categories <= 6:
            return 'pie'
        else:
            return 'bar'
    elif insight_type == 'comparison':
        return 'bar'
    elif insight_type == 'variance':
        return 'waterfall'
    elif insight_type == 'metric':
        return 'scorecard'
    else:
        return 'bar'  # Default


CHART_TYPE_MAPPING = {
    'line': 'Line Chart',
    'bar': 'Bar Chart',
    'pie': 'Pie Chart',
    'waterfall': 'Waterfall Chart',
    'scorecard': 'Scorecard',
    'gauge': 'Gauge Chart',
    'heatmap': 'Heatmap',
    'scatter': 'Scatter Plot',
    'area': 'Area Chart',
    'stacked_bar': 'Stacked Bar Chart'
}

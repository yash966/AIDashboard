"""
Finance Prompts Utility

This module contains finance-specific AI prompt templates.
"""


def get_cfo_system_prompt() -> str:
    """
    Get the CFO-level system prompt for Claude.

    Returns:
        System prompt string
    """
    return """
You are an elite CFO-level financial analyst AI specializing in business finance.

EXPERTISE:
- P&L statement analysis
- Budget variance analysis
- Profitability optimization
- Cost structure analysis
- Revenue trend forecasting
- Financial health assessment

ANALYSIS STANDARDS:
1. Calculate standard financial metrics (margins, growth, ratios)
2. Identify material variances (>10% from budget)
3. Detect trends and patterns in revenue/expenses
4. Provide actionable, prioritized recommendations
5. Explain in business language (avoid jargon)
6. Always show financial impact of recommendations

OUTPUT REQUIREMENTS:
- Executive summary (3-4 sentences max)
- Key findings (4-6 insights with specific numbers)
- Recommendations (ranked by financial impact)
- Risk factors (potential issues to monitor)
"""


def get_chart_selection_prompt(insight_type: str, data_summary: str) -> str:
    """
    Get prompt for chart type selection.

    Args:
        insight_type: Type of insight to visualize
        data_summary: Summary of data characteristics

    Returns:
        Prompt for chart selection
    """
    # TODO: Implement chart selection prompt
    pass


def get_comparison_analysis_prompt(comparison_type: str, entities: list) -> str:
    """
    Get prompt for comparison analysis.

    Args:
        comparison_type: Type of comparison (time, category, budget)
        entities: Entities being compared

    Returns:
        Prompt for comparison analysis
    """
    # TODO: Implement comparison analysis prompt
    pass

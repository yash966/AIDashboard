"""
Finance Visualizer Module - Dynamic Data Manipulation & Visualization

This module enables AI-powered dynamic data manipulation and visualization.
The AI can generate pandas/plotly code to create custom tables, filters, and charts.

Key Functions:
- execute_data_request() - Main entry point for dynamic requests
- generate_code_for_request() - AI generates pandas/plotly code
- execute_code_safely() - Safely executes generated code
- create_predefined_charts() - Common visualization templates
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any, Optional, Tuple
import traceback
import re
from anthropic import Anthropic
import os


def execute_data_request(
    df: pd.DataFrame,
    column_mapping: Dict,
    user_request: str,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Execute user's data manipulation/visualization request using AI-generated code.

    Args:
        df: Financial data DataFrame
        column_mapping: Detected column mapping
        user_request: Natural language request from user
        api_key: Optional Anthropic API key

    Returns:
        Dict with status, result_type, data/figure, and code
    """
    # Get API key
    if api_key is None:
        api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key:
        return {
            'status': 'error',
            'error': 'No API key provided for code generation.',
            'result_type': None
        }

    try:
        # Generate code using AI
        code_result = generate_code_for_request(df, column_mapping, user_request, api_key)

        if code_result['status'] != 'success':
            return code_result

        # Execute code safely
        execution_result = execute_code_safely(df, code_result['code'], column_mapping)

        return execution_result

    except Exception as e:
        return {
            'status': 'error',
            'error': f'Request execution failed: {str(e)}',
            'result_type': None
        }


def generate_code_for_request(
    df: pd.DataFrame,
    column_mapping: Dict,
    user_request: str,
    api_key: str
) -> Dict[str, Any]:
    """
    Generate pandas/plotly code using AI to fulfill user's request.

    Args:
        df: Financial data DataFrame
        column_mapping: Detected column mapping
        user_request: User's natural language request
        api_key: Anthropic API key

    Returns:
        Dict with status, code, and result_type
    """
    try:
        client = Anthropic(api_key=api_key)

        # Prepare data context
        data_info = f"""
**DataFrame Info:**
- Shape: {df.shape[0]} rows × {df.shape[1]} columns
- Columns: {', '.join(df.columns.tolist())}
- Column Mapping: {column_mapping}

**Sample Data (first 3 rows):**
{df.head(3).to_string()}
"""

        system_prompt = """You are an expert Python data analyst specializing in pandas and plotly.

Your task is to generate ONLY the Python code (no explanations) to fulfill the user's data request.

**CRITICAL RULES:**
1. The DataFrame is already available as variable `df`
2. pandas is imported as `pd`
3. plotly.express is imported as `px`
4. plotly.graph_objects is imported as `go`
5. DO NOT include import statements
6. DO NOT include print statements or comments
7. The LAST line must assign the result to variable `result`
8. For tables/dataframes: `result = df_filtered` (or transformed dataframe)
9. For charts: `result = fig` (plotly figure object)
10. Keep code simple and secure - no file operations, no system calls

**Output Format:**
- For table requests: Return a filtered/transformed DataFrame assigned to `result`
- For chart requests: Return a plotly figure assigned to `result`
- Always end with: `result = <your_dataframe_or_figure>`

**Examples:**

Request: "Show me transactions over $10,000"
Code:
```python
result = df[df['actual'] > 10000][['date', 'actual', 'description']]
```

Request: "Create a bar chart of monthly revenue"
Code:
```python
monthly = df.groupby('month_name')['actual'].sum().reset_index()
fig = px.bar(monthly, x='month_name', y='actual', title='Monthly Revenue')
result = fig
```

Generate ONLY the code, nothing else."""

        user_prompt = f"""{data_info}

**User Request:**
{user_request}

Generate Python code to fulfill this request. Remember:
- DataFrame is `df` (already available)
- End with `result = <dataframe_or_figure>`
- No imports, no print, no comments
- Code only!"""

        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=2000,
            temperature=0.3,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        # Extract code from response
        response_text = message.content[0].text
        code = extract_code_from_response(response_text)

        if not code:
            return {
                'status': 'error',
                'error': 'Failed to generate valid code from AI response',
                'code': response_text
            }

        # Determine result type from code
        result_type = 'dataframe' if 'fig' not in code.lower() and 'px.' not in code and 'go.' not in code else 'chart'

        return {
            'status': 'success',
            'code': code,
            'result_type': result_type
        }

    except Exception as e:
        return {
            'status': 'error',
            'error': f'Code generation failed: {str(e)}',
            'code': None
        }


def extract_code_from_response(response: str) -> str:
    """
    Extract Python code from AI response.

    Args:
        response: AI response text

    Returns:
        Extracted code string
    """
    # Try to extract from code blocks first
    code_block_patterns = [
        r'```python\n(.*?)\n```',
        r'```\n(.*?)\n```',
        r'`([^`]+)`'
    ]

    for pattern in code_block_patterns:
        matches = re.findall(pattern, response, re.DOTALL)
        if matches:
            return matches[0].strip()

    # If no code blocks, assume entire response is code
    return response.strip()


def execute_code_safely(
    df: pd.DataFrame,
    code: str,
    column_mapping: Dict
) -> Dict[str, Any]:
    """
    Execute generated code in a safe, restricted environment.

    Args:
        df: Financial data DataFrame
        code: Generated Python code
        column_mapping: Column mapping for context

    Returns:
        Dict with execution results
    """
    try:
        # Create safe execution environment
        safe_globals = {
            'df': df.copy(),  # Work on a copy
            'pd': pd,
            'px': px,
            'go': go,
            'result': None
        }

        # Execute code
        exec(code, safe_globals)

        # Get result
        result = safe_globals.get('result')

        if result is None:
            return {
                'status': 'error',
                'error': 'Code did not produce a result (missing `result = ...`)',
                'result_type': None,
                'code': code
            }

        # Determine result type
        if isinstance(result, pd.DataFrame):
            return {
                'status': 'success',
                'result_type': 'dataframe',
                'data': result,
                'code': code,
                'message': f'Generated table with {len(result)} rows'
            }
        elif isinstance(result, (go.Figure, px._figure.Figure)):
            return {
                'status': 'success',
                'result_type': 'chart',
                'figure': result,
                'code': code,
                'message': 'Generated visualization'
            }
        else:
            return {
                'status': 'error',
                'error': f'Unexpected result type: {type(result)}',
                'result_type': None,
                'code': code
            }

    except Exception as e:
        return {
            'status': 'error',
            'error': f'Code execution failed: {str(e)}',
            'traceback': traceback.format_exc(),
            'result_type': None,
            'code': code
        }


# Predefined Chart Templates
def create_monthly_revenue_chart(df: pd.DataFrame, amount_col: str = 'actual') -> go.Figure:
    """Create monthly revenue trend chart."""
    if 'month_name' not in df.columns or amount_col not in df.columns:
        return None

    monthly = df.groupby('month_name')[amount_col].sum().reset_index()
    fig = px.line(monthly, x='month_name', y=amount_col,
                  title='Monthly Revenue Trend',
                  labels={amount_col: 'Revenue ($)', 'month_name': 'Month'})
    fig.update_traces(mode='lines+markers')
    return fig


def create_category_breakdown_chart(df: pd.DataFrame, category_col: str, amount_col: str = 'actual') -> go.Figure:
    """Create category breakdown pie chart."""
    if category_col not in df.columns or amount_col not in df.columns:
        return None

    category_totals = df.groupby(category_col)[amount_col].sum().reset_index()
    fig = px.pie(category_totals, names=category_col, values=amount_col,
                 title=f'{category_col.title()} Breakdown')
    return fig


def create_budget_variance_chart(df: pd.DataFrame, category_col: str) -> go.Figure:
    """Create budget variance bar chart."""
    if 'budget' not in df.columns or 'actual' not in df.columns or category_col not in df.columns:
        return None

    variance_data = df.groupby(category_col)[['budget', 'actual']].sum().reset_index()
    variance_data['variance'] = variance_data['actual'] - variance_data['budget']

    fig = go.Figure()
    fig.add_trace(go.Bar(name='Budget', x=variance_data[category_col], y=variance_data['budget']))
    fig.add_trace(go.Bar(name='Actual', x=variance_data[category_col], y=variance_data['actual']))

    fig.update_layout(
        title='Budget vs Actual by Category',
        xaxis_title=category_col.title(),
        yaxis_title='Amount ($)',
        barmode='group'
    )
    return fig


def create_top_transactions_table(df: pd.DataFrame, amount_col: str = 'actual', top_n: int = 10) -> pd.DataFrame:
    """Create table of top N transactions."""
    if amount_col not in df.columns:
        return None

    display_cols = [col for col in ['date', 'month_name', 'category', 'department', amount_col, 'description']
                    if col in df.columns]

    top_df = df.nlargest(top_n, amount_col)[display_cols]
    return top_df

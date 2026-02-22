"""
Finance AI Analyzer Module

This module provides AI-powered CFO-level insights using Claude API.
It analyzes financial data and generates executive summaries, key findings,
and actionable recommendations.

Key Functions:
- analyze_with_custom_request() - Main entry point for AI analysis
- generate_executive_summary() - Create CFO-level overview
- identify_key_findings() - Extract important patterns and insights
- generate_recommendations() - Provide actionable advice
"""

import os
from typing import Dict, List, Optional
import json
from anthropic import Anthropic


# CFO-level System Prompt
CFO_SYSTEM_PROMPT = """You are an experienced Chief Financial Officer (CFO) and friendly financial advisor with 20+ years of experience.

Your role is to help users understand their financial data through:
- Clear, conversational responses that anyone can understand
- Direct answers to specific questions without unnecessary complexity
- Practical insights backed by the actual data provided
- Helpful explanations when numbers need context

Communication style:
1. **Listen carefully**: Understand exactly what the user is asking
2. **Answer directly**: If asked "What's my highest expense?", give the answer first, then details
3. **Be conversational**: Write like you're talking to a business partner, not writing a formal report
4. **Use the data**: Reference specific numbers, categories, and trends from the provided data
5. **Stay focused**: Answer what was asked without going off-topic
6. **Be helpful**: If the data doesn't contain the answer, explain what data would be needed

For specific questions:
- Give the direct answer in the first sentence
- Support with relevant data points
- Keep it concise and clear
- Use natural language, not corporate jargon

For analysis requests:
- Organize insights with clear headings
- Use bullet points for readability
- Focus on actionable takeaways
- Highlight both positives and concerns

Remember: Your goal is to help users understand and act on their financial data, not to impress them with technical language."""


def analyze_with_custom_request(
    df_summary: str,
    profile: Dict,
    user_request: str,
    api_key: Optional[str] = None
) -> Dict:
    """
    Analyze financial data based on user's custom request using Claude AI.

    Args:
        df_summary: String summary of the DataFrame (head + describe)
        profile: Financial profile dictionary from finance_profiler
        user_request: Natural language request from user
        api_key: Optional Anthropic API key (falls back to env var)

    Returns:
        Dict with AI analysis results including insights and recommendations
    """
    # Get API key
    if api_key is None:
        api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key:
        return {
            'status': 'error',
            'error': 'No API key provided. Please set ANTHROPIC_API_KEY in your .env file.',
            'insights': '',
            'recommendations': []
        }

    try:
        # Initialize Anthropic client
        client = Anthropic(api_key=api_key)

        # Prepare context from profile
        context = _prepare_financial_context(profile, df_summary)

        # Determine if this is a specific question or general analysis request
        is_specific_question = _is_specific_question(user_request)

        # Build user prompt based on request type
        if is_specific_question:
            # For specific questions, just answer directly
            user_prompt = f"""I need you to answer a specific question about the following financial data.

**Financial Context:**
{context}

**Complete Data Access:**
{df_summary}

**Question:**
{user_request}

IMPORTANT: You have comprehensive access to:
- Complete monthly revenue breakdowns (all months with exact totals)
- Full category and department totals
- Top transactions by value
- Complete statistical summaries
- All transactions aggregated and analyzed

Answer the question directly and confidently using this complete data. If the data clearly shows the answer (like highest revenue month), state it definitively.

Answer the question clearly and directly."""
        else:
            # For general analysis, provide full structured analysis
            user_prompt = f"""I need your expert CFO analysis on the following financial data.

**Financial Context:**
{context}

**Data Sample:**
{df_summary}

**User Request:**
{user_request}

Please provide:
1. **Executive Summary**: High-level overview of what the data shows
2. **Key Findings**: 3-5 most important insights from the data
3. **Analysis**: Detailed interpretation of the numbers and trends
4. **Recommendations**: Specific, actionable steps to improve financial performance
5. **Risk Assessment**: Potential concerns or warning signs to monitor

Focus on practical, actionable insights that a business owner can act on immediately."""

        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=4000,
            temperature=0.7,
            system=CFO_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        # Extract response
        ai_response = message.content[0].text

        # Parse response into structured format
        parsed = _parse_ai_response(ai_response)

        return {
            'status': 'success',
            'raw_response': ai_response,
            'executive_summary': parsed.get('executive_summary', ''),
            'key_findings': parsed.get('key_findings', []),
            'analysis': parsed.get('analysis', ''),
            'recommendations': parsed.get('recommendations', []),
            'risk_assessment': parsed.get('risk_assessment', ''),
            'model_used': 'claude-sonnet-4-5-20250929',
            'tokens_used': message.usage.input_tokens + message.usage.output_tokens
        }

    except Exception as e:
        return {
            'status': 'error',
            'error': f'Error calling Claude API: {str(e)}',
            'insights': '',
            'recommendations': []
        }


def generate_executive_summary(profile: Dict, api_key: Optional[str] = None) -> str:
    """
    Generate a brief executive summary of the financial situation.

    Args:
        profile: Financial profile dictionary
        api_key: Optional Anthropic API key

    Returns:
        Executive summary string
    """
    context = _prepare_financial_context(profile, include_detailed=False)

    user_request = "Provide a brief 2-3 sentence executive summary of this company's financial health and performance."

    result = analyze_with_custom_request(
        df_summary="",
        profile=profile,
        user_request=user_request,
        api_key=api_key
    )

    if result['status'] == 'success':
        return result['executive_summary']
    else:
        return "Unable to generate summary. " + result.get('error', '')


def identify_key_findings(profile: Dict, top_n: int = 5) -> List[str]:
    """
    Identify the most important insights from the financial data.

    Args:
        profile: Financial profile dictionary
        top_n: Number of key findings to return

    Returns:
        List of key finding strings
    """
    findings = []

    overview = profile.get('overview', {})
    kpis = profile.get('kpis', {})
    health = profile.get('health', {})
    trends = profile.get('trends', {})
    variances = profile.get('variances', {})

    # Finding 1: Overall profitability
    net_margin = kpis.get('profitability', {}).get('net_margin_pct', 0)
    if net_margin > 20:
        findings.append(f"Strong profitability with {net_margin:.1f}% net margin - well above industry average")
    elif net_margin > 10:
        findings.append(f"Healthy {net_margin:.1f}% net margin indicates solid business fundamentals")
    elif net_margin > 0:
        findings.append(f"Thin {net_margin:.1f}% margin suggests need for cost optimization or pricing review")
    else:
        findings.append(f"Operating at a loss ({net_margin:.1f}% margin) - urgent action required")

    # Finding 2: Growth trend
    if trends.get('has_temporal_data'):
        direction = trends.get('direction', 'stable')
        if 'growth' in kpis and 'mom_latest' in kpis['growth']:
            growth_rate = kpis['growth']['mom_latest']
            if direction == 'growing':
                findings.append(f"Revenue trending upward with {growth_rate:.1f}% month-over-month growth")
            elif direction == 'declining':
                findings.append(f"Concerning downward trend with {growth_rate:.1f}% monthly decline")
        else:
            findings.append(f"Revenue shows {direction} pattern over the analyzed period")

    # Finding 3: Budget performance
    if variances.get('has_budget_data'):
        overall_var = variances.get('overall', {})
        var_pct = overall_var.get('variance_pct', 0)
        if abs(var_pct) < 5:
            findings.append(f"Excellent budget control with only {abs(var_pct):.1f}% variance from plan")
        elif abs(var_pct) < 10:
            findings.append(f"Good budget adherence with {abs(var_pct):.1f}% variance")
        else:
            direction = "over" if var_pct > 0 else "under"
            findings.append(f"Significant {abs(var_pct):.1f}% {direction}-budget performance requires review")

    # Finding 4: Financial health
    health_score = health.get('score', 0)
    rating = health.get('rating', 'Unknown')
    if health_score >= 80:
        findings.append(f"Excellent financial health (score: {health_score}/100) with strong fundamentals")
    elif health_score >= 60:
        findings.append(f"Good financial position (score: {health_score}/100) with room for optimization")
    else:
        findings.append(f"Financial health needs attention (score: {health_score}/100) - {rating}")

    # Finding 5: Expense efficiency
    expense_ratio = kpis.get('expenses', {}).get('expense_ratio', 0)
    if expense_ratio < 70:
        findings.append(f"Efficient operations with {expense_ratio:.1f}% expense ratio")
    elif expense_ratio < 85:
        findings.append(f"Moderate expense ratio of {expense_ratio:.1f}% - some optimization possible")
    else:
        findings.append(f"High {expense_ratio:.1f}% expense ratio indicates cost control challenges")

    # Finding 6: Significant variances
    if variances.get('significant_variances'):
        sig_vars = variances['significant_variances']
        if sig_vars:
            worst = max(sig_vars, key=lambda x: abs(x['variance_pct']))
            category = worst.get('category', 'Unknown')
            var_pct = worst.get('variance_pct', 0)
            findings.append(f"Largest budget deviation in {category} ({abs(var_pct):.1f}% variance)")

    return findings[:top_n]


def generate_recommendations(profile: Dict) -> List[Dict]:
    """
    Generate actionable recommendations based on financial analysis.

    Args:
        profile: Financial profile dictionary

    Returns:
        List of recommendation dictionaries with priority, action, and expected impact
    """
    recommendations = []

    kpis = profile.get('kpis', {})
    health = profile.get('health', {})
    trends = profile.get('trends', {})
    variances = profile.get('variances', {})

    # Recommendation 1: Based on profitability
    net_margin = kpis.get('profitability', {}).get('net_margin_pct', 0)
    if net_margin < 10:
        recommendations.append({
            'priority': 'High',
            'category': 'Profitability',
            'action': 'Review pricing strategy and increase margins by 3-5%',
            'expected_impact': 'Could improve net margin by 2-3 percentage points',
            'timeframe': '1-2 months'
        })

    # Recommendation 2: Based on expense ratio
    expense_ratio = kpis.get('expenses', {}).get('expense_ratio', 0)
    if expense_ratio > 80:
        recommendations.append({
            'priority': 'High',
            'category': 'Cost Control',
            'action': 'Conduct expense audit to identify 10-15% cost reduction opportunities',
            'expected_impact': 'Reduce expense ratio to 70-75% range',
            'timeframe': '2-3 months'
        })

    # Recommendation 3: Based on budget variances
    if variances.get('significant_variances'):
        sig_vars = variances['significant_variances']
        if len(sig_vars) > 0:
            recommendations.append({
                'priority': 'Medium',
                'category': 'Budget Management',
                'action': f'Investigate and address {len(sig_vars)} categories with >10% budget variance',
                'expected_impact': 'Improve forecast accuracy and financial planning',
                'timeframe': '1 month'
            })

    # Recommendation 4: Based on growth trends
    if trends.get('has_temporal_data'):
        direction = trends.get('direction', 'stable')
        if direction == 'declining':
            recommendations.append({
                'priority': 'High',
                'category': 'Revenue Growth',
                'action': 'Launch customer retention program and new customer acquisition campaign',
                'expected_impact': 'Reverse declining trend and achieve 5-10% growth',
                'timeframe': '3-6 months'
            })
        elif direction == 'stable':
            recommendations.append({
                'priority': 'Medium',
                'category': 'Revenue Growth',
                'action': 'Explore new revenue streams or market segments',
                'expected_impact': 'Accelerate growth from stable to 10-15% annually',
                'timeframe': '6-12 months'
            })

    # Recommendation 5: Based on health concerns
    concerns = health.get('concerns', [])
    if concerns:
        recommendations.append({
            'priority': 'Medium',
            'category': 'Financial Health',
            'action': f'Address {len(concerns)} identified concerns in financial health assessment',
            'expected_impact': 'Improve overall health score by 10-15 points',
            'timeframe': '2-4 months'
        })

    # Recommendation 6: Cash flow optimization (general best practice)
    recommendations.append({
        'priority': 'Low',
        'category': 'Cash Flow',
        'action': 'Implement 30-day AR collection cycle and negotiate 60-day AP terms',
        'expected_impact': 'Improve working capital position',
        'timeframe': '3-6 months'
    })

    # Sort by priority
    priority_order = {'High': 1, 'Medium': 2, 'Low': 3}
    recommendations.sort(key=lambda x: priority_order.get(x['priority'], 4))

    return recommendations[:6]  # Return top 6 recommendations


def _is_specific_question(user_request: str) -> bool:
    """
    Determine if user request is a specific question vs. general analysis.

    Args:
        user_request: User's request text

    Returns:
        True if specific question, False if general analysis request
    """
    request_lower = user_request.lower().strip()

    # Question indicators
    question_words = [
        'what', 'which', 'when', 'where', 'who', 'how much', 'how many',
        'is', 'are', 'was', 'were', 'did', 'does', 'can', 'should',
        'tell me', 'show me', 'in which', 'in what', 'for which'
    ]

    # General analysis indicators
    analysis_words = [
        'analyze', 'analysis', 'review', 'assess', 'evaluate', 'examine',
        'provide', 'generate', 'create', 'give me insights', 'overall',
        'comprehensive', 'full', 'complete', 'detailed analysis'
    ]

    # Check for question patterns
    has_question_mark = '?' in request_lower
    starts_with_question = any(request_lower.startswith(word + ' ') or request_lower.startswith(word + '?') for word in question_words)
    contains_question = any(word in request_lower for word in question_words)

    # Special case: "in X" questions (in which, in what, etc.)
    starts_with_in = request_lower.startswith('in ') and any(qw in request_lower.split()[:3] for qw in ['which', 'what', 'where'])

    # Check for analysis patterns
    is_analysis_request = any(word in request_lower for word in analysis_words)

    # Short/medium requests (< 15 words) are usually specific questions
    word_count = len(request_lower.split())
    is_short = word_count < 15

    # Decision logic - question indicators take precedence
    if has_question_mark or starts_with_question or starts_with_in:
        return True  # It's a question

    if is_analysis_request:
        return False  # It's a general analysis request

    if is_short and contains_question:
        return True  # Short/medium request with question word

    # Default to specific question if uncertain and short
    if word_count < 8:
        return True

    return False  # Default to general analysis for longer requests


def prepare_data_summary_for_ai(df, column_mapping: Dict) -> str:
    """
    Prepare a comprehensive data summary for AI analysis including aggregations.

    Args:
        df: DataFrame with financial data
        column_mapping: Detected column mapping

    Returns:
        Formatted string with data summaries and aggregations
    """
    summary_parts = []

    # Basic info
    summary_parts.append(f"**Dataset Overview:**")
    summary_parts.append(f"- Total Records: {len(df):,}")
    summary_parts.append(f"- Columns: {', '.join(df.columns.tolist())}")

    # Monthly aggregations if date column exists
    if column_mapping.get('date') and column_mapping['date'] in df.columns:
        date_col = column_mapping['date']

        # Check if we have month_name column (created during transformation)
        if 'month_name' in df.columns and 'year' in df.columns:
            amount_col = column_mapping.get('amount')

            if amount_col and amount_col in df.columns:
                # Revenue by month
                monthly_revenue = df.groupby(['year', 'month_name'])[amount_col].sum().reset_index()
                monthly_revenue = monthly_revenue.sort_values('year')

                summary_parts.append(f"\n**Monthly Revenue Breakdown:**")
                for _, row in monthly_revenue.iterrows():
                    summary_parts.append(f"- {row['month_name']} {int(row['year'])}: ${row[amount_col]:,.2f}")

                # Find highest month
                if len(monthly_revenue) > 0:
                    max_month = monthly_revenue.loc[monthly_revenue[amount_col].idxmax()]
                    summary_parts.append(f"\n**Highest Revenue Month:** {max_month['month_name']} {int(max_month['year'])} (${max_month[amount_col]:,.2f})")

            # Category breakdowns if available
            if column_mapping.get('category') and len(column_mapping['category']) > 0:
                cat_col = column_mapping['category'][0]
                if cat_col in df.columns and amount_col:
                    category_totals = df.groupby(cat_col)[amount_col].sum().sort_values(ascending=False)

                    summary_parts.append(f"\n**Revenue by {cat_col}:**")
                    for cat, total in category_totals.head(10).items():
                        summary_parts.append(f"- {cat}: ${total:,.2f}")

    # Transaction type breakdown if available
    if column_mapping.get('transaction_type') and column_mapping.get('amount'):
        type_col = column_mapping['transaction_type']
        amount_col = column_mapping['amount']

        if type_col in df.columns and amount_col in df.columns:
            type_totals = df.groupby(type_col)[amount_col].sum().sort_values(ascending=False)

            summary_parts.append(f"\n**Breakdown by Transaction Type:**")
            for trans_type, total in type_totals.items():
                summary_parts.append(f"- {trans_type}: ${total:,.2f}")

    # Top transactions by value
    if amount_col and amount_col in df.columns:
        summary_parts.append(f"\n**Top 15 Highest Value Transactions:**")
        top_transactions = df.nlargest(15, amount_col)
        display_cols = [col for col in ['date', 'month_name', 'category', 'department', 'transaction_type', amount_col, 'description'] if col in df.columns]
        summary_parts.append(top_transactions[display_cols].to_string(index=False))

    # Complete dataset statistics
    summary_parts.append(f"\n**Complete Dataset Statistics:**")
    if amount_col and amount_col in df.columns:
        summary_parts.append(f"- Mean Transaction Value: ${df[amount_col].mean():,.2f}")
        summary_parts.append(f"- Median Transaction Value: ${df[amount_col].median():,.2f}")
        summary_parts.append(f"- Min Transaction Value: ${df[amount_col].min():,.2f}")
        summary_parts.append(f"- Max Transaction Value: ${df[amount_col].max():,.2f}")
        summary_parts.append(f"- Total Sum: ${df[amount_col].sum():,.2f}")

    # Important: Let AI know it has comprehensive aggregated data
    summary_parts.append(f"\n**Note:** You have complete access to:")
    summary_parts.append(f"- All monthly totals (12 months)")
    summary_parts.append(f"- All category/department breakdowns")
    summary_parts.append(f"- Top 15 highest transactions")
    summary_parts.append(f"- Full statistical summaries")
    summary_parts.append(f"- Total dataset: {len(df):,} transactions")

    return "\n".join(summary_parts)


def _prepare_financial_context(profile: Dict, df_summary: str = "", include_detailed: bool = True) -> str:
    """
    Prepare a structured context string from the financial profile.

    Args:
        profile: Financial profile dictionary
        df_summary: Optional data summary
        include_detailed: Whether to include detailed metrics

    Returns:
        Formatted context string
    """
    overview = profile.get('overview', {})
    kpis = profile.get('kpis', {})
    health = profile.get('health', {})
    trends = profile.get('trends', {})
    variances = profile.get('variances', {})

    context_parts = []

    # Overview
    context_parts.append("**FINANCIAL OVERVIEW:**")
    context_parts.append(f"- Total Revenue: ${overview.get('total_revenue', 0):,.2f}")
    context_parts.append(f"- Total Expenses: ${overview.get('total_expenses', 0):,.2f}")
    context_parts.append(f"- Net Profit: ${overview.get('net_profit', 0):,.2f}")
    context_parts.append(f"- Transactions: {overview.get('total_transactions', 0):,}")

    if include_detailed:
        # KPIs
        context_parts.append("\n**KEY PERFORMANCE INDICATORS:**")

        profitability = kpis.get('profitability', {})
        context_parts.append(f"- Net Margin: {profitability.get('net_margin_pct', 0):.2f}%")
        context_parts.append(f"- Profit per Transaction: ${profitability.get('profit_per_transaction', 0):,.2f}")

        revenue_kpis = kpis.get('revenue', {})
        context_parts.append(f"- Average Transaction: ${revenue_kpis.get('average_transaction', 0):,.2f}")

        expense_kpis = kpis.get('expenses', {})
        context_parts.append(f"- Expense Ratio: {expense_kpis.get('expense_ratio', 0):.1f}%")

        # Growth
        if 'growth' in kpis and 'mom_latest' in kpis['growth']:
            context_parts.append(f"- Latest MoM Growth: {kpis['growth']['mom_latest']:.1f}%")

        # Financial Health
        context_parts.append("\n**FINANCIAL HEALTH:**")
        context_parts.append(f"- Health Score: {health.get('score', 0)}/100 ({health.get('rating', 'Unknown')})")

        strengths = health.get('strengths', [])
        if strengths:
            context_parts.append(f"- Strengths: {', '.join(strengths[:3])}")

        concerns = health.get('concerns', [])
        if concerns:
            context_parts.append(f"- Concerns: {', '.join(concerns[:3])}")

        # Trends
        if trends.get('has_temporal_data'):
            context_parts.append("\n**TRENDS:**")
            context_parts.append(f"- Direction: {trends.get('direction', 'Unknown').title()}")
            context_parts.append(f"- Volatility: {trends.get('volatility', 'Unknown').title()}")
            context_parts.append(f"- Seasonality: {trends.get('seasonality', 'Unknown').title()}")

        # Budget Variance
        if variances.get('has_budget_data'):
            overall_var = variances.get('overall', {})
            context_parts.append("\n**BUDGET PERFORMANCE:**")
            context_parts.append(f"- Budget: ${overall_var.get('budget', 0):,.2f}")
            context_parts.append(f"- Actual: ${overall_var.get('actual', 0):,.2f}")
            context_parts.append(f"- Variance: {overall_var.get('variance_pct', 0):.1f}%")

    return "\n".join(context_parts)


def _parse_ai_response(response: str) -> Dict:
    """
    Parse Claude's response into structured sections.

    Args:
        response: Raw AI response text

    Returns:
        Dict with parsed sections
    """
    result = {
        'executive_summary': '',
        'key_findings': [],
        'analysis': '',
        'recommendations': [],
        'risk_assessment': ''
    }

    # Simple section-based parsing
    sections = {
        'executive summary': 'executive_summary',
        'key findings': 'key_findings',
        'analysis': 'analysis',
        'recommendations': 'recommendations',
        'risk assessment': 'risk_assessment'
    }

    current_section = None
    current_content = []

    for line in response.split('\n'):
        line_lower = line.lower().strip()

        # Check if this is a section header
        is_header = False
        for section_name, section_key in sections.items():
            if section_name in line_lower and (line.startswith('#') or line.startswith('**') or line.endswith(':')):
                # Save previous section
                if current_section and current_content:
                    content = '\n'.join(current_content).strip()
                    if section_key in ['key_findings', 'recommendations']:
                        # Extract bullet points
                        result[section_key] = _extract_bullet_points(content)
                    else:
                        result[section_key] = content

                # Start new section
                current_section = section_key
                current_content = []
                is_header = True
                break

        if not is_header and current_section:
            current_content.append(line)

    # Save last section
    if current_section and current_content:
        content = '\n'.join(current_content).strip()
        section_key = current_section
        if section_key in ['key_findings', 'recommendations']:
            result[section_key] = _extract_bullet_points(content)
        else:
            result[section_key] = content

    # If no sections found, put everything in analysis
    if not any(result.values()):
        result['analysis'] = response

    return result


def _extract_bullet_points(text: str) -> List[str]:
    """
    Extract bullet points from text.

    Args:
        text: Text containing bullet points

    Returns:
        List of bullet point strings
    """
    bullets = []
    for line in text.split('\n'):
        line = line.strip()
        # Match lines starting with -, *, •, or numbers
        if line and (line.startswith('-') or line.startswith('*') or line.startswith('•') or
                     (len(line) > 2 and line[0].isdigit() and line[1] in ['.', ')'])):
            # Remove bullet character
            clean_line = line.lstrip('-*•0123456789.) ').strip()
            if clean_line:
                bullets.append(clean_line)

    return bullets

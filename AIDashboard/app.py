"""
Finance AI Dashboard - Main Application

An AI-powered financial analysis dashboard that automatically analyzes business
financial data and generates CFO-level insights with interactive visualizations.
"""

import streamlit as st
import pandas as pd
from pathlib import Path

# Import implemented modules
from modules.finance_data_processor import load_and_validate_financial_data, get_data_summary
from modules.finance_profiler import profile_financial_data
from modules.finance_ai_analyzer import (
    analyze_with_custom_request,
    identify_key_findings,
    generate_recommendations,
    prepare_data_summary_for_ai
)
from modules.finance_visualizer import execute_data_request

# Page configuration
st.set_page_config(
    page_title="Finance AI Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Dark Mode CSS - Hide deploy button and style everything
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Main app background */
    .stApp {
        background-color: #0F172A;
        font-family: 'Inter', sans-serif;
        color: #E2E8F0;
    }

    /* Main content area */
    .main .block-container {
        padding: 28px 40px 40px 40px;
        max-width: 1600px;
    }

    /* HIDE DEPLOY BUTTON AND STREAMLIT BRANDING */
    #MainMenu {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    header {visibility: visible !important;}

    /* Hide the deploy button specifically */
    button[kind="header"]:not([data-testid="baseButton-headerNoPadding"]) {
        display: none !important;
    }

    /* Make sidebar toggle button SUPER VISIBLE */
    button[data-testid="baseButton-headerNoPadding"],
    button[kind="headerNoPadding"] {
        visibility: visible !important;
        display: flex !important;
        background: linear-gradient(135deg, #EA580C, #F59E0B) !important;
        border: 2px solid #FB923C !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 10px 14px !important;
        margin: 8px !important;
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.6) !important;
    }

    button[data-testid="baseButton-headerNoPadding"]:hover,
    button[kind="headerNoPadding"]:hover {
        background: linear-gradient(135deg, #C2410C, #D97706) !important;
        box-shadow: 0 6px 16px rgba(234, 88, 12, 0.8) !important;
    }

    /* Style collapsed sidebar control button */
    button[data-testid="collapsedControl"] {
        visibility: visible !important;
        display: flex !important;
        background: linear-gradient(135deg, #EA580C, #F59E0B) !important;
        border: 3px solid #FB923C !important;
        color: white !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.6) !important;
        font-size: 20px !important;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E293B 0%, #0F172A 100%);
        border-right: 1px solid #334155;
        padding: 1.5rem 0.75rem;
    }

    section[data-testid="stSidebar"] .stMarkdown {
        color: #E2E8F0;
    }

    /* Sidebar cards */
    .sidebar-card {
        background: linear-gradient(135deg, #1E293B 0%, #27364B 100%);
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
    }

    .sidebar-card-header {
        color: #FB923C;
        font-weight: 700;
        font-size: 0.95rem;
        letter-spacing: 0.8px;
        margin-bottom: 0.75rem;
        font-family: 'Inter', sans-serif;
        text-shadow: 0 0 8px rgba(251, 146, 60, 0.4);
    }

    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #EA580C 0%, #F59E0B 100%);
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
        font-family: 'Inter', sans-serif;
    }

    .stButton button:hover {
        background: linear-gradient(135deg, #C2410C 0%, #D97706 100%);
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.4);
    }

    /* Metrics - Enhanced with gradients and shadows */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%) !important;
        border: 4px solid #FBBF24 !important;
        border-radius: 12px !important;
        padding: 1.5rem 1.25rem !important;
        box-shadow: 0 4px 20px rgba(251, 191, 36, 0.5), 0 0 40px rgba(251, 146, 60, 0.3) !important;
        transition: all 0.3s ease !important;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 24px rgba(251, 191, 36, 0.6), 0 0 50px rgba(251, 146, 60, 0.4) !important;
        border-color: #FDE047 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #FFF7ED !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
    }

    div[data-testid="stMetricLabel"] {
        visibility: visible !important;
        display: block !important;
        opacity: 1 !important;
        color: #FDE047 !important;
        font-weight: 800 !important;
        font-size: 1.1rem !important;
        letter-spacing: 1.8px !important;
        text-transform: uppercase !important;
        text-shadow: 0 3px 10px rgba(0, 0, 0, 1), 0 0 40px rgba(253, 224, 71, 0.9) !important;
        background: linear-gradient(135deg, rgba(251, 191, 36, 0.4), rgba(251, 146, 60, 0.3)) !important;
        padding: 6px 12px !important;
        border-radius: 8px !important;
        border: 2px solid rgba(253, 224, 71, 0.5) !important;
        margin-bottom: 10px !important;
        min-height: 30px !important;
    }

    div[data-testid="stMetricLabel"] > * {
        visibility: visible !important;
        opacity: 1 !important;
        color: #FDE047 !important;
    }

    div[data-testid="stMetricDelta"] {
        font-size: 0.9rem;
        font-weight: 500;
    }

    /* Charts - Enhanced containers */
    div[data-testid="stPlotlyChart"] {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.3) 0%, rgba(15, 23, 42, 0.3) 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }

    div[data-testid="stPlotlyChart"]:hover {
        border-color: #475569;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
    }

    /* Cards with gradient background */
    .insight-card {
        background: linear-gradient(135deg, #1E293B 0%, #27364B 100%);
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }

    /* Text inputs */
    .stTextInput input, .stTextArea textarea {
        background-color: #1E293B !important;
        border: 1px solid #475569 !important;
        color: #E2E8F0 !important;
        border-radius: 6px !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #FB923C !important;
        box-shadow: 0 0 0 2px rgba(251, 146, 60, 0.2) !important;
    }

    /* File uploader */
    section[data-testid="stFileUploadDropzone"] {
        background-color: #1E293B;
        border: 2px dashed #475569;
        border-radius: 8px;
    }

    section[data-testid="stFileUploadDropzone"]:hover {
        border-color: #FB923C;
    }

    /* Checkboxes - Make labels SUPER BRIGHT and visible */
    .stCheckbox {
        color: #FFFFFF !important;
    }

    .stCheckbox label {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.3) !important;
    }

    .stCheckbox label span {
        color: #FFFFFF !important;
    }

    .stCheckbox label p {
        color: #FFFFFF !important;
    }

    /* Checkbox input */
    input[type="checkbox"] {
        border: 2px solid #FB923C !important;
        width: 20px !important;
        height: 20px !important;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #1E293B;
        border-radius: 6px;
        color: #E2E8F0;
    }

    /* Success/Error/Warning messages */
    .stSuccess, .stError, .stWarning, .stInfo {
        background-color: #1E293B;
        border-radius: 6px;
    }

    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        color: #FFF7ED;
        font-family: 'Inter', sans-serif;
    }

    /* Dataframe styling */
    div[data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }

    ::-webkit-scrollbar-track {
        background: #0F172A;
        border-radius: 6px;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #475569 0%, #334155 100%);
        border-radius: 6px;
        border: 2px solid #0F172A;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #64748B 0%, #475569 100%);
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point"""

    # App header
    st.markdown("""
    <div style='text-align: center; padding: 1.5rem 0 2rem 0;'>
        <h1 style='font-size: 2.5rem; font-weight: 700; background: linear-gradient(135deg, #FB923C 0%, #F59E0B 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;'>
            💰 Finance AI Dashboard
        </h1>
        <p style='color: #94A3B8; font-size: 1rem;'>Transform Financial Data into Actionable Insights</p>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar - SIMPLE DESIGN WITH ONLY UPLOAD AND CHATBOT
    with st.sidebar:
        # Upload Section
        st.markdown("""
        <div class="sidebar-card">
            <div class="sidebar-card-header">⬆ UPLOAD DATA</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Upload CSV file",
            type=['csv'],
            help="Upload your financial data CSV file",
            label_visibility="collapsed"
        )

        # Chatbot Section - ALWAYS VISIBLE
        if uploaded_file is not None:
            st.markdown("""
            <div class="sidebar-card">
                <div class="sidebar-card-header">🤖 ASK AI CHATBOT</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <p style='color: #E2E8F0; font-size: 0.9rem; margin-bottom: 0.75rem; line-height: 1.5;'>
                Ask questions about your financial data:
            </p>
            """, unsafe_allow_html=True)

            user_question = st.text_area(
                "Your question",
                placeholder="e.g., What are my top expense categories?",
                height=100,
                label_visibility="collapsed",
                key="sidebar_chatbot"
            )

            if st.button("💬 Get Answer", use_container_width=True, type="primary"):
                if user_question:
                    with st.spinner("Thinking..."):
                        try:
                            # Need to load data first
                            df, validation_report = load_and_validate_financial_data(uploaded_file)
                            column_mapping = validation_report['detected_columns']
                            profile = profile_financial_data(df, column_mapping)
                            data_summary = prepare_data_summary_for_ai(df, column_mapping)
                            result = analyze_with_custom_request(data_summary, profile, user_question)

                            # Store in session state to display in main area
                            st.session_state.chatbot_question = user_question
                            st.session_state.chatbot_result = result

                            # Show brief confirmation in sidebar
                            st.success("✅ Answer generated! Check the main dashboard below.")
                        except Exception as e:
                            st.session_state.chatbot_question = user_question
                            st.session_state.chatbot_result = {
                                'status': 'error',
                                'error': 'Unable to process your question. Please make sure you have uploaded a valid CSV file and your API key is configured correctly.'
                            }
                            st.error("❌ Error - Check main dashboard for details")
                else:
                    st.warning("Please enter a question")

        # Hide Sidebar Tip
        st.markdown("""
        <div style='margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #334155;'>
            <p style='color: #94A3B8; font-size: 0.75rem; line-height: 1.5; text-align: center;'>
                💡 Click the <strong style='color: #FB923C;'>← arrow</strong> at top-left to hide this sidebar
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Set variables for removed checkboxes (all False since they're removed)
    show_insights = False
    show_data_chars = False
    show_ai_qa = False
    show_dynamic_viz = False

    # Main content area
    if uploaded_file is None:
        # Welcome screen
        st.markdown("""
        <div style='text-align: center; padding: 3rem 2rem; background: linear-gradient(135deg, rgba(234, 88, 12, 0.08) 0%, rgba(245, 158, 11, 0.08) 100%); border-radius: 12px; border: 1px solid #334155; margin: 2rem 0;'>
            <h3 style='color: #FFF7ED; font-size: 1.5rem; font-weight: 600; margin-bottom: 1rem;'>Get Started</h3>
            <p style='font-size: 1rem; color: #CBD5E1; max-width: 700px; margin: 0 auto; line-height: 1.7;'>
                Upload your financial data CSV file using the sidebar to begin analysis.
                The dashboard will automatically analyze your data and generate visualizations.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Feature cards
        col1, col2, col3 = st.columns(3, gap="large")

        with col1:
            st.markdown("""
            <div class='insight-card' style='text-align: center; height: 100%;'>
                <div style='font-size: 2.5rem; margin-bottom: 1rem; color: #FB923C;'>📊</div>
                <h3 style='color: #FFF7ED; margin-bottom: 1rem; font-size: 1.125rem; font-weight: 600;'>Visual Analytics</h3>
                <p style='color: #CBD5E1; font-size: 0.875rem; line-height: 1.7;'>
                    Interactive charts, graphs, and tables showing your financial trends and patterns.
                </p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class='insight-card' style='text-align: center; height: 100%;'>
                <div style='font-size: 2.5rem; margin-bottom: 1rem; color: #FB923C;'>🤖</div>
                <h3 style='color: #FFF7ED; margin-bottom: 1rem; font-size: 1.125rem; font-weight: 600;'>AI Insights</h3>
                <p style='color: #CBD5E1; font-size: 0.875rem; line-height: 1.7;'>
                    Optional AI-powered analysis and recommendations (toggle in sidebar).
                </p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class='insight-card' style='text-align: center; height: 100%;'>
                <div style='font-size: 2.5rem; margin-bottom: 1rem; color: #FB923C;'>⚡</div>
                <h3 style='color: #FFF7ED; margin-bottom: 1rem; font-size: 1.125rem; font-weight: 600;'>Instant Analysis</h3>
                <p style='color: #CBD5E1; font-size: 0.875rem; line-height: 1.7;'>
                    Get results in seconds with automatic data validation and processing.
                </p>
            </div>
            """, unsafe_allow_html=True)

    else:
        # File uploaded - show analysis
        st.success(f"✅ File uploaded: {uploaded_file.name}")

        # Load and validate data
        try:
            with st.spinner("Loading and validating data..."):
                df, validation_report = load_and_validate_financial_data(uploaded_file)
                column_mapping = validation_report['detected_columns']

            # Check if there's a chatbot response to show
            has_chatbot_response = 'chatbot_question' in st.session_state and 'chatbot_result' in st.session_state

            # Display validation results
            if validation_report['status'] == 'error':
                # If there's a chatbot response, skip the error messages and show only the chatbot Q&A
                if has_chatbot_response:
                    st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)

                    result = st.session_state.chatbot_result
                    question = st.session_state.chatbot_question

                    # Display the question
                    st.markdown(f"""
                    <div style='background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(147, 51, 234, 0.15) 100%);
                                border: 2px solid #3B82F6;
                                border-radius: 12px;
                                padding: 1.5rem;
                                margin-bottom: 1.5rem;
                                box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2);'>
                        <div style='display: flex; align-items: center; margin-bottom: 0.8rem;'>
                            <span style='font-size: 1.5rem; margin-right: 0.8rem;'>💬</span>
                            <h3 style='color: #60A5FA; font-size: 1.25rem; font-weight: 600; margin: 0;'>Your Question</h3>
                        </div>
                        <p style='color: #E2E8F0; font-size: 1rem; line-height: 1.6; margin: 0; padding-left: 2.3rem;'>
                            {question}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    # Display the answer
                    if result.get('status') == 'error':
                        st.markdown(f"""
                        <div style='background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.15) 100%);
                                    border: 2px solid #EF4444;
                                    border-radius: 12px;
                                    padding: 1.5rem;
                                    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2);'>
                            <div style='display: flex; align-items: center; margin-bottom: 0.8rem;'>
                                <span style='font-size: 1.5rem; margin-right: 0.8rem;'>❌</span>
                                <h3 style='color: #FCA5A5; font-size: 1.25rem; font-weight: 600; margin: 0;'>Error</h3>
                            </div>
                            <p style='color: #E2E8F0; font-size: 0.95rem; line-height: 1.6; margin: 0; padding-left: 2.3rem;'>
                                {result.get('error', 'Unknown error occurred')}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        answer_text = result.get('raw_response', '')
                        # Display answer in a clean, professional card
                        st.markdown("""
                        <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.4) 0%, rgba(15, 23, 42, 0.4) 100%);
                                    border-left: 4px solid #10B981;
                                    border-radius: 8px;
                                    padding: 1.5rem;
                                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
                                    color: #E2E8F0;
                                    font-size: 0.95rem;
                                    line-height: 1.8;'>
                        """, unsafe_allow_html=True)

                        # Use st.markdown to properly render markdown formatting
                        st.markdown(answer_text)

                        st.markdown("</div>", unsafe_allow_html=True)
                else:
                    # No chatbot response - show error messages and troubleshooting tips
                    st.markdown("""
                    <div style='background: rgba(239, 68, 68, 0.1); border-left: 4px solid #EF4444; padding: 16px; border-radius: 6px; margin: 16px 0;'>
                        <h4 style='color: #FCA5A5; margin: 0 0 12px 0;'>❌ Data Validation Failed</h4>
                    </div>
                    """, unsafe_allow_html=True)

                    for error in validation_report['errors']:
                        st.error(f"• {error}")

                    # Add helpful tips based on error type
                    error_text = ' '.join(validation_report['errors']).lower()
                    st.markdown("""
                    <div style='background: rgba(59, 130, 246, 0.1); border-left: 4px solid #3B82F6; padding: 16px; border-radius: 6px; margin: 16px 0;'>
                        <h4 style='color: #60A5FA; margin: 0 0 12px 0;'>💡 Troubleshooting Tips</h4>
                        <ul style='color: #E2E8F0; font-size: 0.9rem; line-height: 1.7; margin: 0; padding-left: 20px;'>
                    """, unsafe_allow_html=True)

                    if 'no columns to parse' in error_text or 'empty' in error_text:
                        st.markdown("<li>Check if your CSV file is properly formatted with headers</li>", unsafe_allow_html=True)
                        st.markdown("<li>Make sure the file is not empty and contains data rows</li>", unsafe_allow_html=True)
                        st.markdown("<li>Try opening the CSV in a text editor to verify its structure</li>", unsafe_allow_html=True)
                    elif 'encoding' in error_text:
                        st.markdown("<li>Try saving your CSV file with UTF-8 encoding</li>", unsafe_allow_html=True)
                        st.markdown("<li>Remove any special characters from column names</li>", unsafe_allow_html=True)
                    else:
                        st.markdown("<li>Ensure your CSV has columns like: Date, Amount, Category</li>", unsafe_allow_html=True)
                        st.markdown("<li>Check that numeric values don't contain special formatting</li>", unsafe_allow_html=True)
                        st.markdown("<li>Verify that dates are in a consistent format</li>", unsafe_allow_html=True)

                    st.markdown("</ul></div>", unsafe_allow_html=True)

                return

            # Show warnings if any
            if validation_report['warnings']:
                with st.expander("⚠️ Validation Warnings", expanded=False):
                    for warning in validation_report['warnings']:
                        st.warning(f"• {warning}")

            # Calculate financial profile
            with st.spinner("Calculating financial metrics..."):
                profile = profile_financial_data(df, column_mapping)

            # ========== KEY METRICS (ALWAYS SHOWN) ==========
            st.markdown("<div style='margin-bottom: 18px;'></div>", unsafe_allow_html=True)

            overview = profile['overview']
            kpis = profile['kpis']

            # Top Metrics Row - Custom HTML Scorecards
            col1, col2, col3, col4 = st.columns(4, gap="large")

            revenue = overview['total_revenue']
            expenses = overview['total_expenses']
            profit = overview['net_profit']
            transactions = overview.get('total_transactions', 0)
            avg_transaction = revenue / transactions if transactions > 0 else 0
            margin = (profit/revenue*100) if revenue > 0 else 0

            with col1:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%);
                            border: 3px solid #FB923C;
                            border-radius: 12px;
                            padding: 1.5rem 1.25rem;
                            box-shadow: 0 4px 16px rgba(251, 146, 60, 0.3), 0 2px 8px rgba(0, 0, 0, 0.4);'>
                    <div style='color: #FDBA74;
                                font-weight: 700;
                                font-size: 0.95rem;
                                letter-spacing: 1.2px;
                                text-transform: uppercase;
                                text-shadow: 0 2px 6px rgba(0, 0, 0, 0.6);
                                background: linear-gradient(135deg, rgba(251, 146, 60, 0.25), rgba(234, 88, 12, 0.2));
                                padding: 6px 12px;
                                border-radius: 6px;
                                border: 1px solid rgba(251, 146, 60, 0.4);
                                display: inline-block;
                                margin-bottom: 10px;'>
                        ↗ TOTAL REVENUE
                    </div>
                    <div style='color: #FFF7ED;
                                font-size: 2rem;
                                font-weight: 700;
                                text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);'>
                        ${revenue:,.0f}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%);
                            border: 3px solid #FB923C;
                            border-radius: 12px;
                            padding: 1.5rem 1.25rem;
                            box-shadow: 0 4px 16px rgba(251, 146, 60, 0.3), 0 2px 8px rgba(0, 0, 0, 0.4);'>
                    <div style='color: #FDBA74;
                                font-weight: 700;
                                font-size: 0.95rem;
                                letter-spacing: 1.2px;
                                text-transform: uppercase;
                                text-shadow: 0 2px 6px rgba(0, 0, 0, 0.6);
                                background: linear-gradient(135deg, rgba(251, 146, 60, 0.25), rgba(234, 88, 12, 0.2));
                                padding: 6px 12px;
                                border-radius: 6px;
                                border: 1px solid rgba(251, 146, 60, 0.4);
                                display: inline-block;
                                margin-bottom: 10px;'>
                        ↘ TOTAL EXPENSES
                    </div>
                    <div style='color: #FFF7ED;
                                font-size: 2rem;
                                font-weight: 700;
                                text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);'>
                        ${expenses:,.0f}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%);
                            border: 3px solid #FB923C;
                            border-radius: 12px;
                            padding: 1.5rem 1.25rem;
                            box-shadow: 0 4px 16px rgba(251, 146, 60, 0.3), 0 2px 8px rgba(0, 0, 0, 0.4);'>
                    <div style='color: #FDBA74;
                                font-weight: 700;
                                font-size: 0.95rem;
                                letter-spacing: 1.2px;
                                text-transform: uppercase;
                                text-shadow: 0 2px 6px rgba(0, 0, 0, 0.6);
                                background: linear-gradient(135deg, rgba(251, 146, 60, 0.25), rgba(234, 88, 12, 0.2));
                                padding: 6px 12px;
                                border-radius: 6px;
                                border: 1px solid rgba(251, 146, 60, 0.4);
                                display: inline-block;
                                margin-bottom: 10px;'>
                        ◆ NET PROFIT
                    </div>
                    <div style='color: #FFF7ED;
                                font-size: 2rem;
                                font-weight: 700;
                                text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);'>
                        ${profit:,.0f}
                    </div>
                    <div style='color: {"#10B981" if profit > 0 else "#EF4444"};
                                font-size: 0.9rem;
                                font-weight: 500;
                                margin-top: 4px;'>
                        {'+' if profit > 0 else ''}{margin:.1f}% margin
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%);
                            border: 3px solid #FB923C;
                            border-radius: 12px;
                            padding: 1.5rem 1.25rem;
                            box-shadow: 0 4px 16px rgba(251, 146, 60, 0.3), 0 2px 8px rgba(0, 0, 0, 0.4);'>
                    <div style='color: #FDBA74;
                                font-weight: 700;
                                font-size: 0.95rem;
                                letter-spacing: 1.2px;
                                text-transform: uppercase;
                                text-shadow: 0 2px 6px rgba(0, 0, 0, 0.6);
                                background: linear-gradient(135deg, rgba(251, 146, 60, 0.25), rgba(234, 88, 12, 0.2));
                                padding: 6px 12px;
                                border-radius: 6px;
                                border: 1px solid rgba(251, 146, 60, 0.4);
                                display: inline-block;
                                margin-bottom: 10px;'>
                        ◇ AVG TRANSACTION
                    </div>
                    <div style='color: #FFF7ED;
                                font-size: 2rem;
                                font-weight: 700;
                                text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);'>
                        ${avg_transaction:,.0f}
                    </div>
                    <div style='color: #94A3B8;
                                font-size: 0.9rem;
                                font-weight: 500;
                                margin-top: 4px;'>
                        {transactions} total
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # ========== CHATBOT RESPONSE (IF ANY) ==========
            if 'chatbot_question' in st.session_state and 'chatbot_result' in st.session_state:
                st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)

                result = st.session_state.chatbot_result
                question = st.session_state.chatbot_question

                # Display the question
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(147, 51, 234, 0.15) 100%);
                            border: 2px solid #3B82F6;
                            border-radius: 12px;
                            padding: 1.5rem;
                            margin-bottom: 1.5rem;
                            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2);'>
                    <div style='display: flex; align-items: center; margin-bottom: 0.8rem;'>
                        <span style='font-size: 1.5rem; margin-right: 0.8rem;'>💬</span>
                        <h3 style='color: #60A5FA; font-size: 1.25rem; font-weight: 600; margin: 0;'>Your Question</h3>
                    </div>
                    <p style='color: #E2E8F0; font-size: 1rem; line-height: 1.6; margin: 0; padding-left: 2.3rem;'>
                        {question}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                # Display the answer
                if result.get('status') == 'error':
                    st.markdown(f"""
                    <div style='background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.15) 100%);
                                border: 2px solid #EF4444;
                                border-radius: 12px;
                                padding: 1.5rem;
                                box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2);'>
                        <div style='display: flex; align-items: center; margin-bottom: 0.8rem;'>
                            <span style='font-size: 1.5rem; margin-right: 0.8rem;'>❌</span>
                            <h3 style='color: #FCA5A5; font-size: 1.25rem; font-weight: 600; margin: 0;'>Error</h3>
                        </div>
                        <p style='color: #E2E8F0; font-size: 0.95rem; line-height: 1.6; margin: 0; padding-left: 2.3rem;'>
                            {result.get('error', 'Unknown error occurred')}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    answer_text = result.get('raw_response', '')
                    # Display answer in a clean, professional card
                    st.markdown("""
                    <div style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.4) 0%, rgba(15, 23, 42, 0.4) 100%);
                                border-left: 4px solid #10B981;
                                border-radius: 8px;
                                padding: 1.5rem;
                                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
                                color: #E2E8F0;
                                font-size: 0.95rem;
                                line-height: 1.8;'>
                    """, unsafe_allow_html=True)

                    # Use st.markdown to properly render markdown formatting
                    st.markdown(answer_text)

                    st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div style='margin: 3rem 0;'></div>", unsafe_allow_html=True)

            # ========== VISUALIZATIONS (ALWAYS SHOWN) ==========
            # Get the amount column
            amount_col = column_mapping.get('amount')

            # Revenue & Expense Trends Chart (ONLY SHOW IF DATA EXISTS)
            has_temporal_data = False
            if amount_col and ('month_name' in df.columns and 'year' in df.columns):
                has_temporal_data = True
                monthly = df.groupby(['year', 'month_name'])[amount_col].sum().reset_index()
                monthly['period'] = monthly['year'].astype(str) + ' ' + monthly['month_name']

                st.markdown("""
                <div style='background: linear-gradient(90deg, rgba(16, 185, 129, 0.1) 0%, rgba(239, 68, 68, 0.1) 100%);
                            border-radius: 8px;
                            padding: 1rem 1.5rem;
                            margin: 2rem 0 1.5rem 0;
                            border-left: 3px solid #10B981;'>
                    <h3 style='color: #FFF7ED; font-size: 1.4rem; font-weight: 700; margin: 0;'>
                        📈 Revenue & Expense Trends
                    </h3>
                    <p style='color: #94A3B8; font-size: 0.85rem; margin: 0.3rem 0 0 0;'>
                        Track your financial performance over time
                    </p>
                </div>
                """, unsafe_allow_html=True)

                import plotly.graph_objects as go
                fig = go.Figure()

                revenue_data = monthly[monthly[amount_col] > 0]
                expense_data = monthly[monthly[amount_col] < 0].copy()
                expense_data[amount_col] = expense_data[amount_col].abs()

                fig.add_trace(go.Scatter(
                    x=revenue_data['period'],
                    y=revenue_data[amount_col],
                    mode='lines+markers',
                    name='Revenue',
                    line=dict(color='#10B981', width=3),
                    marker=dict(size=8),
                    fill='tozeroy',
                    fillcolor='rgba(16, 185, 129, 0.1)'
                ))

                fig.add_trace(go.Scatter(
                    x=expense_data['period'],
                    y=expense_data[amount_col],
                    mode='lines+markers',
                    name='Expenses',
                    line=dict(color='#EF4444', width=3),
                    marker=dict(size=8),
                    fill='tozeroy',
                    fillcolor='rgba(239, 68, 68, 0.1)'
                ))

                fig.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Inter', color='#E2E8F0'),
                    xaxis=dict(title='Period', gridcolor='#1E293B'),
                    yaxis=dict(title='Amount ($)', gridcolor='#1E293B'),
                    hovermode='x unified',
                    height=400,
                    showlegend=True,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )

                st.plotly_chart(fig, width='stretch')

            elif amount_col and 'date' in df.columns:
                df_temp = df.copy()
                df_temp['date'] = pd.to_datetime(df_temp['date'], errors='coerce')
                df_temp = df_temp.dropna(subset=['date'])

                if not df_temp.empty:
                    has_temporal_data = True
                    df_temp['year_month'] = df_temp['date'].dt.to_period('M').astype(str)
                    monthly = df_temp.groupby('year_month')[amount_col].sum().reset_index()

                    st.markdown("""
                    <div style='margin: 1.5rem 0 1rem 0;'>
                        <h3 style='color: #FFF7ED; font-size: 1.25rem; font-weight: 600;'>📈 Revenue & Expense Trends</h3>
                    </div>
                    """, unsafe_allow_html=True)

                    import plotly.graph_objects as go
                    fig = go.Figure()

                    revenue_data = monthly[monthly[amount_col] > 0]
                    expense_data = monthly[monthly[amount_col] < 0].copy()
                    expense_data[amount_col] = expense_data[amount_col].abs()

                    if not revenue_data.empty:
                        fig.add_trace(go.Scatter(
                            x=revenue_data['year_month'],
                            y=revenue_data[amount_col],
                            mode='lines+markers',
                            name='Revenue',
                            line=dict(color='#10B981', width=3),
                            marker=dict(size=8),
                            fill='tozeroy',
                            fillcolor='rgba(16, 185, 129, 0.1)'
                        ))

                    if not expense_data.empty:
                        fig.add_trace(go.Scatter(
                            x=expense_data['year_month'],
                            y=expense_data[amount_col],
                            mode='lines+markers',
                            name='Expenses',
                            line=dict(color='#EF4444', width=3),
                            marker=dict(size=8),
                            fill='tozeroy',
                            fillcolor='rgba(239, 68, 68, 0.1)'
                        ))

                    fig.update_layout(
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Inter', color='#E2E8F0'),
                        xaxis=dict(title='Period', gridcolor='#1E293B'),
                        yaxis=dict(title='Amount ($)', gridcolor='#1E293B'),
                        hovermode='x unified',
                        height=400,
                        showlegend=True,
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                    )

                    st.plotly_chart(fig, width='stretch')

            # Category Distribution (PIE CHART + BAR CHART)
            if 'category' in df.columns and amount_col:
                st.markdown("""
                <div style='border-left: 5px solid #EA580C;
                            padding-left: 20px;
                            margin: 4rem 0 2rem 0;'>
                    <h3 style='color: #FFF7ED;
                               font-size: 20px;
                               font-weight: 700;
                               margin-bottom: 6px;
                               display: flex;
                               align-items: center;
                               gap: 12px;'>
                        <span style='color: #FB923C; font-size: 26px;'>◉</span>
                        Category Distribution
                    </h3>
                    <p style='color: #94A3B8;
                              font-size: 14px;
                              margin: 0;
                              line-height: 1.5;'>
                        Breakdown of your spending and revenue by category
                    </p>
                </div>
                """, unsafe_allow_html=True)

                category_totals = df.groupby('category')[amount_col].sum().abs().sort_values(ascending=False).head(10)

                # Create two columns for pie and bar charts
                col_pie, col_bar = st.columns(2, gap="large")

                import plotly.graph_objects as go

                with col_pie:
                    # Pie Chart with Legend - ENHANCED VISIBILITY
                    fig_pie = go.Figure(data=[
                        go.Pie(
                            labels=category_totals.index,
                            values=category_totals.values,
                            hole=0.5,
                            marker=dict(
                                colors=['#EA580C', '#F59E0B', '#FB923C', '#FDBA74', '#FED7AA',
                                       '#DC2626', '#EF4444', '#F87171', '#FCA5A5', '#FECACA'],
                                line=dict(color='#0F172A', width=2)
                            ),
                            textposition='outside',
                            textinfo='label+percent',
                            textfont=dict(size=13, color='#FFFFFF', family='Arial', weight=600),
                            hovertemplate='<b>%{label}</b><br>Amount: $%{value:,.0f}<br>%{percent}<extra></extra>',
                            pull=[0.05] + [0] * (len(category_totals) - 1)
                        )
                    ])

                    fig_pie.update_layout(
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Arial', color='#E2E8F0', size=12),
                        height=520,
                        showlegend=True,
                        legend=dict(
                            orientation="h",
                            yanchor="bottom",
                            y=-0.28,
                            xanchor="center",
                            x=0.5,
                            bgcolor='rgba(30, 41, 59, 0.95)',
                            bordercolor='#FB923C',
                            borderwidth=2,
                            font=dict(size=12, color='#FFFFFF', family='Arial')
                        ),
                        margin=dict(l=40, r=40, t=40, b=140)
                    )

                    st.plotly_chart(fig_pie, width='stretch')

                with col_bar:
                    # Bar Chart - ENHANCED VISIBILITY
                    fig_bar = go.Figure(data=[
                        go.Bar(
                            x=category_totals.values,
                            y=category_totals.index,
                            orientation='h',
                            marker=dict(
                                color=category_totals.values,
                                colorscale=[
                                    [0, '#DC2626'], [0.3, '#F59E0B'],
                                    [0.6, '#FB923C'], [1, '#EA580C']
                                ],
                                line=dict(color='#0F172A', width=1)
                            ),
                            text=[f'${v:,.0f}' for v in category_totals.values],
                            textposition='outside',
                            textfont=dict(size=13, color='#FFFFFF', family='Arial', weight=600),
                            hovertemplate='<b>%{y}</b><br>Amount: $%{x:,.0f}<extra></extra>',
                            width=0.7
                        )
                    ])

                    fig_bar.update_layout(
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Arial', color='#E2E8F0', size=12),
                        xaxis=dict(
                            title=dict(text='Total Amount ($)', font=dict(size=13, color='#94A3B8')),
                            gridcolor='#334155',
                            gridwidth=0.5,
                            showgrid=True,
                            tickfont=dict(size=11, color='#CBD5E1')
                        ),
                        yaxis=dict(
                            title='',
                            gridcolor='#1E293B',
                            showgrid=False,
                            tickfont=dict(size=12, color='#E2E8F0')
                        ),
                        height=520,
                        margin=dict(l=20, r=100, t=40, b=60)
                    )

                    st.plotly_chart(fig_bar, width='stretch')

            # Revenue vs Expenses by Category Chart
            if 'category' in df.columns and amount_col:
                st.markdown("""
                <div style='border-left: 5px solid #F59E0B;
                            padding-left: 20px;
                            margin: 4rem 0 2rem 0;'>
                    <h3 style='color: #FFF7ED;
                               font-size: 20px;
                               font-weight: 700;
                               margin-bottom: 6px;
                               display: flex;
                               align-items: center;
                               gap: 12px;'>
                        <span style='color: #F59E0B; font-size: 26px;'>≡</span>
                        Revenue vs Expenses Analysis
                    </h3>
                    <p style='color: #94A3B8;
                              font-size: 14px;
                              margin: 0;
                              line-height: 1.5;'>
                        Compare income and expenses across categories
                    </p>
                </div>
                """, unsafe_allow_html=True)

                # Calculate revenue and expenses by category
                import pandas as pd

                # Separate revenue and expenses
                revenue_by_cat = df[df[amount_col] > 0].groupby('category')[amount_col].sum()
                expenses_by_cat = df[df[amount_col] < 0].groupby('category')[amount_col].sum().abs()

                # Combine into dataframe
                category_analysis = pd.DataFrame({
                    'category': revenue_by_cat.index.union(expenses_by_cat.index),
                })
                category_analysis['revenue'] = category_analysis['category'].map(revenue_by_cat).fillna(0)
                category_analysis['expenses'] = category_analysis['category'].map(expenses_by_cat).fillna(0)

                # Sort by total (revenue + expenses) and take top 8
                category_analysis['total'] = category_analysis['revenue'] + category_analysis['expenses']
                category_analysis = category_analysis.nlargest(8, 'total')

                # Create grouped horizontal bar chart
                fig_comparison = go.Figure()

                fig_comparison.add_trace(go.Bar(
                    y=category_analysis['category'],
                    x=category_analysis['revenue'],
                    name='Revenue',
                    orientation='h',
                    marker=dict(
                        color='#10B981',
                        line=dict(color='#0F172A', width=1)
                    ),
                    text=[f'${v:,.0f}' if v > 0 else '' for v in category_analysis['revenue']],
                    textposition='outside',
                    textfont=dict(size=12, color='#FFFFFF', family='Arial', weight=600),
                    hovertemplate='<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>'
                ))

                fig_comparison.add_trace(go.Bar(
                    y=category_analysis['category'],
                    x=category_analysis['expenses'],
                    name='Expenses',
                    orientation='h',
                    marker=dict(
                        color='#EF4444',
                        line=dict(color='#0F172A', width=1)
                    ),
                    text=[f'${v:,.0f}' if v > 0 else '' for v in category_analysis['expenses']],
                    textposition='outside',
                    textfont=dict(size=12, color='#FFFFFF', family='Arial', weight=600),
                    hovertemplate='<b>%{y}</b><br>Expenses: $%{x:,.0f}<extra></extra>'
                ))

                fig_comparison.update_layout(
                    template='plotly_dark',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Arial', color='#E2E8F0', size=12),
                    barmode='group',
                    xaxis=dict(
                        title=dict(text='Amount ($)', font=dict(size=13, color='#94A3B8')),
                        gridcolor='#334155',
                        gridwidth=0.5,
                        showgrid=True,
                        tickfont=dict(size=11, color='#CBD5E1')
                    ),
                    yaxis=dict(
                        title='',
                        gridcolor='#1E293B',
                        showgrid=False,
                        tickfont=dict(size=12, color='#E2E8F0')
                    ),
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1,
                        bgcolor='rgba(30, 41, 59, 0.9)',
                        bordercolor='#334155',
                        borderwidth=1,
                        font=dict(color='#FFFFFF', size=12)
                    ),
                    height=450,
                    margin=dict(l=20, r=120, t=60, b=60)
                )

                st.plotly_chart(fig_comparison, width='stretch')

            # Amount Distribution Histogram
            if amount_col:
                st.markdown("""
                <div style='border-left: 5px solid #10B981;
                            padding-left: 20px;
                            margin: 4rem 0 2rem 0;'>
                    <h3 style='color: #FFF7ED;
                               font-size: 20px;
                               font-weight: 700;
                               margin-bottom: 6px;
                               display: flex;
                               align-items: center;
                               gap: 12px;'>
                        <span style='color: #10B981; font-size: 26px;'>▦</span>
                        Amount Distribution
                    </h3>
                    <p style='color: #94A3B8;
                              font-size: 14px;
                              margin: 0;
                              line-height: 1.5;'>
                        Frequency distribution of transaction amounts
                    </p>
                </div>
                """, unsafe_allow_html=True)

                col_hist1, col_hist2 = st.columns(2, gap="large")

                import plotly.graph_objects as go
                import plotly.express as px

                with col_hist1:
                    # Revenue Distribution - ENHANCED VISIBILITY
                    revenue_amounts = df[df[amount_col] > 0][amount_col]
                    if not revenue_amounts.empty:
                        fig_rev = go.Figure(data=[
                            go.Histogram(
                                x=revenue_amounts,
                                nbinsx=20,
                                marker=dict(
                                    color='#10B981',
                                    line=dict(color='#0F172A', width=1),
                                    opacity=0.95
                                ),
                                name='Revenue',
                                text=None,
                                hovertemplate='Amount: $%{x:,.0f}<br>Frequency: %{y}<extra></extra>'
                            )
                        ])

                        fig_rev.update_layout(
                            title=dict(
                                text='💰 Revenue Distribution',
                                font=dict(size=16, color='#10B981', family='Arial', weight=600),
                                x=0.5,
                                xanchor='center'
                            ),
                            template='plotly_dark',
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font=dict(family='Arial', color='#E2E8F0', size=12),
                            xaxis=dict(
                                title=dict(text='Amount ($)', font=dict(size=13, color='#94A3B8')),
                                gridcolor='#334155',
                                gridwidth=0.5,
                                tickfont=dict(size=11, color='#CBD5E1')
                            ),
                            yaxis=dict(
                                title=dict(text='Frequency', font=dict(size=13, color='#94A3B8')),
                                gridcolor='#334155',
                                gridwidth=0.5,
                                tickfont=dict(size=11, color='#CBD5E1')
                            ),
                            height=420,
                            margin=dict(l=60, r=40, t=70, b=60),
                            bargap=0.08
                        )

                        st.plotly_chart(fig_rev, width='stretch')

                with col_hist2:
                    # Expense Distribution - ENHANCED VISIBILITY
                    expense_amounts = df[df[amount_col] < 0][amount_col].abs()
                    if not expense_amounts.empty:
                        fig_exp = go.Figure(data=[
                            go.Histogram(
                                x=expense_amounts,
                                nbinsx=20,
                                marker=dict(
                                    color='#EF4444',
                                    line=dict(color='#0F172A', width=1),
                                    opacity=0.95
                                ),
                                name='Expenses',
                                text=None,
                                hovertemplate='Amount: $%{x:,.0f}<br>Frequency: %{y}<extra></extra>'
                            )
                        ])

                        fig_exp.update_layout(
                            title=dict(
                                text='💸 Expense Distribution',
                                font=dict(size=16, color='#EF4444', family='Arial', weight=600),
                                x=0.5,
                                xanchor='center'
                            ),
                            template='plotly_dark',
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font=dict(family='Arial', color='#E2E8F0', size=12),
                            xaxis=dict(
                                title=dict(text='Amount ($)', font=dict(size=13, color='#94A3B8')),
                                gridcolor='#334155',
                                gridwidth=0.5,
                                tickfont=dict(size=11, color='#CBD5E1')
                            ),
                            yaxis=dict(
                                title=dict(text='Frequency', font=dict(size=13, color='#94A3B8')),
                                gridcolor='#334155',
                                gridwidth=0.5,
                                tickfont=dict(size=11, color='#CBD5E1')
                            ),
                            height=420,
                            margin=dict(l=60, r=40, t=70, b=60),
                            bargap=0.08
                        )

                        st.plotly_chart(fig_exp, width='stretch')

            # Top Transactions Table
            if amount_col:
                st.markdown("""
                <div style='border-left: 5px solid #F59E0B;
                            padding-left: 20px;
                            margin: 4rem 0 2rem 0;'>
                    <h3 style='color: #FFF7ED;
                               font-size: 20px;
                               font-weight: 700;
                               margin-bottom: 6px;
                               display: flex;
                               align-items: center;
                               gap: 12px;'>
                        <span style='color: #F59E0B; font-size: 26px;'>↗</span>
                        Top 10 Largest Transactions
                    </h3>
                    <p style='color: #94A3B8;
                              font-size: 14px;
                              margin: 0;
                              line-height: 1.5;'>
                        Your highest value transactions sorted by amount
                    </p>
                </div>
                """, unsafe_allow_html=True)

                # Enhanced table with additional insights
                import pandas as pd

                top_transactions = df.nlargest(10, amount_col, keep='first').copy()

                # Calculate total for percentage
                total_amount = df[amount_col].abs().sum()

                # Add calculated columns
                top_transactions['Type'] = top_transactions[amount_col].apply(
                    lambda x: '🟢 Income' if x > 0 else '🔴 Expense'
                )
                top_transactions['Amount'] = top_transactions[amount_col].apply(lambda x: f'${abs(x):,.0f}')
                top_transactions['% of Total'] = (top_transactions[amount_col].abs() / total_amount * 100).apply(lambda x: f'{x:.1f}%')

                # Cumulative percentage
                cumsum = (top_transactions[amount_col].abs().cumsum() / total_amount * 100)
                top_transactions['Cumulative %'] = cumsum.apply(lambda x: f'{x:.1f}%')

                # Select columns for display
                display_df = top_transactions.copy()
                display_df.index = range(1, len(display_df) + 1)

                # Select columns that exist
                cols_to_display = ['Type']
                if 'category' in display_df.columns:
                    cols_to_display.append('category')
                if 'description' in display_df.columns:
                    cols_to_display.append('description')
                cols_to_display.extend(['Amount', '% of Total', 'Cumulative %'])

                display_df_final = display_df[cols_to_display]

                # Rename columns for better display
                column_names = {
                    'category': 'Category',
                    'description': 'Description'
                }
                display_df_final = display_df_final.rename(columns=column_names)

                # Add custom CSS for table styling
                st.markdown("""
                <style>
                    .dataframe {
                        font-size: 13px !important;
                    }
                    .dataframe thead tr th {
                        background-color: rgba(234, 88, 12, 0.15) !important;
                        color: #FDBA74 !important;
                        font-weight: 700 !important;
                        font-size: 11px !important;
                        text-transform: uppercase !important;
                        padding: 14px 12px !important;
                        border-bottom: 2px solid #EA580C !important;
                        text-align: left !important;
                    }
                    .dataframe tbody tr td {
                        color: #E2E8F0 !important;
                        padding: 12px !important;
                        border-bottom: 1px solid #334155 !important;
                    }
                    .dataframe tbody tr:nth-child(even) {
                        background-color: #0F172A !important;
                    }
                    .dataframe tbody tr:nth-child(odd) {
                        background-color: #1E293B !important;
                    }
                    .dataframe tbody tr:hover {
                        background-color: rgba(251, 146, 60, 0.12) !important;
                        cursor: pointer;
                    }
                    .dataframe tbody tr td:first-child {
                        font-weight: 600 !important;
                    }
                </style>
                """, unsafe_allow_html=True)

                st.dataframe(
                    display_df_final,
                    width='stretch',
                    height=420
                )

                # Add summary metrics below table
                col_sum1, col_sum2, col_sum3 = st.columns(3)
                with col_sum1:
                    total_shown = top_transactions[amount_col].abs().sum()
                    st.metric("Total Shown", f"${total_shown:,.0f}", help="Sum of top 10 transactions")
                with col_sum2:
                    avg_shown = top_transactions[amount_col].abs().mean()
                    st.metric("Average", f"${avg_shown:,.0f}", help="Average of top 10 transactions")
                with col_sum3:
                    pct_of_total = (total_shown / total_amount * 100)
                    st.metric("% of All Data", f"{pct_of_total:.1f}%", help="Percentage these represent of all transactions")

            # Data Table
            st.markdown("""
            <div style='border-left: 5px solid #64748B;
                        padding-left: 20px;
                        margin: 4rem 0 2rem 0;'>
                <h3 style='color: #FFF7ED;
                           font-size: 20px;
                           font-weight: 700;
                           margin-bottom: 6px;
                           display: flex;
                           align-items: center;
                           gap: 12px;'>
                    <span style='color: #64748B; font-size: 26px;'>📋</span>
                    Data Preview
                </h3>
                <p style='color: #94A3B8;
                          font-size: 14px;
                          margin: 0;
                          line-height: 1.5;'>
                    First 20 rows of your uploaded data
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.dataframe(df.head(20), width='stretch')

            # ========== OPTIONAL SECTIONS (CONTROLLED BY CHECKBOXES) ==========

            # Key Insights Section
            if show_insights:
                st.markdown("""
                <div style='margin: 3rem 0 1.5rem 0;'>
                    <h2 style='color: #FFF7ED; font-size: 1.75rem; font-weight: 600;'>◉ Key Insights & Recommendations</h2>
                </div>
                """, unsafe_allow_html=True)

                key_findings = identify_key_findings(profile, top_n=5)
                col1, col2 = st.columns(2, gap="large")

                with col1:
                    st.markdown("<h4 style='color: #FB923C;'>≡ Top Findings</h4>", unsafe_allow_html=True)
                    for i, finding in enumerate(key_findings[:5], 1):
                        st.markdown(f"""
                        <div class='insight-card'>
                            <div style='color: #FB923C; font-weight: 600; margin-bottom: 0.5rem;'>Finding #{i}</div>
                            <p style='color: #E2E8F0; font-size: 0.9rem; line-height: 1.6;'>{finding}</p>
                        </div>
                        """, unsafe_allow_html=True)

                with col2:
                    st.markdown("<h4 style='color: #FB923C;'>▣ AI Recommendations</h4>", unsafe_allow_html=True)

                    with st.spinner("Generating recommendations..."):
                        data_summary = prepare_data_summary_for_ai(df, column_mapping)
                        recommendations = generate_recommendations(data_summary)

                    st.markdown(f"""
                    <div class='insight-card'>
                        <p style='color: #E2E8F0; font-size: 0.9rem; line-height: 1.7; white-space: pre-wrap;'>{recommendations}</p>
                    </div>
                    """, unsafe_allow_html=True)

            # Data Characteristics Section
            if show_data_chars:
                st.markdown("""
                <div style='margin: 3rem 0 1.5rem 0;'>
                    <h2 style='color: #FFF7ED; font-size: 1.75rem; font-weight: 600;'>∿ Data Characteristics</h2>
                </div>
                """, unsafe_allow_html=True)

                col1, col2 = st.columns(2, gap="large")

                with col1:
                    st.markdown("<h4 style='color: #FB923C;'>Dataset Overview</h4>", unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class='insight-card'>
                        <p style='color: #E2E8F0;'><strong>Total Records:</strong> {len(df):,}</p>
                        <p style='color: #E2E8F0;'><strong>Columns:</strong> {len(df.columns)}</p>
                        <p style='color: #E2E8F0;'><strong>Date Range:</strong> {overview.get('date_range', 'N/A')}</p>
                        <p style='color: #E2E8F0;'><strong>Missing Values:</strong> {df.isnull().sum().sum()}</p>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    st.markdown("<h4 style='color: #FB923C;'>Column Information</h4>", unsafe_allow_html=True)
                    st.markdown("<div class='insight-card'>", unsafe_allow_html=True)
                    for col in df.columns[:10]:
                        st.text(f"• {col} ({df[col].dtype})")
                    st.markdown("</div>", unsafe_allow_html=True)

            # AI Q&A Section
            if show_ai_qa:
                st.markdown("""
                <div style='margin: 3rem 0 1.5rem 0;'>
                    <h2 style='color: #FFF7ED; font-size: 1.75rem; font-weight: 600;'>🤖 AI Chatbot - Ask Questions</h2>
                </div>
                """, unsafe_allow_html=True)

                user_question = st.text_area(
                    "Ask AI about your data",
                    placeholder="e.g., What are the top expense categories? How has revenue trended over time?",
                    height=100,
                    label_visibility="visible"
                )

                if st.button("🤖 Get AI Answer", type="primary"):
                    if user_question:
                        with st.spinner("Analyzing..."):
                            data_summary = prepare_data_summary_for_ai(df, column_mapping)
                            result = analyze_with_custom_request(data_summary, profile, user_question)

                        # Check if the AI call was successful
                        if result.get('status') == 'error':
                            st.error(f"❌ {result.get('error', 'Unknown error occurred')}")
                        else:
                            # Extract the AI response text
                            answer_text = result.get('raw_response', '')
                            st.markdown(f"""
                            <div class='insight-card'>
                                <h4 style='color: #FB923C; margin-bottom: 1rem;'>💬 AI Response</h4>
                                <p style='color: #E2E8F0; font-size: 0.95rem; line-height: 1.7; white-space: pre-wrap;'>{answer_text}</p>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.warning("Please enter a question first")

            # Dynamic Visualization Section
            if show_dynamic_viz:
                st.markdown("""
                <div style='margin: 3rem 0 1.5rem 0;'>
                    <h2 style='color: #FFF7ED; font-size: 1.75rem; font-weight: 600;'>▣ Dynamic Visualization</h2>
                </div>
                """, unsafe_allow_html=True)

                viz_request = st.text_area(
                    "Describe the visualization you want",
                    placeholder="e.g., Show me a pie chart of expenses by category",
                    height=100,
                    label_visibility="visible"
                )

                if st.button("📊 Generate Visualization", type="primary"):
                    if viz_request:
                        with st.spinner("Creating visualization..."):
                            try:
                                result = execute_data_request(viz_request, df, column_mapping)
                                if result.get('success'):
                                    st.plotly_chart(result['figure'], width='stretch')
                                else:
                                    st.error(f"Could not generate visualization: {result.get('error', 'Unknown error')}")
                            except Exception as e:
                                st.error(f"Error generating visualization: {str(e)}")
                    else:
                        st.warning("Please describe what visualization you want")

        except Exception as e:
            st.error(f"❌ Error loading data: {str(e)}")
            import traceback
            with st.expander("Error Details"):
                st.code(traceback.format_exc())


if __name__ == "__main__":
    main()

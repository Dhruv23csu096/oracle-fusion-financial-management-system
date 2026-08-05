"""
app.py
Streamlit application for the Oracle Fusion Financial Management System.
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys
sys.path.append('modules')

import enterprise
import general_ledger as gl
import ai_analytics

st.set_page_config(
    page_title="Meridian Global Holdings",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM CSS — professional financial theme
# ============================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background-color: #0B1120;
}
[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

.kpi-card {
    background-color: white;
    border-left: 4px solid #C9A227;
    border-radius: 6px;
    padding: 16px 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    margin-bottom: 8px;
}
.kpi-label {
    font-size: 13px;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 4px;
}
.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 26px;
    font-weight: 600;
    color: #0F172A;
}
.kpi-value.negative { color: #DC2626; }
.kpi-value.positive { color: #16A34A; }

.main-title {
    font-size: 32px;
    font-weight: 700;
    color: #0B1120;
    margin-bottom: 0px;
}
.main-subtitle {
    font-size: 15px;
    color: #64748B;
    margin-bottom: 24px;
}

h2, h3 {
    color: #0B1120 !important;
    font-weight: 600 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E2E8F0;
    border-radius: 6px;
}
</style>
""", unsafe_allow_html=True)


def kpi_card(label, value, value_class=""):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {value_class}">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ============================================
# SIDEBAR
# ============================================
with st.sidebar:
    st.markdown("### 💰 MERIDIAN")
    st.markdown("<p style='color:#94A3B8; font-size:13px; margin-top:-10px;'>GLOBAL HOLDINGS</p>", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("Navigate", ["Enterprise Structure", "Trial Balance", "Anomaly Detection", "Cash Flow Forecast"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("<p style='color:#64748B; font-size:12px;'>Oracle Fusion-style ERP<br>Simulation Platform</p>", unsafe_allow_html=True)


# ============================================
# MAIN HEADER
# ============================================
st.markdown('<div class="main-title">Financial Management System</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">Multi-entity Enterprise Structure • General Ledger • AI Analytics</div>', unsafe_allow_html=True)


# ============================================
# PAGE: ENTERPRISE STRUCTURE
# ============================================
if page == "Enterprise Structure":
    ledgers = enterprise.get_ledgers()
    entities = enterprise.get_legal_entities()
    bus = enterprise.get_business_units()

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Legal Entities", len(entities))
    with col2:
        kpi_card("Ledgers", len(ledgers))
    with col3:
        kpi_card("Business Units", len(bus))

    st.markdown("### Ledgers")
    df_ledgers = pd.DataFrame(ledgers)
    st.dataframe(df_ledgers[['ledger_name', 'functional_currency', 'reporting_currency', 'calendar_type', 'accounting_method']], use_container_width=True, hide_index=True)

    st.markdown("### Legal Entities")
    df_entities = pd.DataFrame(entities)
    st.dataframe(df_entities[['entity_name', 'country', 'balancing_segment', 'ledger_name', 'functional_currency']], use_container_width=True, hide_index=True)

    st.markdown("### Business Units")
    df_bu = pd.DataFrame(bus)
    st.dataframe(df_bu[['bu_name', 'bu_function', 'entity_name']], use_container_width=True, hide_index=True)


# ============================================
# PAGE: TRIAL BALANCE
# ============================================
elif page == "Trial Balance":
    ledgers = enterprise.get_ledgers()
    ledger_names = [l['ledger_name'] for l in ledgers]
    selected_ledger_name = st.selectbox("Select Ledger", ledger_names)
    selected_ledger = next(l for l in ledgers if l['ledger_name'] == selected_ledger_name)

    tb = gl.generate_trial_balance(selected_ledger['ledger_id'])
    df_tb = pd.DataFrame(tb)

    if df_tb.empty:
        st.warning("No posted transactions for this ledger yet.")
    else:
        total_debit = df_tb['total_debit'].astype(float).sum()
        total_credit = df_tb['total_credit'].astype(float).sum()

        col1, col2, col3 = st.columns(3)
        with col1:
            kpi_card("Total Debits", f"${total_debit:,.2f}")
        with col2:
            kpi_card("Total Credits", f"${total_credit:,.2f}")
        with col3:
            balanced = "✓ Balanced" if abs(total_debit - total_credit) < 0.01 else "✗ Out of Balance"
            css_class = "positive" if abs(total_debit - total_credit) < 0.01 else "negative"
            kpi_card("Status", balanced, css_class)

        st.markdown("### Account Balances")
        df_tb['balance'] = df_tb['balance'].astype(float)
        df_tb['total_debit'] = df_tb['total_debit'].astype(float)
        df_tb['total_credit'] = df_tb['total_credit'].astype(float)
        st.dataframe(df_tb[['account_code', 'account_name', 'account_type', 'total_debit', 'total_credit', 'balance']], use_container_width=True, hide_index=True)

        st.markdown("### Balance by Account Type")
        by_type = df_tb.groupby('account_type')['balance'].sum().reset_index()
        by_type['abs_balance'] = by_type['balance'].abs()

        fig = go.Figure(data=[go.Bar(
            x=by_type['account_type'],
            y=by_type['abs_balance'],
            marker_color=['#C9A227', '#DC2626', '#16A34A', '#0B1120', '#64748B'],
            text=by_type['abs_balance'].apply(lambda x: f"${x:,.0f}"),
            textposition='outside'
        )])
        fig.update_layout(
            plot_bgcolor='white', paper_bgcolor='white',
            font_family='Inter', height=400,
            yaxis_title="Amount ($)", xaxis_title="",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)


# ============================================
# PAGE: ANOMALY DETECTION
# ============================================
elif page == "Anomaly Detection":
    with st.spinner("Running anomaly detection..."):
        results = ai_analytics.detect_anomalies()

    flagged = results[results['is_anomaly'] == 'Flagged']
    normal_count = len(results) - len(flagged)

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Total Transactions", len(results))
    with col2:
        kpi_card("Flagged", len(flagged), "negative" if len(flagged) > 0 else "")
    with col3:
        kpi_card("Normal", normal_count, "positive")

    st.markdown("### Flagged Transactions")
    if flagged.empty:
        st.success("No anomalies detected.")
    else:
        display_cols = ['journal_date', 'line_description', 'account_name', 'amount', 'ledger_name', 'robust_z_score']
        st.dataframe(
            flagged[display_cols].style.format({'amount': '${:,.2f}', 'robust_z_score': '{:.2f}'}),
            use_container_width=True, hide_index=True
        )

    st.markdown("### Transaction Amounts (flagged in red)")
    results['color'] = results['is_anomaly'].apply(lambda x: '#DC2626' if x == 'Flagged' else '#94A3B8')

    fig = go.Figure(data=[go.Scatter(
        x=results['journal_date'], y=results['amount'],
        mode='markers',
        marker=dict(color=results['color'], size=8, opacity=0.7),
        text=results['line_description'],
        hovertemplate='%{text}<br>$%{y:,.2f}<extra></extra>'
    )])
    fig.update_layout(
        plot_bgcolor='white', paper_bgcolor='white',
        font_family='Inter', height=450,
        yaxis_title="Amount ($)", xaxis_title="Date",
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)


# ============================================
# PAGE: CASH FLOW FORECAST
# ============================================
elif page == "Cash Flow Forecast":
    forecast, trend_slope = ai_analytics.forecast_cash_flow(months_ahead=2)

    col1, col2 = st.columns(2)
    with col1:
        trend_label = "Improving" if trend_slope > 0 else "Declining"
        trend_class = "positive" if trend_slope > 0 else "negative"
        kpi_card("Monthly Trend", f"${trend_slope:,.2f} ({trend_label})", trend_class)
    with col2:
        next_month = forecast[forecast['type'] == 'Predicted'].iloc[0]
        kpi_card("Next Month Forecast", f"${next_month['net_cash_flow']:,.2f}")

    st.markdown("### Actual vs Predicted Cash Flow")

    actual = forecast[forecast['type'] == 'Actual']
    predicted = forecast[forecast['type'] == 'Predicted']

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=actual['month'], y=actual['net_cash_flow'],
        mode='lines+markers', name='Actual',
        line=dict(color='#0B1120', width=3)
    ))
    fig.add_trace(go.Scatter(
        x=predicted['month'], y=predicted['net_cash_flow'],
        mode='lines+markers', name='Predicted',
        line=dict(color='#C9A227', width=3, dash='dash')
    ))
    fig.update_layout(
        plot_bgcolor='white', paper_bgcolor='white',
        font_family='Inter', height=450,
        yaxis_title="Net Cash Flow ($)", xaxis_title="Month",
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Monthly Data")
    display_forecast = forecast.copy()
    display_forecast['net_cash_flow'] = display_forecast['net_cash_flow'].round(2)
    st.dataframe(display_forecast, use_container_width=True, hide_index=True)

    st.caption("Forecast uses a simple linear trend, appropriate given the limited historical data available (9 months).")


else:
    st.info("Select a page from the sidebar.")
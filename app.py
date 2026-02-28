"""
TruBoard Portfolio Intelligence Dashboard
=========================================
AI-powered asset performance monitoring platform
mimicking TruBoard Partners' PhyGital approach.

Run:  streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data.data_generator import generate_all
from modules.anomaly_engine import (
    detect_renewable_anomalies,
    detect_realestate_anomalies,
    detect_loan_anomalies,
    portfolio_summary,
)
from modules.brd_prd_generator import generate_brd, generate_prd

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TruBoard | Portfolio Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .main { background-color: #f0f4f8; }
    
    /* Header */
    .truboard-header {
        background: linear-gradient(135deg, #003366 0%, #005599 60%, #0077cc 100%);
        color: white;
        padding: 20px 30px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .truboard-header h1 { color: white; margin: 0; font-size: 2rem; }
    .truboard-header p  { color: #b3d1ff; margin: 5px 0 0 0; font-size: 0.95rem; }
    
    /* KPI Cards */
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 18px 22px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        border-left: 5px solid #0055a5;
        margin-bottom: 10px;
    }
    .kpi-card.critical { border-left-color: #dc3545; }
    .kpi-card.warning  { border-left-color: #fd7e14; }
    .kpi-card.success  { border-left-color: #28a745; }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #003366; }
    .kpi-label { font-size: 0.8rem; color: #6c757d; text-transform: uppercase; letter-spacing: 1px; }
    .kpi-delta { font-size: 0.85rem; margin-top: 4px; }
    
    /* Section cards */
    .section-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin-bottom: 16px;
    }
    
    /* Alert badges */
    .badge-critical { background:#dc3545; color:white; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-high     { background:#fd7e14; color:white; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-medium   { background:#ffc107; color:#333; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-low      { background:#28a745; color:white; padding:3px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    
    /* Sidebar */
    .css-1d391kg { background-color: #001f3f; }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background: white;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DATA LOADING (cached)
# ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading portfolio data...")
def load_data():
    re_raw, estate_raw, loans_raw, backlog = generate_all('data')
    re_df    = detect_renewable_anomalies(re_raw)
    est_df   = detect_realestate_anomalies(estate_raw)
    loan_df  = detect_loan_anomalies(loans_raw)
    summary  = portfolio_summary(re_df, est_df, loan_df)
    return re_df, est_df, loan_df, backlog, summary


re_df, est_df, loan_df, backlog, summary = load_data()


# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 10px;'>
        <h2 style='color:#0077cc; font-size:1.4rem;'>📊 TruBoard</h2>
        <p style='color:#555; font-size:0.8rem;'>Portfolio Intelligence Platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("**Navigation**")
    
    page = st.radio("", [
        "🏠 Portfolio Overview",
        "⚡ Renewable Energy",
        "🏗️ Real Estate",
        "💳 Retail Loans",
        "🔔 Anomaly Alert Center",
        "📋 Agile Sprint Tracker",
        "📄 BRD / PRD Generator",
    ], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("**Filters**")
    show_anomalies_only = st.toggle("Show Anomalies Only", value=False)
    severity_filter = st.multiselect(
        "Severity",
        ['Critical', 'High', 'Medium', 'Low'],
        default=['Critical', 'High', 'Medium', 'Low']
    )
    
    st.markdown("---")
    st.caption("Amit Kumar | TruBoard-Aligned Project\nM.Sc. Chemistry, NIT Rourkela")


# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="truboard-header">
    <h1>📊 TruBoard Portfolio Intelligence</h1>
    <p>AI-Powered Asset Performance Monitoring | $1.8 Bn AUM | Renewable Energy · Real Estate · Retail Loans</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# HELPER: Severity Color Map
# ─────────────────────────────────────────────────────────────
SEVERITY_COLOR = {
    'Critical': '#dc3545',
    'High':     '#fd7e14',
    'Medium':   '#ffc107',
    'Low':      '#28a745',
}

def severity_badge(label):
    cls = label.lower() if label else 'low'
    return f'<span class="badge-{cls}">{label}</span>'


# ═════════════════════════════════════════════════════════════
# PAGE 1: PORTFOLIO OVERVIEW
# ═════════════════════════════════════════════════════════════
if page == "🏠 Portfolio Overview":
    st.subheader("360° Portfolio Snapshot")
    
    # ── KPI Cards Row 1 ──────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""<div class="kpi-card success">
            <div class="kpi-value">{summary['total_mw']:.0f} MW</div>
            <div class="kpi-label">Total Renewable Capacity</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{summary['total_projects']}</div>
            <div class="kpi-label">Real Estate Projects</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">₹{summary['total_loan_aum_cr']:.0f} Cr</div>
            <div class="kpi-label">Loan AUM</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        total_anomalies = summary['re_anomalies'] + summary['loan_anomalies']
        card_class = "critical" if total_anomalies > 30 else "warning"
        st.markdown(f"""<div class="kpi-card {card_class}">
            <div class="kpi-value">{total_anomalies}</div>
            <div class="kpi-label">Total Anomalies Detected</div>
        </div>""", unsafe_allow_html=True)
    with c5:
        npa_class = "critical" if summary['npa_pct'] > 5 else "warning"
        st.markdown(f"""<div class="kpi-card {npa_class}">
            <div class="kpi-value">{summary['npa_pct']}%</div>
            <div class="kpi-label">NPA Rate</div>
        </div>""", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Charts Row ────────────────────────────────────────────
    col1, col2, col3 = st.columns([1.2, 1, 1])
    
    with col1:
        st.markdown("**Anomaly Severity Distribution (All Assets)**")
        # Combine severity from all asset classes
        all_sev = pd.concat([
            re_df[['severity_label']].rename(columns={'severity_label':'Severity'}),
            est_df[['severity_label']].rename(columns={'severity_label':'Severity'}),
            loan_df[['severity_label']].rename(columns={'severity_label':'Severity'}),
        ])
        sev_counts = all_sev['Severity'].value_counts().reset_index()
        sev_counts.columns = ['Severity', 'Count']
        order = ['Critical', 'High', 'Medium', 'Low']
        sev_counts['Severity'] = pd.Categorical(sev_counts['Severity'], categories=order, ordered=True)
        sev_counts = sev_counts.sort_values('Severity')
        fig = px.bar(
            sev_counts, x='Severity', y='Count',
            color='Severity',
            color_discrete_map=SEVERITY_COLOR,
            text='Count',
        )
        fig.update_layout(showlegend=False, height=300, margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Portfolio Composition (AUM)**")
        aum_data = {
            'Asset Class': ['Renewable Energy', 'Real Estate', 'Retail Loans'],
            'AUM (₹ Cr)': [
                re_df['outstanding_cr'].sum().round(1),
                est_df['total_cost_cr'].sum().round(1),
                (loan_df['outstanding_l'].sum()/100).round(1),
            ]
        }
        fig2 = px.pie(
            pd.DataFrame(aum_data), values='AUM (₹ Cr)', names='Asset Class',
            color_discrete_sequence=['#003366', '#0077cc', '#66b2ff'],
            hole=0.4,
        )
        fig2.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig2, use_container_width=True)
    
    with col3:
        st.markdown("**IRR Benchmarks by Asset Class**")
        irr_data = {
            'Asset Class': ['Renewable Energy', 'Real Estate'],
            'Avg IRR (%)':  [summary['avg_re_irr'], summary['avg_estate_irr']],
            'Target IRR (%)': [12.0, 16.0],
        }
        idf = pd.DataFrame(irr_data)
        fig3 = go.Figure()
        fig3.add_bar(x=idf['Asset Class'], y=idf['Avg IRR (%)'], name='Actual IRR',
                     marker_color='#0077cc')
        fig3.add_bar(x=idf['Asset Class'], y=idf['Target IRR (%)'], name='Target IRR',
                     marker_color='#cce5ff')
        fig3.update_layout(
            barmode='group', height=300,
            margin=dict(l=0,r=0,t=10,b=0),
            legend=dict(orientation='h', y=-0.2)
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    # ── Critical Alerts Snapshot ─────────────────────────────
    st.markdown("---")
    st.subheader("🔴 Critical & High Alerts — Requires Immediate Action")
    
    crit_re   = re_df[re_df['severity_label'].isin(['Critical','High'])][
        ['asset_id','project_name','severity_label','alert_message']].head(3)
    crit_est  = est_df[est_df['severity_label'].isin(['Critical','High'])][
        ['project_id','project_name','severity_label','alert_message']].head(3)
    crit_loan = loan_df[loan_df['severity_label'].isin(['Critical','High'])][
        ['loan_id','loan_type','severity_label','alert_message']].head(3)
    
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown("⚡ **Renewable Energy**")
        if len(crit_re):
            for _, r in crit_re.iterrows():
                st.markdown(f"""
                <div style="background:#fff3cd;border-radius:8px;padding:10px;margin-bottom:8px;border-left:4px solid #fd7e14;">
                    <b>{r['project_name'][:30]}...</b><br>
                    {severity_badge(str(r['severity_label']))} {r['alert_message'][:60]}...
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No critical alerts")
    
    with col_b:
        st.markdown("🏗️ **Real Estate**")
        if len(crit_est):
            for _, r in crit_est.iterrows():
                st.markdown(f"""
                <div style="background:#fff3cd;border-radius:8px;padding:10px;margin-bottom:8px;border-left:4px solid #dc3545;">
                    <b>{r['project_name'][:30]}...</b><br>
                    {severity_badge(str(r['severity_label']))} {r['alert_message'][:60]}...
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No critical alerts")
    
    with col_c:
        st.markdown("💳 **Retail Loans**")
        if len(crit_loan):
            for _, r in crit_loan.iterrows():
                st.markdown(f"""
                <div style="background:#f8d7da;border-radius:8px;padding:10px;margin-bottom:8px;border-left:4px solid #dc3545;">
                    <b>{r['loan_id']} – {r['loan_type']}</b><br>
                    {severity_badge(str(r['severity_label']))} {r['alert_message'][:60]}...
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No critical alerts")


# ═════════════════════════════════════════════════════════════
# PAGE 2: RENEWABLE ENERGY
# ═════════════════════════════════════════════════════════════
elif page == "⚡ Renewable Energy":
    st.subheader("⚡ Renewable Energy Asset Monitor")
    
    # Filters
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        asset_type_filter = st.selectbox("Asset Type", ['All','Solar','Wind'])
    with col_f2:
        state_filter = st.selectbox("State", ['All'] + sorted(re_df['state'].unique()))
    with col_f3:
        overdue_filter = st.checkbox("Show Overdue Only", False)
    
    df_re = re_df.copy()
    if asset_type_filter != 'All':
        df_re = df_re[df_re['asset_type'] == asset_type_filter]
    if state_filter != 'All':
        df_re = df_re[df_re['state'] == state_filter]
    if overdue_filter:
        df_re = df_re[df_re['overdue_days'] > 0]
    if show_anomalies_only:
        df_re = df_re[df_re['is_anomaly']]
    df_re = df_re[df_re['severity_label'].isin(severity_filter)]
    
    # KPIs
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Assets", len(df_re))
    k2.metric("Total Capacity", f"{df_re['capacity_mw'].sum():.0f} MW")
    k3.metric("Avg Performance Ratio", f"{df_re['actual_pr'].mean():.3f}")
    k4.metric("Anomalies Detected", int(df_re['is_anomaly'].sum()),
              delta=f"{int(df_re['severity_label'].eq('Critical').sum())} critical", delta_color="inverse")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Performance Ratio: Expected vs Actual**")
        fig = go.Figure()
        fig.add_scatter(x=df_re['project_name'].str[:20], y=df_re['expected_pr'],
                        mode='markers', name='Expected PR', marker_color='#cce5ff', marker_size=8)
        fig.add_scatter(x=df_re['project_name'].str[:20], y=df_re['actual_pr'],
                        mode='markers', name='Actual PR',
                        marker=dict(
                            color=df_re['severity_label'].map(SEVERITY_COLOR),
                            size=10,
                        ))
        fig.update_layout(height=350, xaxis_tickangle=-45, margin=dict(b=80))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**CY Deviation by State**")
        state_cy = df_re.groupby('state')['cy_deviation'].mean().reset_index()
        state_cy.columns = ['State', 'Avg CY Deviation (kWh/kWp)']
        fig2 = px.bar(state_cy, x='State', y='Avg CY Deviation (kWh/kWp)',
                      color='Avg CY Deviation (kWh/kWp)',
                      color_continuous_scale=['#dc3545','#ffc107','#28a745'])
        fig2.add_hline(y=0, line_dash='dash', line_color='black')
        fig2.update_layout(height=350)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Scatter: PR deviation vs CY deviation
    st.markdown("**Risk Scatter: PR Deviation vs CY Deviation (bubble = overdue days)**")
    fig3 = px.scatter(
        df_re, x='pr_deviation', y='cy_deviation',
        size=df_re['overdue_days'].clip(1,180),
        color='severity_label',
        color_discrete_map=SEVERITY_COLOR,
        hover_data=['project_name','asset_type','state','overdue_days'],
        labels={'pr_deviation':'PR Deviation', 'cy_deviation':'CY Deviation (kWh/kWp)'},
    )
    fig3.add_vline(x=0, line_dash='dash'); fig3.add_hline(y=0, line_dash='dash')
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)
    
    # Data Table
    st.markdown("**Asset Details Table**")
    display_cols = ['asset_id','project_name','asset_type','state','capacity_mw',
                    'actual_pr','pr_deviation','actual_cy_kwh','cy_deviation',
                    'overdue_days','severity_label','alert_message']
    st.dataframe(
        df_re[display_cols].style.applymap(
            lambda v: f'background-color: {SEVERITY_COLOR.get(v, "")}; color: white'
            if v in SEVERITY_COLOR else '',
            subset=['severity_label']
        ),
        use_container_width=True, height=400
    )


# ═════════════════════════════════════════════════════════════
# PAGE 3: REAL ESTATE
# ═════════════════════════════════════════════════════════════
elif page == "🏗️ Real Estate":
    st.subheader("🏗️ Real Estate Project Monitor")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        city_filter = st.selectbox("City", ['All'] + sorted(est_df['city'].unique()))
    with col_f2:
        type_filter = st.selectbox("Project Type", ['All'] + sorted(est_df['project_type'].unique()))
    
    df_est = est_df.copy()
    if city_filter != 'All':
        df_est = df_est[df_est['city'] == city_filter]
    if type_filter != 'All':
        df_est = df_est[df_est['project_type'] == type_filter]
    if show_anomalies_only:
        df_est = df_est[df_est['is_anomaly']]
    df_est = df_est[df_est['severity_label'].isin(severity_filter)]
    
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Projects", len(df_est))
    k2.metric("Delayed Projects", int(df_est['flag_delay'].sum()),
              delta_color="inverse", delta=f"{int(df_est['construction_delay'].sum())} behind >10%")
    k3.metric("Avg Sales Velocity", f"{df_est['sales_velocity_pct'].mean():.1f}%")
    k4.metric("Total Investment", f"₹{df_est['total_cost_cr'].sum():.0f} Cr")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Construction Progress: Planned vs Actual**")
        fig = px.scatter(
            df_est, x='planned_progress_pct', y='actual_progress_pct',
            color='severity_label', color_discrete_map=SEVERITY_COLOR,
            hover_data=['project_name','city','stage'],
            size='total_cost_cr',
        )
        # Diagonal reference line (on-track)
        fig.add_scatter(x=[0,100], y=[0,100], mode='lines',
                        line=dict(color='gray', dash='dash'), name='On Track')
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Collection Shortfall by City**")
        city_coll = df_est.groupby('city')['collection_shortfall'].sum().reset_index()
        fig2 = px.bar(city_coll, x='city', y='collection_shortfall',
                      color='collection_shortfall',
                      color_continuous_scale=['#28a745','#ffc107','#dc3545'],
                      labels={'collection_shortfall':'Shortfall (₹ Lakhs)'})
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("**Project Risk Matrix**")
    df_est['risk_score'] = df_est['severity'].astype(float)
    fig3 = px.treemap(
        df_est, path=['city','project_type','project_name'],
        values='total_cost_cr',
        color='risk_score',
        color_continuous_scale=['#28a745','#ffc107','#dc3545'],
        hover_data=['stage','sales_velocity_pct','flag_delay'],
    )
    fig3.update_layout(height=450)
    st.plotly_chart(fig3, use_container_width=True)
    
    st.markdown("**Project Details**")
    cols = ['project_id','project_name','city','stage','actual_progress_pct','planned_progress_pct',
            'sales_velocity_pct','collection_shortfall','severity_label','alert_message']
    st.dataframe(df_est[cols].style.applymap(
        lambda v: f'background-color:{SEVERITY_COLOR.get(v,"")}; color:white'
        if v in SEVERITY_COLOR else '', subset=['severity_label']
    ), use_container_width=True, height=350)


# ═════════════════════════════════════════════════════════════
# PAGE 4: RETAIL LOANS
# ═════════════════════════════════════════════════════════════
elif page == "💳 Retail Loans":
    st.subheader("💳 Retail Loan Portfolio — NPA & Risk Monitor")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        ltype = st.selectbox("Loan Type", ['All'] + sorted(loan_df['loan_type'].unique()))
    with col_f2:
        lstate = st.selectbox("State", ['All'] + sorted(loan_df['state'].unique()))
    
    df_loan = loan_df.copy()
    if ltype != 'All':  df_loan = df_loan[df_loan['loan_type'] == ltype]
    if lstate != 'All': df_loan = df_loan[df_loan['state'] == lstate]
    if show_anomalies_only: df_loan = df_loan[df_loan['is_anomaly']]
    df_loan = df_loan[df_loan['severity_label'].isin(severity_filter)]
    
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Accounts", len(df_loan))
    k2.metric("NPA Accounts", int(df_loan['is_npa'].sum()))
    k3.metric("NPA Rate", f"{df_loan['is_npa'].mean()*100:.1f}%")
    k4.metric("Avg Credit Score", f"{df_loan['credit_score'].mean():.0f}")
    k5.metric("Avg LTV", f"{df_loan['ltv_ratio'].mean():.2f}")
    
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**NPA Bucket Distribution**")
        bucket_order = ['Standard','SMA-0','SMA-1','SMA-2','NPA-Sub','NPA-D','NPA-L']
        bc = df_loan['npa_bucket'].value_counts().reindex(bucket_order, fill_value=0).reset_index()
        bc.columns = ['Bucket','Count']
        colors = ['#28a745','#8bc34a','#ffc107','#ff9800','#ff5722','#dc3545','#6f1010']
        fig = px.bar(bc, x='Bucket', y='Count', color='Bucket',
                     color_discrete_sequence=colors)
        fig.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Credit Score Distribution**")
        fig2 = px.histogram(df_loan, x='credit_score', nbins=20,
                            color_discrete_sequence=['#0077cc'])
        fig2.add_vline(x=650, line_dash='dash', annotation_text='Risk Threshold')
        fig2.update_layout(height=320)
        st.plotly_chart(fig2, use_container_width=True)
    
    with col3:
        st.markdown("**LTV Ratio vs DPD (Risk Map)**")
        fig3 = px.scatter(
            df_loan.sample(min(150, len(df_loan))),
            x='ltv_ratio', y='dpd',
            color='severity_label',
            color_discrete_map=SEVERITY_COLOR,
            hover_data=['loan_id','loan_type','state','credit_score'],
        )
        fig3.add_vline(x=0.85, line_dash='dash')
        fig3.add_hline(y=90, line_dash='dash')
        fig3.update_layout(height=320)
        st.plotly_chart(fig3, use_container_width=True)
    
    # State-wise NPA
    st.markdown("**State-wise NPA Concentration**")
    state_npa = df_loan.groupby('state').agg(
        npa_count=('is_npa','sum'),
        total=('loan_id','count'),
        avg_outstanding=('outstanding_l','mean')
    ).reset_index()
    state_npa['npa_pct'] = (state_npa['npa_count']/state_npa['total']*100).round(1)
    
    fig4 = px.scatter(
        state_npa, x='state', y='npa_pct',
        size='avg_outstanding',
        color='npa_pct',
        color_continuous_scale=['#28a745','#ffc107','#dc3545'],
        labels={'npa_pct':'NPA %', 'avg_outstanding':'Avg Outstanding (₹L)'},
    )
    fig4.update_layout(height=350)
    st.plotly_chart(fig4, use_container_width=True)
    
    st.markdown("**High Risk Loan Accounts**")
    risk_cols = ['loan_id','loan_type','lender','state','outstanding_l',
                 'dpd','npa_bucket','ltv_ratio','credit_score','severity_label','alert_message']
    high_risk = df_loan[df_loan['severity_label'].isin(['Critical','High'])][risk_cols]
    st.dataframe(high_risk.style.applymap(
        lambda v: f'background-color:{SEVERITY_COLOR.get(v,"")}; color:white'
        if v in SEVERITY_COLOR else '', subset=['severity_label']
    ), use_container_width=True, height=350)


# ═════════════════════════════════════════════════════════════
# PAGE 5: ANOMALY ALERT CENTER
# ═════════════════════════════════════════════════════════════
elif page == "🔔 Anomaly Alert Center":
    st.subheader("🔔 Unified Anomaly Alert Center")
    st.info("All anomalies across asset classes ranked by severity. Combines ML (Isolation Forest) + Z-Score + Business Rules.", icon="ℹ️")
    
    # Combine all anomalies
    re_alerts = re_df[re_df['is_anomaly']][
        ['asset_id','severity','severity_label','alert_message']
    ].assign(asset_class='Renewable Energy').rename(columns={'asset_id':'id'})
    
    est_alerts = est_df[est_df['is_anomaly']][
        ['project_id','severity','severity_label','alert_message']
    ].assign(asset_class='Real Estate').rename(columns={'project_id':'id'})
    
    loan_alerts = loan_df[loan_df['is_anomaly']][
        ['loan_id','severity','severity_label','alert_message']
    ].assign(asset_class='Retail Loans').rename(columns={'loan_id':'id'})
    
    all_alerts = pd.concat([re_alerts, est_alerts, loan_alerts])
    all_alerts = all_alerts[all_alerts['severity_label'].isin(severity_filter)]
    all_alerts = all_alerts.sort_values('severity', ascending=False).reset_index(drop=True)
    
    # Summary metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Alerts", len(all_alerts))
    c2.metric("🔴 Critical", int((all_alerts['severity_label']=='Critical').sum()))
    c3.metric("🟠 High", int((all_alerts['severity_label']=='High').sum()))
    c4.metric("🟡 Medium", int((all_alerts['severity_label']=='Medium').sum()))
    
    st.markdown("---")
    
    # Alert feed
    st.markdown("**Live Alert Feed (sorted by severity)**")
    for _, row in all_alerts.head(30).iterrows():
        sev = str(row['severity_label'])
        color = SEVERITY_COLOR.get(sev, '#aaa')
        icon = {'Critical':'🔴','High':'🟠','Medium':'🟡','Low':'🟢'}.get(sev,'⚪')
        st.markdown(f"""
        <div style="background:white;border-radius:10px;padding:14px 18px;
                    margin-bottom:8px;border-left:5px solid {color};
                    box-shadow:0 1px 6px rgba(0,0,0,0.07);">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <span style="font-weight:700;color:#003366;">{icon} {row['id']}</span>
                    &nbsp;<span style="background:{color};color:white;padding:2px 10px;
                    border-radius:20px;font-size:0.75rem;">{sev}</span>
                    &nbsp;<span style="color:#555;font-size:0.8rem;">[{row['asset_class']}]</span>
                </div>
                <span style="color:#888;font-size:0.8rem;">Severity Score: {row['severity']}/100</span>
            </div>
            <div style="margin-top:6px;color:#444;font-size:0.9rem;">
                {row['alert_message']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Severity heatmap over asset classes
    st.markdown("---")
    st.markdown("**Severity Distribution by Asset Class**")
    pivot = all_alerts.groupby(['asset_class','severity_label']).size().unstack(fill_value=0)
    pivot = pivot.reindex(columns=['Critical','High','Medium','Low'], fill_value=0)
    fig = px.imshow(
        pivot,
        color_continuous_scale=['#28a745','#ffc107','#dc3545'],
        text_auto=True,
        aspect='auto',
    )
    fig.update_layout(height=250)
    st.plotly_chart(fig, use_container_width=True)


# ═════════════════════════════════════════════════════════════
# PAGE 6: AGILE SPRINT TRACKER
# ═════════════════════════════════════════════════════════════
elif page == "📋 Agile Sprint Tracker":
    st.subheader("📋 Agile Sprint Tracker — Product Backlog")
    st.info("Simulates TruBoard's internal Product Strategy Agile workflow. Demonstrates BA's SDLC understanding.", icon="ℹ️")
    
    sprint_filter = st.selectbox("Sprint", ['All'] + sorted(backlog['sprint'].unique().tolist()))
    df_bl = backlog if sprint_filter == 'All' else backlog[backlog['sprint'] == sprint_filter]
    
    # Sprint velocity
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Stories", len(df_bl))
    col2.metric("Total Story Points", df_bl['story_points'].sum())
    col3.metric("Done", int((df_bl['status']=='Done').sum()))
    col4.metric("In Progress", int((df_bl['status']=='In Progress').sum()))
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Sprint Velocity (Story Points)**")
        vel = backlog.groupby('sprint')['story_points'].sum().reset_index()
        vel_done = backlog[backlog['status']=='Done'].groupby('sprint')['story_points'].sum().reset_index()
        vel_done.columns = ['sprint','done_pts']
        vel = vel.merge(vel_done, on='sprint', how='left').fillna(0)
        fig = go.Figure()
        fig.add_bar(x=vel['sprint'], y=vel['story_points'], name='Planned', marker_color='#cce5ff')
        fig.add_bar(x=vel['sprint'], y=vel['done_pts'], name='Done', marker_color='#0055a5')
        fig.update_layout(barmode='overlay', xaxis_title='Sprint', yaxis_title='Story Points', height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Status Distribution**")
        sc = df_bl['status'].value_counts().reset_index()
        sc.columns = ['Status','Count']
        colors_map = {'Done':'#28a745','In Progress':'#0077cc','To Do':'#adb5bd'}
        fig2 = px.pie(sc, values='Count', names='Status',
                      color='Status', color_discrete_map=colors_map, hole=0.4)
        fig2.update_layout(height=300)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Kanban Board View
    st.markdown("**Kanban Board**")
    statuses = ['To Do', 'In Progress', 'Done']
    cols = st.columns(3)
    for i, s in enumerate(statuses):
        with cols[i]:
            st.markdown(f"**{s}** ({len(df_bl[df_bl['status']==s])} stories)")
            for _, row in df_bl[df_bl['status']==s].iterrows():
                p_color = {'P0':'#dc3545','P1':'#fd7e14','P2':'#6c757d'}.get(row['priority'],'#aaa')
                st.markdown(f"""
                <div style="background:white;border-radius:8px;padding:12px;margin-bottom:8px;
                            box-shadow:0 1px 5px rgba(0,0,0,0.08);border-top:3px solid {p_color};">
                    <div style="font-size:0.7rem;color:{p_color};font-weight:700;">{row['priority']} | {row['epic']}</div>
                    <div style="font-size:0.85rem;margin:4px 0;">{row['user_story'][:80]}...</div>
                    <div style="font-size:0.75rem;color:#888;">🎯 {row['story_points']} pts | Sprint {row['sprint']}</div>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("**Full Backlog**")
    st.dataframe(df_bl, use_container_width=True)


# ═════════════════════════════════════════════════════════════
# PAGE 7: BRD / PRD GENERATOR
# ═════════════════════════════════════════════════════════════
elif page == "📄 BRD / PRD Generator":
    st.subheader("📄 BA Document Generator — BRD & PRD")
    st.info(
        "This module demonstrates a Business Analyst's core skill: translating business "
        "discussions into structured product documentation (BRD, PRD, User Stories).",
        icon="💼"
    )
    
    with st.form("doc_form"):
        feature_name = st.text_input(
            "Feature Name",
            value="AI-Powered Portfolio Anomaly Intelligence Dashboard"
        )
        doc_type = st.radio("Document Type", ["BRD (Business Requirements)", "PRD (Product Requirements)", "Both"])
        submitted = st.form_submit_button("📝 Generate Document(s)", type="primary")
    
    if submitted and feature_name:
        os.makedirs('outputs', exist_ok=True)
        files_generated = []
        
        with st.spinner("Generating structured documents..."):
            if "BRD" in doc_type or doc_type == "Both":
                brd_path = f"outputs/BRD_{feature_name[:30].replace(' ','_')}.docx"
                generate_brd(feature_name, brd_path)
                files_generated.append(('BRD', brd_path))
            
            if "PRD" in doc_type or doc_type == "Both":
                prd_path = f"outputs/PRD_{feature_name[:30].replace(' ','_')}.docx"
                generate_prd(feature_name, prd_path)
                files_generated.append(('PRD', prd_path))
        
        st.success(f"✅ Generated {len(files_generated)} document(s) successfully!")
        
        for doc_name, path in files_generated:
            if os.path.exists(path):
                with open(path, 'rb') as f:
                    st.download_button(
                        label=f"⬇️ Download {doc_name}.docx",
                        data=f.read(),
                        file_name=os.path.basename(path),
                        mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                    )
    
    # Show what's inside
    st.markdown("---")
    st.markdown("**What's included in each document:**")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **📋 BRD Contains:**
        - Document control & version history
        - Executive summary
        - Business context (AS-IS → TO-BE)
        - Stakeholder analysis matrix
        - Functional requirements table
        - Non-functional requirements
        - User stories with acceptance criteria
        - Assumptions & constraints
        - Risk register
        - Sign-off table
        """)
    with col2:
        st.markdown("""
        **📘 PRD Contains:**
        - Feature overview
        - Goals & success metrics
        - User personas (3 detailed)
        - MoSCoW feature scope
        - Logic flows (Anomaly + Reporting)
        - API specifications
        - Edge cases & handling
        - Acceptance criteria (DoD)
        - Agile sprint plan
        """)
    
    st.markdown("---")
    st.markdown("**Methodology: How Anomaly Detection Works**")
    tab1, tab2, tab3 = st.tabs(["📐 Architecture", "🤖 ML Pipeline", "📊 Severity Formula"])
    
    with tab1:
        st.code("""
Data Sources
    │
    ├── Renewable Energy CSVs (daily KPIs: PR, CY, overdue)
    ├── Real Estate reports (progress %, collection, cost)
    └── Retail Loan data (DPD, LTV, credit score)
    │
    ▼
Data Pipeline (data_generator.py)
    │  → Faker-based synthetic data with realistic distributions
    │  → Configurable noise injection for KPI deviations
    │
    ▼
Anomaly Engine (anomaly_engine.py)
    │  → StandardScaler normalization
    │  → Z-score per KPI (|z| > 2 → flag)
    │  → Isolation Forest (contamination=0.12–0.15)
    │  → Business rule engine (domain-specific thresholds)
    │  → Composite severity score [0–100]
    │
    ▼
Streamlit Dashboard (app.py)
    │  → 360° portfolio overview
    │  → Per-asset-class deep dives
    │  → Unified alert center
    │  → Sprint tracker / Kanban
    └─ → BRD/PRD generator (python-docx)
        """, language='text')
    
    with tab2:
        st.code("""
# Isolation Forest — detects outliers without labeled data
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

features = ['pr_deviation', 'cy_deviation', 'overdue_days']
X_scaled = StandardScaler().fit_transform(df[features].fillna(0))

iso = IsolationForest(contamination=0.15, random_state=42)
df['iso_label']  = iso.fit_predict(X_scaled)  # -1 = anomaly
df['iso_score']  = iso.score_samples(X_scaled) # lower = more anomalous

# Z-Score for statistical deviation
from scipy import stats
df['pr_z'] = stats.zscore(df['pr_deviation'].fillna(0))
        """, language='python')
    
    with tab3:
        st.markdown("""
        **Severity = 0.4 × Z-score component + 0.3 × Rule flag + 0.3 × ML score**
        
        | Component | Weight | Description |
        |-----------|--------|-------------|
        | Z-score   | 40%    | Statistical deviation from mean (normalized to 0–40) |
        | Rule flag | 30%    | Binary: domain rule triggered (e.g., PR drop >5%) |
        | ML score  | 30%    | Isolation Forest anomaly intensity (normalized) |
        
        | Score Range | Label    |
        |-------------|----------|
        | 0–25        | 🟢 Low   |
        | 26–50       | 🟡 Medium|
        | 51–75       | 🟠 High  |
        | 76–100      | 🔴 Critical |
        """)

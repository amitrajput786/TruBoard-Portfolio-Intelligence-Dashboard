"""
TruBoard Portfolio Intelligence - Anomaly Detection Engine
Uses Isolation Forest + Z-Score + Rule-based logic to flag:
  - Underperforming renewable assets (PR drop, yield deviation)
  - Real estate construction delays & collection shortfalls
  - NPA risk in retail loans (DPD escalation, LTV risk)
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from scipy import stats
import warnings
warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────────────
# SEVERITY SCORING (0-100)
# ─────────────────────────────────────────────────────

def compute_severity(z_score: float, rule_flag: bool, anomaly_score: float) -> int:
    """Combine ML anomaly score, statistical z-score and rule flag into 0-100 severity."""
    z_component    = min(abs(z_score) / 3.0, 1.0) * 40      # max 40 pts from z-score
    rule_component = 30 if rule_flag else 0                   # max 30 pts from rules
    ml_component   = max(0, (1 - anomaly_score)) * 30        # max 30 pts from ML
    return int(round(z_component + rule_component + ml_component))


# ─────────────────────────────────────────────────────
# 1. RENEWABLE ENERGY ANOMALIES
# ─────────────────────────────────────────────────────

def detect_renewable_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flags:
      - Performance Ratio (PR) drop > 5%
      - CY/Yield deviation > 10%
      - Overdue > 30 days
      - Isolation Forest outlier on combined KPIs
    """
    df = df.copy()
    
    # ── Statistical z-scores ──────────────────────────
    df['pr_z']  = stats.zscore(df['pr_deviation'].fillna(0))
    df['cy_z']  = stats.zscore(df['cy_deviation'].fillna(0))
    
    # ── Rule-based flags ─────────────────────────────
    df['flag_pr_drop']      = df['pr_deviation'] < -0.05
    df['flag_cy_drop']      = df['cy_deviation'] < df['expected_cy_kwh'] * -0.10
    df['flag_overdue']      = df['overdue_days'] > 30
    df['rule_flag']         = df['flag_pr_drop'] | df['flag_cy_drop'] | df['flag_overdue']
    
    # ── Isolation Forest on KPI features ─────────────
    features = ['pr_deviation', 'cy_deviation', 'overdue_days']
    X = df[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    iso = IsolationForest(contamination=0.15, random_state=42)
    df['iso_label']  = iso.fit_predict(X_scaled)       # -1 = anomaly
    df['iso_score']  = iso.score_samples(X_scaled)     # lower = more anomalous
    df['is_anomaly'] = df['iso_label'] == -1
    
    # ── Severity ──────────────────────────────────────
    df['severity'] = df.apply(
        lambda r: compute_severity(r['pr_z'], r['rule_flag'], r['iso_score']), axis=1
    )
    df['severity_label'] = pd.cut(
        df['severity'], bins=[0, 25, 50, 75, 100],
        labels=['Low', 'Medium', 'High', 'Critical'], include_lowest=True
    )
    
    # ── Alert message ─────────────────────────────────
    def build_alert(row):
        msgs = []
        if row['flag_pr_drop']:
            msgs.append(f"PR drop {abs(row['pr_deviation']*100):.1f}%")
        if row['flag_cy_drop']:
            msgs.append(f"CY below expected by {abs(row['cy_deviation']):.0f} kWh/kWp")
        if row['flag_overdue']:
            msgs.append(f"Loan overdue {row['overdue_days']} days")
        if row['is_anomaly'] and not msgs:
            msgs.append("ML-detected anomaly in operational KPIs")
        return "; ".join(msgs) if msgs else "Performing within norms"
    
    df['alert_message'] = df.apply(build_alert, axis=1)
    
    return df.drop(columns=['pr_z', 'cy_z', 'iso_label', 'iso_score'])


# ─────────────────────────────────────────────────────
# 2. REAL ESTATE ANOMALIES
# ─────────────────────────────────────────────────────

def detect_realestate_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flags:
      - Construction delay (actual_progress < planned by >10%)
      - Collection shortfall > 20%
      - Cost overrun
      - Low sales velocity (<30% sold)
    """
    df = df.copy()
    
    df['progress_gap']    = df['planned_progress_pct'] - df['actual_progress_pct']
    df['collection_gap_pct'] = (
        (df['collection_expected_l'] - df['collection_actual_l'])
        / df['collection_expected_l'].replace(0, 1) * 100
    ).round(2)
    
    # ── Z-scores ─────────────────────────────────────
    df['prog_z']       = stats.zscore(df['progress_gap'].fillna(0))
    df['collect_z']    = stats.zscore(df['collection_gap_pct'].fillna(0))
    
    # ── Rule flags ───────────────────────────────────
    df['flag_delay']        = df['progress_gap'] > 10
    df['flag_collection']   = df['collection_gap_pct'] > 20
    df['flag_cost_overrun'] = df['cost_overrun_flag']
    df['flag_low_sales']    = df['sales_velocity_pct'] < 30
    df['rule_flag']         = (df['flag_delay'] | df['flag_collection'] |
                                df['flag_cost_overrun'] | df['flag_low_sales'])
    
    # ── Isolation Forest ─────────────────────────────
    features = ['progress_gap', 'collection_gap_pct', 'sales_velocity_pct', 'amount_spent_cr']
    X = df[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    iso = IsolationForest(contamination=0.15, random_state=42)
    df['iso_label'] = iso.fit_predict(X_scaled)
    df['iso_score'] = iso.score_samples(X_scaled)
    df['is_anomaly'] = df['iso_label'] == -1
    
    # ── Severity ─────────────────────────────────────
    df['severity'] = df.apply(
        lambda r: compute_severity(r['prog_z'], r['rule_flag'], r['iso_score']), axis=1
    )
    df['severity_label'] = pd.cut(
        df['severity'], bins=[0, 25, 50, 75, 100],
        labels=['Low', 'Medium', 'High', 'Critical'], include_lowest=True
    )
    
    def build_alert(row):
        msgs = []
        if row['flag_delay']:       msgs.append(f"Construction {row['progress_gap']:.1f}% behind schedule")
        if row['flag_collection']:  msgs.append(f"Collection shortfall {row['collection_gap_pct']:.1f}%")
        if row['flag_cost_overrun']:msgs.append("Cost overrun risk (>90% budget consumed)")
        if row['flag_low_sales']:   msgs.append(f"Low sales velocity {row['sales_velocity_pct']:.1f}%")
        if row['is_anomaly'] and not msgs: msgs.append("ML-detected anomaly")
        return "; ".join(msgs) if msgs else "Project within norms"
    
    df['alert_message'] = df.apply(build_alert, axis=1)
    return df.drop(columns=['prog_z', 'collect_z', 'iso_label', 'iso_score'])


# ─────────────────────────────────────────────────────
# 3. RETAIL LOAN ANOMALIES
# ─────────────────────────────────────────────────────

def detect_loan_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flags:
      - DPD escalation (SMA-2 / NPA)
      - High LTV ratio with low credit score (twin risk)
      - Isolation Forest on loan features
    """
    df = df.copy()
    
    # ── Rule flags ───────────────────────────────────
    df['flag_npa']        = df['is_npa']
    df['flag_high_ltv']   = df['ltv_ratio'] > 0.85
    df['flag_low_credit'] = df['credit_score'] < 650
    df['flag_twin_risk']  = df['flag_high_ltv'] & df['flag_low_credit']
    df['flag_sma']        = df['npa_bucket'].isin(['SMA-1', 'SMA-2'])
    df['rule_flag']       = df['flag_npa'] | df['flag_twin_risk'] | df['flag_sma']
    
    # ── Z-scores ─────────────────────────────────────
    df['dpd_z']     = stats.zscore(df['dpd'].fillna(0))
    df['ltv_z']     = stats.zscore(df['ltv_ratio'].fillna(0))
    
    # ── Isolation Forest ─────────────────────────────
    features = ['dpd', 'ltv_ratio', 'credit_score', 'outstanding_l']
    X = df[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    iso = IsolationForest(contamination=0.12, random_state=42)
    df['iso_label'] = iso.fit_predict(X_scaled)
    df['iso_score'] = iso.score_samples(X_scaled)
    df['is_anomaly'] = df['iso_label'] == -1
    
    # ── Severity ─────────────────────────────────────
    df['severity'] = df.apply(
        lambda r: compute_severity(r['dpd_z'], r['rule_flag'], r['iso_score']), axis=1
    )
    df['severity_label'] = pd.cut(
        df['severity'], bins=[0, 25, 50, 75, 100],
        labels=['Low', 'Medium', 'High', 'Critical'], include_lowest=True
    )
    
    def build_alert(row):
        msgs = []
        if row['flag_npa']:       msgs.append(f"NPA – {row['npa_bucket']} (DPD {row['dpd']})")
        if row['flag_twin_risk']: msgs.append(f"High LTV {row['ltv_ratio']:.2f} + Low credit {row['credit_score']}")
        if row['flag_sma'] and not row['flag_npa']: msgs.append(f"SMA account – watch closely (DPD {row['dpd']})")
        if row['is_anomaly'] and not msgs: msgs.append("ML-detected behavioral anomaly")
        return "; ".join(msgs) if msgs else "Performing normally"
    
    df['alert_message'] = df.apply(build_alert, axis=1)
    return df.drop(columns=['dpd_z', 'ltv_z', 'iso_label', 'iso_score'])


# ─────────────────────────────────────────────────────
# SUMMARY STATS
# ─────────────────────────────────────────────────────

def portfolio_summary(re_df, estate_df, loans_df):
    """Returns key portfolio KPIs as a dict for the dashboard header."""
    return {
        # Renewable
        'total_mw':           re_df['capacity_mw'].sum().round(1),
        're_anomalies':       int(re_df['is_anomaly'].sum()),
        're_critical':        int((re_df['severity_label'] == 'Critical').sum()),
        'avg_pr':             re_df['actual_pr'].mean().round(3),
        # Real Estate
        'total_projects':     len(estate_df),
        'delayed_projects':   int(estate_df['flag_delay'].sum()),
        'avg_sales_velocity': estate_df['sales_velocity_pct'].mean().round(1),
        # Loans
        'total_loan_aum_cr':  (loans_df['outstanding_l'].sum() / 100).round(1),
        'npa_count':          int(loans_df['is_npa'].sum()),
        'npa_pct':            round(loans_df['is_npa'].mean() * 100, 2),
        'loan_anomalies':     int(loans_df['is_anomaly'].sum()),
        # Portfolio IRR
        'avg_re_irr':         re_df['irr_percent'].mean().round(2),
        'avg_estate_irr':     estate_df['irr_percent'].mean().round(2),
    }

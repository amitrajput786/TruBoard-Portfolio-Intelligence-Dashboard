"""
TruBoard Portfolio Intelligence - Data Generator
Generates realistic multi-asset portfolio data mimicking TruBoard's domain:
  - Renewable Energy (Solar/Wind)
  - Real Estate (Under-construction projects)
  - Retail Loans (SME / Personal)
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import os

fake = Faker('en_IN')
np.random.seed(42)
random.seed(42)

# ──────────────────────────────────────────────
# 1. RENEWABLE ENERGY ASSETS
# ──────────────────────────────────────────────

def generate_renewable_assets(n=30):
    asset_types = ['Solar', 'Wind']
    states = ['Rajasthan', 'Gujarat', 'Tamil Nadu', 'Maharashtra', 'Andhra Pradesh',
              'Karnataka', 'Madhya Pradesh', 'Telangana']
    lenders = ['SBI', 'HDFC Bank', 'ICICI Bank', 'REC Ltd', 'PFC', 'Axis Bank']
    statuses = ['Operational', 'Under Construction', 'Commissioning']
    
    records = []
    for i in range(n):
        asset_type = random.choice(asset_types)
        capacity_mw = round(random.uniform(5, 200), 2)
        state = random.choice(states)
        cod = fake.date_between(start_date='-4y', end_date='today')
        
        # KPIs with realistic noise
        if asset_type == 'Solar':
            expected_pr = round(random.uniform(0.74, 0.82), 3)   # Performance Ratio
            actual_pr   = round(expected_pr + np.random.normal(0, 0.04), 3)
            expected_cy = round(random.uniform(1400, 1900), 1)    # CUF / yield
            actual_cy   = round(expected_cy + np.random.normal(0, 120), 1)
        else:
            expected_pr = round(random.uniform(0.82, 0.95), 3)
            actual_pr   = round(expected_pr + np.random.normal(0, 0.05), 3)
            expected_cy = round(random.uniform(2000, 3200), 1)
            actual_cy   = round(expected_cy + np.random.normal(0, 150), 1)
        
        loan_amount_cr = round(capacity_mw * random.uniform(3.5, 5.5), 2)
        outstanding_cr = round(loan_amount_cr * random.uniform(0.3, 0.95), 2)
        overdue_days   = random.choices([0, 0, 0, 30, 60, 90, 120, 180],
                                        weights=[50, 20, 10, 8, 5, 4, 2, 1])[0]
        
        irr = round(random.uniform(9.5, 14.5), 2)
        
        records.append({
            'asset_id':       f'RE{i+1:04d}',
            'asset_type':     asset_type,
            'project_name':   f'{state} {asset_type} {capacity_mw} MW',
            'state':          state,
            'capacity_mw':    capacity_mw,
            'lender':         random.choice(lenders),
            'status':         random.choices(statuses, weights=[70, 20, 10])[0],
            'cod_date':       cod,
            'expected_pr':    expected_pr,
            'actual_pr':      actual_pr,
            'pr_deviation':   round(actual_pr - expected_pr, 3),
            'expected_cy_kwh':expected_cy,
            'actual_cy_kwh':  actual_cy,
            'cy_deviation':   round(actual_cy - expected_cy, 1),
            'loan_amount_cr': loan_amount_cr,
            'outstanding_cr': outstanding_cr,
            'overdue_days':   overdue_days,
            'irr_percent':    irr,
            'last_inspection': fake.date_between(start_date='-6m', end_date='today'),
        })
    
    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 2. REAL ESTATE PROJECTS
# ──────────────────────────────────────────────

def generate_real_estate_projects(n=25):
    cities = ['Mumbai', 'Pune', 'Bengaluru', 'Hyderabad', 'Chennai', 'Noida', 'Gurugram']
    types  = ['Residential', 'Commercial', 'Mixed Use']
    stages = ['Foundation', 'Structure', 'Finishing', 'OC Received', 'Possession']
    investors = ['HDFC Capital', 'Actis', 'Blackstone', 'GIC', 'Piramal Capital', 'KKR']
    
    records = []
    for i in range(n):
        city = random.choice(cities)
        proj_type = random.choice(types)
        total_units = random.randint(50, 800)
        sold_units  = random.randint(0, total_units)
        total_cost  = round(random.uniform(50, 800), 1)    # Cr
        spent       = round(total_cost * random.uniform(0.2, 0.9), 1)
        
        planned_completion = fake.date_between(start_date='today', end_date='+3y')
        start_date         = fake.date_between(start_date='-3y', end_date='-6m')
        
        # Construction progress
        planned_progress = random.uniform(30, 95)
        actual_progress  = round(planned_progress + np.random.normal(0, 8), 1)
        actual_progress  = max(0, min(100, actual_progress))
        delay_flag       = actual_progress < planned_progress - 10
        
        collection_expected = round(sold_units * random.uniform(0.8, 1.2) * 50, 1)  # Lakhs
        collection_actual   = round(collection_expected * random.uniform(0.6, 1.05), 1)
        
        irr = round(random.uniform(12, 22), 2)
        
        records.append({
            'project_id':            f'RE-RE{i+1:04d}',
            'project_name':          f'{city} {proj_type} - {fake.last_name()} Heights',
            'city':                  city,
            'project_type':          proj_type,
            'investor':              random.choice(investors),
            'stage':                 random.choice(stages),
            'total_units':           total_units,
            'sold_units':            sold_units,
            'unsold_units':          total_units - sold_units,
            'sales_velocity_pct':    round(sold_units / total_units * 100, 1),
            'total_cost_cr':         total_cost,
            'amount_spent_cr':       spent,
            'cost_overrun_flag':     spent > total_cost * 0.9,
            'planned_progress_pct':  round(planned_progress, 1),
            'actual_progress_pct':   actual_progress,
            'construction_delay':    delay_flag,
            'collection_expected_l': collection_expected,
            'collection_actual_l':   collection_actual,
            'collection_shortfall':  round(collection_expected - collection_actual, 1),
            'planned_completion':    planned_completion,
            'start_date':            start_date,
            'irr_percent':           irr,
            'last_site_visit':       fake.date_between(start_date='-3m', end_date='today'),
        })
    
    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 3. RETAIL LOAN PORTFOLIO
# ──────────────────────────────────────────────

def generate_retail_loans(n=200):
    loan_types  = ['SME Term Loan', 'Personal Loan', 'Home Loan', 'LAP', 'MSME Working Capital']
    lenders     = ['SBI', 'HDFC Bank', 'ICICI Bank', 'Axis Bank', 'Kotak', 'IndusInd']
    states      = ['Maharashtra', 'Gujarat', 'Karnataka', 'Tamil Nadu', 'UP', 'Rajasthan',
                   'West Bengal', 'Delhi', 'Telangana', 'Haryana']
    npa_buckets = ['Standard', 'SMA-0', 'SMA-1', 'SMA-2', 'NPA-Sub', 'NPA-D', 'NPA-L']
    
    records = []
    for i in range(n):
        loan_amount = round(random.uniform(1, 500), 2)   # Lakhs
        disbursed   = fake.date_between(start_date='-5y', end_date='-30d')
        tenure_mo   = random.choice([12, 24, 36, 48, 60, 84, 120, 180, 240])
        
        emi = round(loan_amount * random.uniform(1.5, 2.5) / tenure_mo, 2)
        dpd = random.choices([0, 0, 1, 30, 60, 90, 180, 365],
                              weights=[50, 20, 10, 8, 5, 4, 2, 1])[0]
        
        bucket = 'Standard' if dpd == 0 else \
                 'SMA-0'    if dpd <= 30 else \
                 'SMA-1'    if dpd <= 60 else \
                 'SMA-2'    if dpd <= 90 else \
                 'NPA-Sub'  if dpd <= 180 else \
                 'NPA-D'    if dpd <= 365 else 'NPA-L'
        
        outstanding = round(loan_amount * random.uniform(0.1, 0.95), 2)
        
        records.append({
            'loan_id':          f'RL{i+1:06d}',
            'loan_type':        random.choice(loan_types),
            'lender':           random.choice(lenders),
            'state':            random.choice(states),
            'loan_amount_l':    loan_amount,
            'outstanding_l':    outstanding,
            'emi_l':            emi,
            'tenure_months':    tenure_mo,
            'disbursement_date':disbursed,
            'dpd':              dpd,
            'npa_bucket':       bucket,
            'is_npa':           dpd > 90,
            'credit_score':     random.randint(550, 850),
            'ltv_ratio':        round(random.uniform(0.5, 0.95), 2),
            'collection_flag':  dpd > 30,
        })
    
    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# 4. AGILE SPRINT / FEATURE BACKLOG
# ──────────────────────────────────────────────

def generate_sprint_backlog():
    """Simulates a product team's sprint backlog — for BA demonstration"""
    stories = [
        # Epic: Portfolio Dashboard
        {'epic': 'Portfolio Dashboard', 'user_story': 'As a lender, I want a 360° portfolio view so I can assess risk at a glance.',
         'priority': 'P0', 'story_points': 8, 'status': 'Done', 'sprint': 1},
        {'epic': 'Portfolio Dashboard', 'user_story': 'As an analyst, I want KPI cards per asset so I can track performance daily.',
         'priority': 'P0', 'story_points': 5, 'status': 'Done', 'sprint': 1},
        {'epic': 'Portfolio Dashboard', 'user_story': 'As an asset owner, I want trend charts for IRR so I can compare periods.',
         'priority': 'P1', 'story_points': 3, 'status': 'Done', 'sprint': 1},
        # Epic: Anomaly Detection
        {'epic': 'Anomaly Detection', 'user_story': 'As a PM, I want automated alerts when PR drops >5% so I can act immediately.',
         'priority': 'P0', 'story_points': 13, 'status': 'Done', 'sprint': 2},
        {'epic': 'Anomaly Detection', 'user_story': 'As an analyst, I want anomaly severity scores so I can prioritize issues.',
         'priority': 'P1', 'story_points': 8, 'status': 'In Progress', 'sprint': 2},
        {'epic': 'Anomaly Detection', 'user_story': 'As a lender, I want NPA risk flags on loan accounts so I can trigger collection.',
         'priority': 'P0', 'story_points': 5, 'status': 'In Progress', 'sprint': 2},
        # Epic: BRD/PRD Automation
        {'epic': 'BRD/PRD Generator', 'user_story': 'As a BA, I want template-based BRD generation so I can reduce documentation time.',
         'priority': 'P1', 'story_points': 8, 'status': 'Done', 'sprint': 3},
        {'epic': 'BRD/PRD Generator', 'user_story': 'As a PM, I want auto-generated user stories from BRD so I can load sprint backlog.',
         'priority': 'P2', 'story_points': 5, 'status': 'To Do', 'sprint': 3},
        # Epic: Compliance
        {'epic': 'Compliance Module', 'user_story': 'As a compliance officer, I want covenant tracking so I can flag breaches.',
         'priority': 'P0', 'story_points': 13, 'status': 'Done', 'sprint': 3},
        {'epic': 'Compliance Module', 'user_story': 'As an auditor, I want automated reports so I can submit to regulators.',
         'priority': 'P1', 'story_points': 8, 'status': 'To Do', 'sprint': 4},
        # Epic: Reporting
        {'epic': 'Reporting Engine', 'user_story': 'As a capital provider, I want PDF reports with charts so I can share with board.',
         'priority': 'P0', 'story_points': 5, 'status': 'In Progress', 'sprint': 4},
        {'epic': 'Reporting Engine', 'user_story': 'As an analyst, I want Excel export of portfolio data so I can do offline analysis.',
         'priority': 'P2', 'story_points': 3, 'status': 'To Do', 'sprint': 4},
    ]
    return pd.DataFrame(stories)


# ──────────────────────────────────────────────
# MAIN: Generate & Save All Data
# ──────────────────────────────────────────────

def generate_all(output_dir='data'):
    os.makedirs(output_dir, exist_ok=True)
    
    re_assets  = generate_renewable_assets(30)
    re_estate  = generate_real_estate_projects(25)
    loans      = generate_retail_loans(200)
    backlog    = generate_sprint_backlog()
    
    re_assets.to_csv(f'{output_dir}/renewable_assets.csv', index=False)
    re_estate.to_csv(f'{output_dir}/real_estate_projects.csv', index=False)
    loans.to_csv(f'{output_dir}/retail_loans.csv', index=False)
    backlog.to_csv(f'{output_dir}/sprint_backlog.csv', index=False)
    
    print(f"✅ Generated {len(re_assets)} renewable assets")
    print(f"✅ Generated {len(re_estate)} real estate projects")
    print(f"✅ Generated {len(loans)} retail loan accounts")
    print(f"✅ Generated {len(backlog)} sprint backlog items")
    return re_assets, re_estate, loans, backlog


if __name__ == '__main__':
    generate_all()

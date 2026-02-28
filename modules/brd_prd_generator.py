"""
BRD/PRD Generator - Automatic document generation
Creates structured Business Requirements and Product Requirements documents (DOCX format)
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from datetime import datetime
import os


def generate_brd(project_name="TruBoard Portfolio Intelligence", output_dir="outputs"):
    """Generate a structured Business Requirements Document (BRD) as DOCX"""
    os.makedirs(output_dir, exist_ok=True)
    
    doc = Document()
    
    # Title Page
    title = doc.add_heading(project_name, level=0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    subtitle = doc.add_paragraph("Business Requirements Document (BRD)")
    subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    subtitle.runs[0].font.size = Pt(14)
    
    doc.add_paragraph(f"Version: 1.0\nDate: {datetime.now().strftime('%Y-%m-%d')}")
    doc.add_page_break()
    
    # Table of Contents
    doc.add_heading("Table of Contents", level=1)
    toc_items = [
        "1. Executive Summary",
        "2. Business Context & Objectives",
        "3. Stakeholder Analysis",
        "4. Current State (AS-IS) Analysis",
        "5. Proposed State (TO-BE) Analysis",
        "6. Functional Requirements",
        "7. Non-Functional Requirements",
        "8. User Stories & Epics",
        "9. Risk Register",
        "10. Approval & Sign-off"
    ]
    for item in toc_items:
        doc.add_paragraph(item, style='List Bullet')
    doc.add_page_break()
    
    # Executive Summary
    doc.add_heading("1. Executive Summary", level=1)
    doc.add_paragraph(
        "The TruBoard Portfolio Intelligence platform is an AI-powered asset performance monitoring system designed "
        "to track and optimize multi-asset portfolios across renewable energy, real estate, and retail loans. "
        "This BRD outlines the strategic vision, functional requirements, and implementation roadmap."
    )
    
    # Business Context
    doc.add_heading("2. Business Context & Objectives", level=1)
    doc.add_heading("Business Drivers", level=2)
    doc.add_paragraph(
        "• Enhance portfolio visibility across $1.8Bn AUM\n"
        "• Reduce manual KPI review effort by 80%\n"
        "• Enable real-time anomaly detection & alerting\n"
        "• Streamline compliance & reporting workflows"
    )
    
    doc.add_heading("Strategic Objectives", level=2)
    objectives = [
        ("Operational Efficiency", "Automate KPI tracking and anomaly detection across asset classes"),
        ("Risk Mitigation", "Early flagging of portfolio risks (NPA, construction delays, performance drops)"),
        ("Decision Support", "Provide actionable insights for portfolio managers and lenders"),
        ("Compliance", "Streamline regulatory reporting and covenant tracking"),
    ]
    for title, desc in objectives:
        doc.add_paragraph(f"{title}: {desc}", style='List Bullet')
    
    # Stakeholder Analysis
    doc.add_heading("3. Stakeholder Analysis", level=1)
    table = doc.add_table(rows=5, cols=4)
    table.style = 'Light Grid Accent 1'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Stakeholder'
    hdr_cells[1].text = 'Role'
    hdr_cells[2].text = 'Key Interests'
    hdr_cells[3].text = 'Influence'
    
    stakeholders = [
        ("Portfolio Manager", "System Owner", "Real-time KPI visibility, alerting", "High"),
        ("Credit Analyst", "End User", "Anomaly insights, trend analysis", "High"),
        ("Compliance Officer", "Regulator", "Audit trails, automated reports", "Medium"),
        ("IT Operations", "Support", "System uptime, scalability", "Medium"),
    ]
    for name, role, interests, influence in stakeholders:
        row = table.add_row()
        row.cells[0].text = name
        row.cells[1].text = role
        row.cells[2].text = interests
        row.cells[3].text = influence
    
    doc.add_page_break()
    
    # AS-IS Analysis
    doc.add_heading("4. Current State (AS-IS) Analysis", level=1)
    doc.add_heading("Challenges", level=2)
    challenges = [
        "Manual portfolio review across multiple spreadsheets",
        "Delayed anomaly detection (weekly vs. real-time)",
        "No unified alerting mechanism across asset classes",
        "High operational effort for compliance reporting",
    ]
    for challenge in challenges:
        doc.add_paragraph(challenge, style='List Bullet')
    
    # TO-BE Analysis
    doc.add_heading("5. Proposed State (TO-BE) Analysis", level=1)
    doc.add_heading("Solution Architecture", level=2)
    doc.add_paragraph(
        "Three-layer anomaly detection:\n"
        "• Statistical (Z-Score): Flag KPIs deviating >2σ\n"
        "• ML (Isolation Forest): Identify multivariate outliers\n"
        "• Rule Engine: Domain-specific business logic"
    )
    
    # Functional Requirements
    doc.add_heading("6. Functional Requirements", level=1)
    fr_list = [
        "FR-1: Real-time portfolio KPI dashboard (360° view)",
        "FR-2: Asset-class-specific monitoring (RE, Estate, Loans)",
        "FR-3: Unified anomaly alert center with severity ranking",
        "FR-4: Automated BRD/PRD document generation",
        "FR-5: Sprint backlog & Kanban board integration",
        "FR-6: Export functionality (CSV, DOCX, PDF)",
    ]
    for fr in fr_list:
        doc.add_paragraph(fr, style='List Bullet')
    
    # Non-Functional Requirements
    doc.add_heading("7. Non-Functional Requirements", level=1)
    nfr_list = [
        "Performance: <2s page load time, <100ms API response",
        "Availability: 99.5% uptime SLA",
        "Scalability: Handle 10,000+ assets, real-time processing",
        "Security: Role-based access, data encryption at rest/transit",
        "Compliance: GDPR, SOX, audit trail logging",
    ]
    for nfr in nfr_list:
        doc.add_paragraph(nfr, style='List Bullet')
    
    doc.add_page_break()
    
    # User Stories
    doc.add_heading("8. User Stories & Epics", level=1)
    doc.add_heading("Epic: Portfolio Dashboard", level=2)
    doc.add_paragraph(
        "As a lender, I want a 360° portfolio view so I can assess risk at a glance.\n"
        "As an analyst, I want KPI cards per asset so I can track performance daily.\n"
        "As an asset owner, I want trend charts for IRR so I can compare periods."
    )
    
    # Risk Register
    doc.add_heading("9. Risk Register", level=1)
    table = doc.add_table(rows=4, cols=5)
    table.style = 'Light Grid Accent 1'
    hdr = table.rows[0].cells
    hdr[0].text = 'Risk ID'
    hdr[1].text = 'Description'
    hdr[2].text = 'Impact'
    hdr[3].text = 'Mitigation'
    hdr[4].text = 'Owner'
    
    risks = [
        ("R1", "Data quality issues in source systems", "High", "Implement validation rules", "Data Team"),
        ("R2", "Model degradation over time", "Medium", "Monthly model retraining", "ML Team"),
        ("R3", "Integration failures with legacy systems", "High", "Robust API layer + retry logic", "Arch"),
    ]
    for rid, desc, impact, mitigation, owner in risks:
        row = table.add_row()
        row.cells[0].text = rid
        row.cells[1].text = desc
        row.cells[2].text = impact
        row.cells[3].text = mitigation
        row.cells[4].text = owner
    
    doc.add_page_break()
    
    # Sign-off
    doc.add_heading("10. Approval & Sign-off", level=1)
    doc.add_paragraph("Product Owner: _________________ Date: _____")
    doc.add_paragraph("Business Lead: _________________ Date: _____")
    doc.add_paragraph("Technical Lead: ________________ Date: _____")
    
    # Save
    filepath = os.path.join(output_dir, f"BRD_{project_name.replace(' ', '_')}.docx")
    doc.save(filepath)
    return filepath


def generate_prd(project_name="TruBoard Portfolio Intelligence", output_dir="outputs"):
    """Generate a structured Product Requirements Document (PRD) as DOCX"""
    os.makedirs(output_dir, exist_ok=True)
    
    doc = Document()
    
    # Title
    title = doc.add_heading(project_name, level=0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    subtitle = doc.add_paragraph("Product Requirements Document (PRD)")
    subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    subtitle.runs[0].font.size = Pt(14)
    
    doc.add_paragraph(f"Version: 1.0\nDate: {datetime.now().strftime('%Y-%m-%d')}")
    doc.add_page_break()
    
    # Table of Contents
    doc.add_heading("Table of Contents", level=1)
    toc = [
        "1. Vision & Goals",
        "2. User Personas",
        "3. Feature Prioritization (MoSCoW)",
        "4. User Flows & Logic",
        "5. API Specifications",
        "6. Data Model",
        "7. Edge Cases & Error Handling",
        "8. Acceptance Criteria",
        "9. Sprint Plan",
        "10. Success Metrics"
    ]
    for item in toc:
        doc.add_paragraph(item, style='List Bullet')
    doc.add_page_break()
    
    # Vision & Goals
    doc.add_heading("1. Vision & Goals", level=1)
    doc.add_paragraph(
        "Vision: Empower portfolio managers with AI-driven, real-time anomaly detection and compliance automation "
        "across multi-asset portfolios."
    )
    doc.add_heading("Goals (OKRs)", level=2)
    doc.add_paragraph(
        "• O1: Reduce manual KPI review effort by 80%\n"
        "  ├─ KR1.1: Deploy automated anomaly detection (Month 1)\n"
        "  ├─ KR1.2: Achieve 95% detection accuracy (Month 3)\n\n"
        "• O2: Improve portfolio visibility to real-time\n"
        "  ├─ KR2.1: <2s dashboard load time (Month 2)\n"
        "  └─ KR2.2: 99.5% uptime SLA (Ongoing)"
    )
    
    # User Personas
    doc.add_heading("2. User Personas", level=1)
    personas = [
        ("Rahul, Portfolio Manager", "Age: 35 | 10 yrs experience | Manages $500M AUM | Tech-savvy"),
        ("Priya, Credit Analyst", "Age: 28 | 5 yrs experience | Performs daily KPI reviews | Excel expert"),
        ("Arun, Compliance Officer", "Age: 42 | 15 yrs experience | Ensures regulatory compliance | Detail-oriented"),
    ]
    for name, bio in personas:
        doc.add_heading(name, level=2)
        doc.add_paragraph(bio)
    
    doc.add_page_break()
    
    # MoSCoW Prioritization
    doc.add_heading("3. Feature Prioritization (MoSCoW)", level=1)
    
    moscow = {
        "MUST": ["Portfolio dashboard (360° KPI view)", "Anomaly detection engine", "BRD/PRD generator"],
        "SHOULD": ["Export to Excel/PDF", "Custom KPI filters", "Historical trend analysis"],
        "COULD": ["Mobile app", "Slack integration", "Predictive modeling"],
        "WON'T": ["Blockchain integration", "Real-time video streaming", "Legacy system migration"],
    }
    
    for category, features in moscow.items():
        doc.add_heading(category, level=2)
        for feature in features:
            doc.add_paragraph(feature, style='List Bullet')
    
    # User Flows
    doc.add_heading("4. User Flows & Logic", level=1)
    doc.add_heading("Flow: Portfolio Overview Access", level=2)
    doc.add_paragraph(
        "1. User logs in → Dashboard loads cached data\n"
        "2. KPI aggregation computed (real-time for critical alerts)\n"
        "3. Anomaly engine runs async; updates within 30s\n"
        "4. Charts render from Plotly cached state\n"
        "5. Alerts sorted by severity; user filters applied"
    )
    
    # API Specs
    doc.add_heading("5. API Specifications", level=1)
    doc.add_heading("GET /api/v1/portfolio/kpis", level=2)
    doc.add_paragraph(
        "Description: Fetch current portfolio KPIs\n"
        "Response: { total_aum_cr, anomalies_count, npa_pct, avg_irr, ... }\n"
        "Rate Limit: 100 req/min\n"
        "Cache: 30s"
    )
    
    # Data Model
    doc.add_heading("6. Data Model", level=1)
    doc.add_heading("Asset (Base)", level=2)
    doc.add_paragraph(
        "asset_id, asset_type, project_name, state, status, irr_percent, severity, is_anomaly, alert_message"
    )
    
    # Edge Cases
    doc.add_heading("7. Edge Cases & Error Handling", level=1)
    edge_cases = [
        "Missing KPI data → Use median imputation, flag as 'Data Quality Issue'",
        "System downtime → Return cached data with 'Last updated XX mins ago' message",
        "API timeout → Retry with exponential backoff (3 attempts, 1/2/4s delays)",
    ]
    for case in edge_cases:
        doc.add_paragraph(case, style='List Bullet')
    
    doc.add_page_break()
    
    # Acceptance Criteria
    doc.add_heading("8. Acceptance Criteria", level=1)
    doc.add_heading("User Story: Portfolio Dashboard Access", level=2)
    doc.add_paragraph(
        "✓ Dashboard loads in <2s on 4G connection\n"
        "✓ All KPI cards display real-time data (refreshed every 30s)\n"
        "✓ Anomalies are ranked by severity (Critical → Low)\n"
        "✓ User can filter by asset class, state, severity\n"
        "✓ Mobile view is responsive (tested on iOS 15+, Android 12+)"
    )
    
    # Sprint Plan
    doc.add_heading("9. Sprint Plan", level=1)
    sprints = [
        ("Sprint 1", "Backend setup, data pipeline, core API", "8 story points"),
        ("Sprint 2", "Dashboard UI, KPI cards, filtering", "13 story points"),
        ("Sprint 3", "Anomaly engine, alerting, BRD/PRD generator", "21 story points"),
        ("Sprint 4", "Testing, deployment, documentation", "13 story points"),
    ]
    for sprint, work, points in sprints:
        doc.add_paragraph(f"{sprint}: {work} ({points})", style='List Bullet')
    
    # Success Metrics
    doc.add_heading("10. Success Metrics", level=1)
    metrics = [
        "Dashboard adoption: >80% of portfolio managers use weekly",
        "Anomaly detection accuracy: >95% precision on validation set",
        "System uptime: 99.5%",
        "Page load time: <2s p95",
        "User satisfaction: >4.5/5 NPS score",
    ]
    for metric in metrics:
        doc.add_paragraph(metric, style='List Bullet')
    
    # Save
    filepath = os.path.join(output_dir, f"PRD_{project_name.replace(' ', '_')}.docx")
    doc.save(filepath)
    return filepath


if __name__ == "__main__":
    brd_path = generate_brd()
    prd_path = generate_prd()
    print(f"✅ BRD generated: {brd_path}")
    print(f"✅ PRD generated: {prd_path}")

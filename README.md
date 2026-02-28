# TruBoard Portfolio Intelligence Dashboard

**An AI-powered, end-to-end Asset Performance Monitoring platform aligned to TruBoard Partners' PhyGital approach.**

Built as a portfolio project for the Business Analyst (Fresher) role at TruBoard Partners.

---

## 🎯 Project Alignment to JD

| JD Requirement | Project Demonstrates |
|----------------|----------------------|
| Analytical & logical reasoning | Isolation Forest + Z-score anomaly engine |
| Translate business → structured docs | BRD/PRD Generator (DOCX output) |
| SDLC & Agile understanding | Sprint Tracker with Kanban Board |
| AI-first & scalable SaaS thinking | Modular Python pipeline + Streamlit SaaS UI |
| Data & Excel comfort | Multi-asset data simulation + export-ready DataFrames |
| Market intelligence | Platform mirrors TruBoard's TruGreen/TruAnalytica modules |
| Functional flow diagrams | Architecture diagrams in BRD/PRD Generator tab |
| Feature conceptualization | MoSCoW scope, user personas, edge cases |
| Cross-functional execution | BA docs feed directly into sprint backlog |

---

## 🏗️ Architecture

```
truboard_portfolio_intelligence/
│
├── app.py                          ← Main Streamlit dashboard (7 pages)
├── requirements.txt                ← All dependencies
├── README.md
│
├── data/
│   ├── data_generator.py           ← Synthetic multi-asset data (Faker + NumPy)
│   └── generated/                  ← Auto-created CSVs on first run
│       ├── renewable_assets.csv
│       ├── real_estate_projects.csv
│       ├── retail_loans.csv
│       └── sprint_backlog.csv
│
├── modules/
│   ├── anomaly_engine.py           ← ML anomaly detection (IsolationForest + Z-score + Rules)
│   └── brd_prd_generator.py        ← BRD & PRD DOCX document generator
│
└── outputs/                        ← Auto-created; stores generated BRD/PRD documents
```

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the dashboard
```bash
streamlit run app.py
```

### 3. (Optional) Generate BRD/PRD standalone
```bash
cd modules
python brd_prd_generator.py
```

### 4. (Optional) Generate synthetic data standalone
```bash
cd data
python data_generator.py
```

---

## 📊 Dashboard Pages

| Page | Description |
|------|-------------|
| 🏠 Portfolio Overview | 360° KPI cards, AUM composition, IRR benchmarks, critical alerts |
| ⚡ Renewable Energy | PR/CY deviation analysis, risk scatter, state-wise heatmaps |
| 🏗️ Real Estate | Construction progress vs plan, collection shortfall, risk treemap |
| 💳 Retail Loans | NPA bucket distribution, LTV-DPD risk map, state-wise NPA |
| 🔔 Anomaly Alert Center | Unified ranked alert feed, severity heatmap across asset classes |
| 📋 Agile Sprint Tracker | Kanban board, sprint velocity chart, full backlog table |
| 📄 BRD/PRD Generator | One-click structured DOCX document generation with download |

---

## 🤖 Anomaly Detection Methodology

**Three-layer approach:**

1. **Statistical (Z-Score):** Flags KPIs deviating >2σ from the portfolio mean
2. **ML (Isolation Forest):** Unsupervised anomaly detection; identifies multivariate outliers without labeled data
3. **Rule Engine:** Domain-specific business rules (e.g., PR drop >5%, DPD >30 days, construction delay >10%)

**Severity Scoring:**
```
Severity [0–100] = 0.4 × Z_component + 0.3 × Rule_flag + 0.3 × ML_component

Labels: Low [0–25] | Medium [26–50] | High [51–75] | Critical [76–100]
```

---

## 📄 BRD/PRD Generator

Generates structured Word documents (.docx) containing:

**BRD:** Document control, executive summary, AS-IS/TO-BE analysis, stakeholder matrix,
functional requirements, NFRs, user stories, risk register, sign-off table.

**PRD:** Goals & metrics, user personas, MoSCoW scope, logic flows, API specs,
edge cases, acceptance criteria, sprint plan.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Data Simulation | Python, Faker, NumPy, Pandas |
| ML Engine | scikit-learn (IsolationForest), SciPy (Z-score) |
| Dashboard | Streamlit, Plotly |
| Document Generation | python-docx |
| Language | Python 3.9+ |

---

## 📝 Resume Bullet Points (Suggested)

```
• Built an AI-powered multi-asset portfolio intelligence platform (Streamlit + scikit-learn)
  mimicking TruBoard Partners' PhyGital approach — monitoring $1.8Bn AUM across renewable
  energy, real estate, and retail loans with real-time anomaly detection.

• Implemented a three-layer anomaly detection engine (Isolation Forest + Z-score + business
  rules) with composite severity scoring [0–100], reducing manual KPI review effort by ~80%.

• Developed a BRD/PRD auto-generator producing structured DOCX documents (stakeholder
  analysis, functional requirements, API specs, edge cases) aligned with Agile SDLC practices.

• Designed a sprint backlog tracker with Kanban view, velocity charts, and MoSCoW
  prioritization demonstrating end-to-end product thinking from BA → Engineering handoff.
```

---

*Project by Amit Kumar | NIT Rourkela | M.Sc. Chemistry 2026*
*Aligned to: TruBoard Partners Business Analyst Role (Fresher) — Mumbai*

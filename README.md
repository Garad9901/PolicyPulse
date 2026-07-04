# 📊 PolicyPulse

> **AI-Driven Analytics for India's Rural Employment Guarantee Transition**
> Historical impact analysis, transition risk prediction, and NLP sentiment mining — tracking MGNREGA's decade-long legacy and its live 2026 transition into VB-G RAM G.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40-red)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue)](docker-compose.yml)

---

## 🗺️ Coverage

**All India:** 36 States & Union Territories · 700+ Districts · 10 Fiscal Years (2014–15 to 2024–25)

**Data Sources:** nrega.nic.in MIS · data.gov.in · Union Budget Documents · IMD Rainfall · News Corpus

---

## 🏗️ Architecture

```
[Govt Data: nrega.nic.in, data.gov.in, Budget Docs]    [News, Parliament Q&A, Public Comments]
                    ↓                                                    ↓
            [ETL Pipelines: clean · join · version]            [NLP Corpus Builder]
                    ↓                                                    ↓
    ┌───────────────┴───────────────┐                    ┌───────────────┘
    ↓                               ↓                    ↓
[Layer 1: Historical          [Layer 2: Transition   [Layer 3: NLP Sentiment
 Impact Analytics]             Risk Model]            & Topic Mining]
    ↓                               ↓                    ↓
    └───────────────┬───────────────┘                    │
                    ↓                                    │
            [FastAPI Backend]  ←─────────────────────────┘
                    ↓
        [Streamlit Dashboard]
                    ↓
        [Policymaker / Citizen View]
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15 (optional — SQLite works out of the box)
- Docker Desktop ≥ 24 (optional)

### 1. Clone & Configure
```bash
git clone https://github.com/yourorg/PolicyPulse.git
cd PolicyPulse
cp .env.example .env
# Edit .env with your API keys and DB credentials
```

### 2. Install Dependencies
```bash
make setup
# OR
pip install -r requirements.txt
```

### 3. Run ETL & Train Models
```bash
make etl        # Run data pipelines
make train      # Train transition risk model
```

### 4. Launch Dashboard
```bash
make dashboard
# OR
streamlit run dashboard/app.py
```

### 5. Start API Server
```bash
make api
# OR
uvicorn backend.main:app --reload
```

### 6. Access Services
| Service | URL |
|---------|-----|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Docs | http://localhost:8000/docs |
| pgAdmin | http://localhost:5050 |

---

## 📦 Modules

### Layer 1 — Historical Impact Analytics
- **Panel Analysis:** District-year regression on person-days, wages, assets, fund utilization
- **Efficiency Scoring:** Assets-per-crore ranking by state/district
- **Rainfall Correlation:** Employment demand vs IMD drought classification
- **Participation Trends:** SC/ST and women's share over the decade

### Layer 2 — Transition Risk Model
- **Feature Engineering:** Historical demand vs normative allocation delta, utilization rates, state capacity
- **Classifier:** LightGBM gradient-boosted model (Low/Medium/High risk)
- **Explainability:** SHAP values for every district prediction
- **Validation:** Out-of-sample F1, sanity-checked against known struggling districts

### Layer 3 — NLP Sentiment & Topic Mining
- **Corpus:** English-language news coverage + parliamentary Q&A on the transition
- **Topic Modeling:** LDA with 5 core topics (wage delays, fund adequacy, tech friction, policy debate, worker rights)
- **Sentiment Scoring:** Transformer-based (positive/negative/neutral) with weekly time series
- **Summarization:** LLM-based key concern extraction

---

## 🔬 Research Questions

1. Did districts with higher fund-utilization rates produce more completed assets per crore spent?
2. Is district-level MGNREGA employment demand measurably correlated with rainfall deficit?
3. Under the new normative formula, which states will be under-funded relative to historical demand?
4. Does public sentiment differ between states further along in VB-G RAM G migration?
5. What concerns dominate public commentary, and how does the mix shift over the rollout?

---

## 📊 Key Metrics

| Metric | Value |
|--------|-------|
| Total MGNREGA Disbursement (2014–2025) | ₹7.81 lakh crore |
| Rural Assets Created | ~8 crore |
| VB-G RAM G Employment Guarantee | 125 days (up from 100) |
| FY2026–27 VB-G RAM G Allocation | ~₹95,700 crore |
| Legacy MGNREGA Clearance | ₹30,000 crore |

---

## 🧪 Running Tests
```bash
make test
# OR
pytest tests/ -v --cov=ml --cov=etl --cov=backend --cov-report=html
```

---

## 📁 Project Structure
```
PolicyPulse/
├── backend/          # FastAPI REST API
├── ml/               # ML/Analytics models (3 layers)
├── etl/              # Data ingestion & cleaning pipelines
├── dashboard/        # Streamlit interactive dashboard
├── notebooks/        # Jupyter analysis notebooks
├── data/             # Raw, processed, and external datasets
├── docs/             # Policy brief, methodology, data dictionary
└── tests/            # pytest test suite
```

---

## 📄 Deliverables

- ✅ Cleaned, version-controlled district-by-year panel dataset
- ✅ Jupyter notebooks with historical impact analysis
- ✅ Trained transition-risk model with SHAP explanations
- ✅ NLP pipeline producing sentiment/topic time series
- ✅ Interactive 5-page Streamlit dashboard
- ✅ Policy brief for policymakers

---

## ⚠️ Caveats

- All findings are framed as **associative**, not causal, unless a causal-inference method is explicitly used
- Government MIS data has known inconsistencies — validation checks and anomaly documentation are built in
- NLP layer is scoped to English-language national coverage; regional-language analysis is a stretch goal
- The project maintains descriptive, metrics-driven framing — no editorial position on the transition

---

## 📄 License
MIT License © 2025 PolicyPulse

# PolicyPulse — System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                                  │
│  nrega.nic.in MIS  │  data.gov.in  │  Budget Docs  │  IMD Rainfall │
│  News / Parliament Q&A  │  Public Commentary                        │
└──────────────┬──────────────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        ETL LAYER (etl/)                               │
│  ingest_mgnrega.py  │  ingest_budget.py  │  ingest_rainfall.py      │
│  ingest_news.py     │  clean.py          │  join.py                  │
│                                                                       │
│  Output: data/processed/ (panel_dataset.csv, etc.)                    │
└──────────────┬──────────────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                      ML / ANALYTICS LAYER (ml/)                       │
│                                                                       │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────────┐      │
│  │   Layer 1     │  │    Layer 2        │  │     Layer 3         │    │
│  │  Historical   │  │  Transition Risk  │  │  NLP Sentiment      │    │
│  │  Impact       │  │  Model            │  │  & Topic Mining     │    │
│  │              │  │                   │  │                     │     │
│  │ Panel        │  │ Feature           │  │ Corpus Builder      │    │
│  │ Analysis     │  │ Engineering       │  │ Topic Modeling       │    │
│  │ Efficiency   │  │ LightGBM          │  │ Sentiment Scoring    │    │
│  │ Scorer       │  │ Classifier        │  │ Summarizer           │    │
│  │ Rainfall     │  │ SHAP              │  │                     │     │
│  │ Correlation  │  │ Explainability    │  │                     │     │
│  └──────────────┘  └──────────────────┘  └────────────────────┘      │
└──────────────┬──────────────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                      API LAYER (backend/)                             │
│  FastAPI REST API                                                     │
│                                                                       │
│  /api/v1/historical/*   │  /api/v1/transition/*   │  /api/v1/sentiment/*│
│  /api/v1/dashboard/*                                                  │
└──────────────┬──────────────────────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER (dashboard/)                    │
│  Streamlit Multi-Page Dashboard                                       │
│                                                                       │
│  1_Overview  │  2_Historical  │  3_Transition  │  4_Sentiment  │  5_Brief│
│                                                                       │
│  Components: Sidebar, Metric Cards, Charts (Plotly), India Map        │
│  Theme: Dark mode, glassmorphism, HSL palette, micro-animations       │
└──────────────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Ingestion**: ETL pipelines pull data from sources (or generate synthetic data for the portfolio build)
2. **Cleaning**: Validation rules, outlier detection, anomaly documentation (not silent dropping)
3. **Assembly**: Panel dataset joined on (district × fiscal_year) key
4. **Analytics**: Three independent ML/analytics layers process the panel + auxiliary data
5. **API**: FastAPI serves computed results as JSON endpoints
6. **Dashboard**: Streamlit reads from processed data files (with API as optional backend)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Data Engineering | pandas, NumPy, SQLAlchemy |
| API | FastAPI, Pydantic, uvicorn |
| ML / Statistics | scikit-learn, LightGBM, statsmodels, SciPy, SHAP |
| NLP | Rule-based (zero-dep default), transformers (optional) |
| Dashboard | Streamlit, Plotly |
| Database | SQLite (default), PostgreSQL (production) |
| Containerization | Docker, Docker Compose |
| Testing | pytest, pytest-cov |

## Key Design Decisions

1. **Synthetic data first**: Ships with realistic synthetic data for immediate runnability. ETL pipelines designed for real data swap-in.
2. **Zero-dependency NLP**: Rule-based sentiment/topic as default. Transformer models optional, avoiding heavy dependency chain for demo.
3. **CSV-based data layer**: Processed CSVs as the data interchange format between ETL, ML, and Dashboard. Simpler than a full DB for a portfolio project.
4. **Cached data loading**: `@lru_cache` on data loading functions for dashboard performance.
5. **Causation guardrails**: All correlation findings explicitly framed as associative throughout the codebase and documentation.

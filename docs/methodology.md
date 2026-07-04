# PolicyPulse — Methodology

## Overview

PolicyPulse uses three analytical layers to evaluate MGNREGA performance and track the VB-G RAM G transition. This document describes the statistical methods, ML approach, NLP pipeline, and known limitations.

---

## Layer 1: Historical Impact Analytics

### Panel Analysis
- **Unit of observation**: District × Fiscal Year
- **Time span**: FY 2014-15 to FY 2024-25 (11 years)
- **Method**: Descriptive statistics, trend decomposition, and bivariate correlation

### Efficiency Scoring
- **Multi-dimensional composite index** combining:
  - Assets per crore spent (30% weight)
  - Fund utilization rate (25%)
  - Person-days per household (25%)
  - Payment timeliness (20%)
- Each dimension normalized to 0–100 scale before weighted combination
- Districts classified into quartiles (Q1-Low to Q4-High)

### Rainfall Correlation
- **Hypothesis**: MGNREGA functions as an informal drought safety net
- **Tests**: Pearson correlation, Spearman rank correlation, one-way ANOVA by drought category
- **Regression**: OLS bivariate (persondays ~ rainfall_departure)
- **Critical caveat**: All findings are **associative, not causal**. Correlation between rainfall deficit and employment demand does not establish that MGNREGA causes drought relief.

---

## Layer 2: Transition Risk Model

### Feature Engineering
19 features derived from 5-year recent history (2020-21 to 2024-25):
- Historical demand metrics (mean, std, max of person-days)
- Normative allocation estimate (formula-based using population proxy and performance weighting)
- Funding delta: (normative − historical_draw) / historical_draw × 100
- State capacity score: composite of utilization, timeliness, consistency
- Demographic participation shares (women, SC, ST)
- Drought exposure and rainfall volatility

### Model
- **Algorithm**: LightGBM (gradient-boosted decision tree classifier)
- **Fallback**: sklearn GradientBoostingClassifier (if LightGBM unavailable)
- **Target**: 3-class: Low / Medium / High transition risk
- **Validation**: 5-fold stratified cross-validation, F1 (weighted) as primary metric
- **Explainability**: SHAP values for per-prediction feature attribution

### Risk Label Generation
Risk labels are generated from a weighted scoring function:
- Funding delta magnitude (40%)
- State capacity score inversion (25%)
- Demand volatility (20%)
- Payment delay severity (15%)

Thresholds: [0, 0.33) = Low, [0.33, 0.66) = Medium, [0.66, 1.0] = High

### Sanity Checks
Predictions are validated against known ground truth:
- Bihar, Jharkhand, UP (historically slow adapters) should show elevated High risk
- Kerala, Tamil Nadu (high-capacity states) should show more Low risk
- High-utilization districts should correlate with Low risk

---

## Layer 3: NLP Sentiment & Topic Mining

### Corpus
- ~500–700 English-language news articles covering the transition
- Sources: major national publications (The Hindu, Indian Express, NDTV, etc.)
- Date range: June 2025 to June 2026

### Topic Classification
- **Method**: Keyword-based supervised classification (5 topics)
- **Topics**: wage_delays, fund_adequacy, tech_friction, policy_debate, worker_rights
- Each article scored against domain-specific keyword lists, normalized to topic probability distribution
- Primary topic = highest scoring topic

### Sentiment Scoring
- **Primary method**: Rule-based keyword scoring (zero-dependency, deterministic)
  - Positive/negative keyword lists with polarity weights
  - Score normalized to [-1.0, +1.0]
  - Thresholds: >0.15 = positive, <-0.15 = negative, else neutral
- **Alternative**: Transformer-based (distilbert-base-uncased-finetuned-sst-2-english) available as fallback

### Aggregation
- Weekly sentiment time series (mean score per week)
- Topic distribution over time (stacked area)
- Cross-tabulation: topic × sentiment

---

## Known Limitations

1. **Synthetic data**: This portfolio version uses synthetically generated data calibrated to reported statistics. Results should be interpreted as demonstrating the methodology, not as actual policy findings.

2. **Self-reported MIS data**: Real MGNREGA MIS data has known inconsistencies (inflated completion rates, delayed reporting). The cleaning pipeline documents anomalies but cannot independently verify accuracy.

3. **English-only NLP**: The sentiment analysis covers only English-language national media. Regional-language coverage (Hindi, Tamil, Bengali, etc.) may present different sentiment patterns and is recommended as a stretch extension.

4. **Normative formula proxy**: The actual VB-G RAM G allocation formula is not fully public. Our normative estimate is a proxy based on population share and performance weighting.

5. **Causal inference**: No causal-inference methods (DiD, RDD, IV) are applied in this version. All findings are correlational. The difference-in-differences analysis around the funding formula change is listed as a stretch goal.

---

## Statistical Reporting Standards

- Effect sizes reported alongside p-values (not just significance stars)
- Confidence intervals included where applicable
- Multiple testing corrections noted when relevant
- "Statistically significant" used only for p < 0.05 with appropriate disclaimers

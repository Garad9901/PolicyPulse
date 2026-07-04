# PolicyPulse — Data Dictionary

## Panel Dataset (`panel_dataset.csv`)

The core analytical dataset. Each row represents one **district × fiscal year** observation.

### Identifiers

| Column | Type | Description |
|--------|------|-------------|
| `state_code` | str | 2-letter state/UT code (e.g., "RJ", "WB") |
| `state_name` | str | Full state name |
| `district_name` | str | District name |
| `fiscal_year` | str | Fiscal year in "YYYY-YY" format (e.g., "2014-15") |
| `region` | str | Geographic region: North, South, East, West, Central, NE |
| `is_ut` | bool | True if Union Territory |

### Employment Metrics

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `persondays_generated` | float | Lakhs | Total person-days of employment generated |
| `households_provided_work` | int | Count | Number of households that received work |
| `individuals_provided_work` | int | Count | Number of individuals who worked |
| `avg_days_per_household` | float | Days | Average days of employment per household (capped at 100 for MGNREGA) |

### Financial Metrics

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `total_wages_paid` | float | ₹ Crore | Total wages disbursed |
| `avg_wage_per_day` | float | ₹ | Average daily wage rate |
| `total_funds_available` | float | ₹ Crore | Total funds available (centre + state) |
| `total_expenditure` | float | ₹ Crore | Total expenditure incurred |
| `fund_utilization_pct` | float | % | Expenditure as % of available funds |

### Participation

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `sc_persondays_pct` | float | % | Scheduled Caste share of total person-days |
| `st_persondays_pct` | float | % | Scheduled Tribe share of total person-days |
| `women_persondays_pct` | float | % | Women's share of total person-days |

### Assets

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `total_works_completed` | int | Count | Number of works/assets completed |
| `works_in_progress` | int | Count | Number of works still in progress |

### Payment

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `avg_payment_delay_days` | float | Days | Average delay in wage payment from muster roll closure |

### Rainfall (Joined)

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `annual_rainfall_mm` | float | mm | Total annual rainfall |
| `normal_rainfall_mm` | float | mm | Long-period average (normal) rainfall |
| `departure_pct` | float | % | Departure from normal (-ve = deficit) |
| `drought_category` | str | Category | IMD classification: Severe Drought, Deficient, Normal, Excess |

### Derived Metrics

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `assets_per_crore` | float | Count/₹Cr | Works completed per crore spent |
| `efficiency_quartile` | str | Category | Q1-Low to Q4-High based on assets_per_crore |

---

## Budget Allocations (`budget_data_clean.csv`)

National-level budget allocation data by fiscal year and scheme.

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `fiscal_year` | str | | Fiscal year |
| `scheme` | str | | "MGNREGA" or "VB-G RAM G" |
| `budget_estimate` | float | ₹ Crore | Budget Estimate (BE) |
| `revised_estimate` | float | ₹ Crore | Revised Estimate (RE) |
| `actual_expenditure` | float | ₹ Crore | Actual expenditure (where available) |
| `centre_share` | float | ₹ Crore | Central government share |
| `state_share` | float | ₹ Crore | State government share |
| `wage_component_pct` | float | % | Wage component as % of total |
| `material_component_pct` | float | % | Material component as % of total |

---

## Transition Status (`transition_status.csv`)

State-level VB-G RAM G migration progress. Monthly snapshots.

| Column | Type | Description |
|--------|------|-------------|
| `state_code` | str | State code |
| `report_date` | date | Snapshot date |
| `migration_phase` | str | Not Started / In Progress / Completed |
| `workers_migrated_pct` | float | % of workers migrated to VB-G RAM G |
| `job_cards_migrated_pct` | float | % of job cards migrated |
| `muster_rolls_migrated_pct` | float | % of muster rolls migrated |
| `biometric_infra_ready` | bool | Biometric attendance infrastructure deployed |
| `mobile_app_deployed` | bool | VB-G RAM G mobile app available |
| `satellite_mapping_active` | bool | Satellite-based asset mapping active |
| `reported_issues` | str | Semicolon-separated list of reported issues |

---

## News Corpus (`news_corpus_clean.csv`)

English-language news articles about the MGNREGA → VB-G RAM G transition.

| Column | Type | Description |
|--------|------|-------------|
| `title` | str | Article headline |
| `source` | str | Publication name |
| `published_date` | date | Publication date |
| `content` | str | Article text |
| `primary_topic` | str | Assigned topic: wage_delays, fund_adequacy, tech_friction, policy_debate, worker_rights |
| `sentiment_score` | float | -1.0 (negative) to +1.0 (positive) |
| `sentiment_label` | str | positive / negative / neutral |

---

## Data Sources & Caveats

- **Synthetic data**: All data in this portfolio project is synthetically generated, calibrated to publicly reported MGNREGA statistics
- **Real data sources** (for production): nrega.nic.in MIS, data.gov.in, indiabudget.gov.in, IMD
- **Portal migration**: During the VB-G RAM G transition, official portals may have intermittent data gaps — these are documented in `anomaly_log.csv`, not silently dropped
- **Rainfall departure**: Classified per IMD conventions (≤-40% = Severe Drought, ≤-20% = Deficient, ±20% = Normal, ≥20% = Excess)

-- ============================================================
-- PolicyPulse — Database Schema
-- ============================================================
-- District-year panel structure for MGNREGA / VB-G RAM G analytics
-- ============================================================

-- States & Union Territories
CREATE TABLE IF NOT EXISTS states (
    state_code      VARCHAR(4) PRIMARY KEY,
    state_name      VARCHAR(100) NOT NULL,
    region          VARCHAR(50),          -- North, South, East, West, NE, Central
    is_ut           BOOLEAN DEFAULT FALSE,
    population_2011 BIGINT,
    rural_pop_2011  BIGINT
);

-- Districts
CREATE TABLE IF NOT EXISTS districts (
    district_id     SERIAL PRIMARY KEY,
    district_name   VARCHAR(150) NOT NULL,
    state_code      VARCHAR(4) REFERENCES states(state_code),
    latitude        DECIMAL(9,6),
    longitude       DECIMAL(9,6),
    area_sq_km      DECIMAL(10,2),
    rural_pop_2011  BIGINT,
    UNIQUE(district_name, state_code)
);

-- Employment Data (Core MGNREGA metrics by district-year)
CREATE TABLE IF NOT EXISTS employment_data (
    id              SERIAL PRIMARY KEY,
    district_id     INTEGER REFERENCES districts(district_id),
    fiscal_year     VARCHAR(10) NOT NULL,  -- e.g., '2014-15'
    
    -- Person-days & Employment
    persondays_generated    DECIMAL(15,2),  -- in lakhs
    households_provided_work INTEGER,
    individuals_provided_work INTEGER,
    avg_days_per_household  DECIMAL(6,2),
    
    -- Wages
    total_wages_paid        DECIMAL(15,2),  -- in crores
    avg_wage_per_day        DECIMAL(8,2),   -- in rupees
    
    -- Participation
    sc_persondays_pct       DECIMAL(5,2),   -- SC share %
    st_persondays_pct       DECIMAL(5,2),   -- ST share %
    women_persondays_pct    DECIMAL(5,2),   -- Women share %
    
    -- Assets
    total_works_completed   INTEGER,
    works_in_progress       INTEGER,
    
    -- Fund Utilization
    total_funds_available   DECIMAL(15,2),  -- in crores
    total_expenditure       DECIMAL(15,2),  -- in crores
    fund_utilization_pct    DECIMAL(5,2),   -- expenditure / available * 100
    
    -- Payment Timeliness
    avg_payment_delay_days  DECIMAL(6,2),
    
    UNIQUE(district_id, fiscal_year)
);

-- Budget Allocations (National level by year)
CREATE TABLE IF NOT EXISTS budget_allocations (
    id              SERIAL PRIMARY KEY,
    fiscal_year     VARCHAR(10) NOT NULL,
    scheme          VARCHAR(50) NOT NULL,   -- 'MGNREGA' or 'VB-G RAM G'
    
    -- Allocations (in crores)
    budget_estimate         DECIMAL(15,2),
    revised_estimate        DECIMAL(15,2),
    actual_expenditure      DECIMAL(15,2),
    
    -- Shares
    centre_share            DECIMAL(15,2),
    state_share             DECIMAL(15,2),
    
    -- Wage vs Material ratio
    wage_component_pct      DECIMAL(5,2),
    material_component_pct  DECIMAL(5,2),
    
    UNIQUE(fiscal_year, scheme)
);

-- Rainfall Data (District-year level)
CREATE TABLE IF NOT EXISTS rainfall_data (
    id              SERIAL PRIMARY KEY,
    district_id     INTEGER REFERENCES districts(district_id),
    fiscal_year     VARCHAR(10) NOT NULL,
    
    -- Annual rainfall
    annual_rainfall_mm      DECIMAL(8,2),
    normal_rainfall_mm      DECIMAL(8,2),   -- long-period average
    departure_pct           DECIMAL(6,2),   -- % departure from normal
    
    -- Drought classification
    drought_category        VARCHAR(20),     -- 'Normal', 'Deficient', 'Excess', 'Severe Drought'
    
    -- Monsoon (JJAS) specifics
    monsoon_rainfall_mm     DECIMAL(8,2),
    monsoon_departure_pct   DECIMAL(6,2),
    
    UNIQUE(district_id, fiscal_year)
);

-- News Corpus (for NLP layer)
CREATE TABLE IF NOT EXISTS news_corpus (
    id              SERIAL PRIMARY KEY,
    title           TEXT NOT NULL,
    source          VARCHAR(100),
    published_date  DATE,
    content         TEXT,
    url             TEXT,
    language        VARCHAR(10) DEFAULT 'en',
    
    -- NLP outputs
    sentiment_score DECIMAL(4,3),       -- -1.0 to 1.0
    sentiment_label VARCHAR(10),         -- positive, negative, neutral
    primary_topic   VARCHAR(50),
    topic_scores    JSONB,              -- {topic: score} mapping
    
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Transition Status (State-level VB-G RAM G migration)
CREATE TABLE IF NOT EXISTS transition_status (
    id              SERIAL PRIMARY KEY,
    state_code      VARCHAR(4) REFERENCES states(state_code),
    report_date     DATE NOT NULL,
    
    -- Migration metrics
    migration_phase         VARCHAR(30),    -- 'Not Started', 'In Progress', 'Completed'
    workers_migrated_pct    DECIMAL(5,2),
    job_cards_migrated_pct  DECIMAL(5,2),
    muster_rolls_migrated_pct DECIMAL(5,2),
    
    -- Readiness
    biometric_infra_ready   BOOLEAN DEFAULT FALSE,
    mobile_app_deployed     BOOLEAN DEFAULT FALSE,
    satellite_mapping_active BOOLEAN DEFAULT FALSE,
    
    -- Issues
    reported_issues         TEXT,
    
    UNIQUE(state_code, report_date)
);

-- Risk Predictions (Model output, district-level)
CREATE TABLE IF NOT EXISTS risk_predictions (
    id              SERIAL PRIMARY KEY,
    district_id     INTEGER REFERENCES districts(district_id),
    model_version   VARCHAR(20),
    prediction_date DATE DEFAULT CURRENT_DATE,
    
    -- Prediction
    risk_category   VARCHAR(10) NOT NULL,   -- 'Low', 'Medium', 'High'
    risk_score      DECIMAL(5,4),           -- 0.0 to 1.0
    
    -- Top features driving prediction
    top_features    JSONB,                  -- [{feature, importance, value}]
    
    -- Funding delta
    historical_avg_draw     DECIMAL(15,2),  -- crores
    normative_allocation    DECIMAL(15,2),  -- crores
    funding_delta_pct       DECIMAL(6,2),   -- % difference
    
    UNIQUE(district_id, model_version)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_employment_fiscal_year ON employment_data(fiscal_year);
CREATE INDEX IF NOT EXISTS idx_employment_district ON employment_data(district_id);
CREATE INDEX IF NOT EXISTS idx_rainfall_district_year ON rainfall_data(district_id, fiscal_year);
CREATE INDEX IF NOT EXISTS idx_news_date ON news_corpus(published_date);
CREATE INDEX IF NOT EXISTS idx_news_topic ON news_corpus(primary_topic);
CREATE INDEX IF NOT EXISTS idx_transition_state ON transition_status(state_code);
CREATE INDEX IF NOT EXISTS idx_risk_district ON risk_predictions(district_id);

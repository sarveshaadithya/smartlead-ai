-- SmartLead AI - PostgreSQL Database Schema (DDL)
-- Supports all 7 relational entities with constraints, foreign keys, and indexes.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'sales_rep',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    prospect_id VARCHAR(64) UNIQUE NOT NULL,
    lead_number INTEGER UNIQUE,
    full_name VARCHAR(140),
    email VARCHAR(255),
    phone VARCHAR(40),
    lead_origin VARCHAR(100) NOT NULL,
    lead_source VARCHAR(100),
    do_not_email VARCHAR(10) NOT NULL DEFAULT 'No',
    do_not_call VARCHAR(10) NOT NULL DEFAULT 'No',
    total_visits DOUBLE PRECISION CHECK (total_visits IS NULL OR total_visits >= 0),
    total_time_spent_on_website DOUBLE PRECISION CHECK (total_time_spent_on_website IS NULL OR total_time_spent_on_website >= 0),
    page_views_per_visit DOUBLE PRECISION,
    last_activity VARCHAR(120),
    country VARCHAR(100),
    specialization VARCHAR(120),
    how_heard VARCHAR(120),
    current_occupation VARCHAR(120),
    what_matters_most VARCHAR(140),
    city VARCHAR(100),
    lead_profile VARCHAR(100),
    free_copy_interview VARCHAR(10) NOT NULL DEFAULT 'No',
    converted INTEGER,
    conversion_probability DOUBLE PRECISION,
    lead_score INTEGER CHECK (lead_score IS NULL OR (lead_score >= 0 AND lead_score <= 100)),
    lead_category VARCHAR(32),
    follow_up_status VARCHAR(40) NOT NULL DEFAULT 'New',
    notes TEXT,
    data_source VARCHAR(32) NOT NULL DEFAULT 'historical_csv',
    assigned_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    version VARCHAR(64) UNIQUE NOT NULL,
    algorithm VARCHAR(80) NOT NULL,
    model_key VARCHAR(50) NOT NULL,
    accuracy DOUBLE PRECISION NOT NULL,
    precision_score DOUBLE PRECISION NOT NULL,
    recall_score DOUBLE PRECISION NOT NULL,
    f1_score DOUBLE PRECISION NOT NULL,
    roc_auc DOUBLE PRECISION NOT NULL,
    cv_roc_auc_mean DOUBLE PRECISION,
    training_rows INTEGER NOT NULL,
    feature_count INTEGER NOT NULL,
    metrics_json JSONB,
    artifact_path VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    model_version_id INTEGER REFERENCES model_versions(id) ON DELETE SET NULL,
    conversion_probability DOUBLE PRECISION NOT NULL,
    lead_score INTEGER NOT NULL CHECK (lead_score >= 0 AND lead_score <= 100),
    lead_category VARCHAR(32) NOT NULL,
    top_features_json JSONB,
    predicted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prediction_history (
    id SERIAL PRIMARY KEY,
    prediction_id INTEGER NOT NULL REFERENCES predictions(id) ON DELETE CASCADE,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    model_version_id INTEGER REFERENCES model_versions(id) ON DELETE SET NULL,
    conversion_probability DOUBLE PRECISION NOT NULL,
    lead_score INTEGER NOT NULL CHECK (lead_score >= 0 AND lead_score <= 100),
    lead_category VARCHAR(32) NOT NULL,
    input_snapshot_json JSONB,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(80) NOT NULL,
    details TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    report_name VARCHAR(140) NOT NULL,
    report_type VARCHAR(50) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    row_count INTEGER NOT NULL DEFAULT 0,
    generated_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(lead_score DESC);
CREATE INDEX IF NOT EXISTS idx_leads_category ON leads(lead_category);
CREATE INDEX IF NOT EXISTS idx_leads_source ON leads(lead_source);
CREATE INDEX IF NOT EXISTS idx_predictions_lead ON predictions(lead_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_lead ON activity_logs(lead_id);

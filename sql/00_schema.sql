-- SQLite schema for the synthetic insurance aggregator dataset.
-- Tables are loaded from data/cleaned/*.csv by python/build_database.py.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS claims;
DROP TABLE IF EXISTS renewals;
DROP TABLE IF EXISTS policies;
DROP TABLE IF EXISTS leads;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS agents;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    product_line TEXT NOT NULL,
    insurer_partner TEXT NOT NULL,
    typical_sum_insured_inr INTEGER NOT NULL
);

CREATE TABLE agents (
    agent_id TEXT PRIMARY KEY,
    agent_name TEXT NOT NULL,
    city TEXT NOT NULL,
    channel TEXT NOT NULL,
    hire_date TEXT NOT NULL,
    team TEXT NOT NULL
);

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    annual_income_inr INTEGER NOT NULL,
    occupation TEXT NOT NULL,
    smoker_flag INTEGER NOT NULL,
    marital_status TEXT NOT NULL,
    signup_date TEXT NOT NULL
);

CREATE TABLE leads (
    lead_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    lead_date TEXT NOT NULL,
    lead_source TEXT NOT NULL,
    product_id TEXT NOT NULL,
    city TEXT NOT NULL,
    quoted_premium_inr REAL NOT NULL,
    funnel_stage TEXT NOT NULL,
    drop_reason TEXT,
    converted_flag INTEGER NOT NULL,
    agent_id TEXT NOT NULL,
    days_to_convert REAL,
    policy_id TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id),
    FOREIGN KEY (agent_id) REFERENCES agents (agent_id)
);

CREATE TABLE policies (
    policy_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    lead_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    sum_insured_inr INTEGER NOT NULL,
    annual_premium_inr REAL NOT NULL,
    payment_mode TEXT NOT NULL,
    policy_status TEXT NOT NULL,
    city TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    FOREIGN KEY (agent_id) REFERENCES agents (agent_id),
    FOREIGN KEY (lead_id) REFERENCES leads (lead_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id)
);

CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    policy_id TEXT NOT NULL,
    claim_date TEXT NOT NULL,
    claim_type TEXT NOT NULL,
    claimed_amount_inr REAL NOT NULL,
    settled_amount_inr REAL NOT NULL,
    claim_status TEXT NOT NULL,
    reported_within_days INTEGER NOT NULL,
    settlement_days REAL,
    is_cashless INTEGER NOT NULL,
    FOREIGN KEY (policy_id) REFERENCES policies (policy_id)
);

CREATE TABLE renewals (
    renewal_id TEXT PRIMARY KEY,
    policy_id TEXT NOT NULL,
    due_date TEXT NOT NULL,
    previous_premium_inr REAL NOT NULL,
    offered_premium_inr REAL NOT NULL,
    premium_change_pct REAL NOT NULL,
    renewed_flag INTEGER NOT NULL,
    renewed_date TEXT,
    lapse_reason TEXT,
    outreach_channel TEXT NOT NULL,
    FOREIGN KEY (policy_id) REFERENCES policies (policy_id)
);

CREATE INDEX idx_leads_source ON leads (lead_source);
CREATE INDEX idx_leads_converted ON leads (converted_flag);
CREATE INDEX idx_policies_product ON policies (product_id);
CREATE INDEX idx_policies_city ON policies (city);
CREATE INDEX idx_policies_agent ON policies (agent_id);
CREATE INDEX idx_claims_policy ON claims (policy_id);
CREATE INDEX idx_renewals_policy ON renewals (policy_id);

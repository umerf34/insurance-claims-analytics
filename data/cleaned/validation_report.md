# Data cleaning and validation report

Source: synthetic raw extract in `data/raw/`.

## Cleaning actions

- Imputed 217 missing customer ages with median age 35.
- Removed 120 duplicate lead rows.
- Dropped 6 orphan claims with unknown policy_id.

## Validation checks

- PASS  agents.agent_id is unique and non-null (72 rows).
- PASS  customers.customer_id is unique and non-null (6,200 rows).
- PASS  products.product_id is unique and non-null (8 rows).
- PASS  leads.lead_id is unique and non-null (12,000 rows).
- PASS  policies.policy_id is unique and non-null (2,530 rows).
- PASS  claims.claim_id is unique and non-null (439 rows).
- PASS  renewals.renewal_id is unique and non-null (1,621 rows).
- PASS  leads.customer_id -> customers (12,000 rows).
- PASS  leads.product_id -> products (12,000 rows).
- PASS  leads.agent_id -> agents (12,000 rows).
- PASS  policies.customer_id -> customers (2,530 rows).
- PASS  policies.agent_id -> agents (2,530 rows).
- PASS  policies.product_id -> products (2,530 rows).
- PASS  policies.lead_id -> leads (2,530 rows).
- PASS  claims.policy_id -> policies (439 rows).
- PASS  renewals.policy_id -> policies (1,621 rows).
- PASS  2,530 converted leads have a matching policy.
- PASS  All policy premiums are positive.
- PASS  Settled claim amounts do not exceed claimed amounts.
- PASS  Customer ages are within 18-80.
- PASS  Lead source and gender values are fully mapped.

## Row counts after cleaning

| Table | Rows |
| --- | ---: |
| agents | 72 |
| customers | 6,200 |
| products | 8 |
| leads | 12,000 |
| policies | 2,530 |
| claims | 439 |
| renewals | 1,621 |

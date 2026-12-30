# Schema description

All tables below are **synthetic**. They describe a fictional Indian insurance aggregator book
(health, motor, and term life) covering 2023–2025. They are not Policybazaar or insurer records.

Currency is Indian rupees (INR). Dates are ISO `YYYY-MM-DD` after cleaning.

## Entity relationship

```
customers 1───* leads *───1 products
                 │
                 │ converted leads
                 ▼
agents 1───* policies *───1 products
                 │
                 ├──* claims
                 └──1 renewals   (only for policies whose first term ended by 2025-12-31)
```

## agents

| Column | Type | Description |
| --- | --- | --- |
| agent_id | TEXT | Primary key, e.g. `AGT001` |
| agent_name | TEXT | Synthetic agent name |
| city | TEXT | Agent home city |
| channel | TEXT | `Tele-sales`, `Field`, or `Partner Desk` |
| hire_date | DATE | Date the agent joined |
| team | TEXT | City sales team label |

## customers

| Column | Type | Description |
| --- | --- | --- |
| customer_id | TEXT | Primary key, e.g. `CUST00001` |
| full_name | TEXT | Synthetic name |
| age | INTEGER | Age in years (missing raw values imputed with the median) |
| gender | TEXT | `Male` or `Female` |
| city | TEXT | Canonical city name |
| state | TEXT | Indian state / UT |
| annual_income_inr | INTEGER | Self-reported annual income |
| occupation | TEXT | Occupation group |
| smoker_flag | INTEGER | 1 if smoker, else 0 |
| marital_status | TEXT | `Single`, `Married`, or `Other` |
| signup_date | DATE | First recorded signup date |

## products

| Column | Type | Description |
| --- | --- | --- |
| product_id | TEXT | Primary key, e.g. `HLT-FAM` |
| product_name | TEXT | Product display name |
| product_line | TEXT | `Health`, `Motor`, or `Term Life` |
| insurer_partner | TEXT | Fictional mapping to a well-known insurer brand for realism |
| typical_sum_insured_inr | INTEGER | Typical cover used as a generation anchor |

## leads

| Column | Type | Description |
| --- | --- | --- |
| lead_id | TEXT | Primary key |
| customer_id | TEXT | Prospect / customer |
| lead_date | DATE | Date the lead was created |
| lead_source | TEXT | Acquisition channel |
| product_id | TEXT | Product the lead asked about |
| city | TEXT | Lead city |
| quoted_premium_inr | REAL | Premium quoted on the lead |
| funnel_stage | TEXT | Furthest stage reached: `Lead`, `Quote Generated`, `Proposal Submitted`, `Policy Issued` |
| drop_reason | TEXT | Blank if converted |
| converted_flag | INTEGER | 1 if a policy was issued |
| agent_id | TEXT | Agent who owned the lead |
| days_to_convert | REAL | Days from lead to issue; blank if not converted |
| policy_id | TEXT | Issued policy id; blank if not converted |

## policies

| Column | Type | Description |
| --- | --- | --- |
| policy_id | TEXT | Primary key |
| customer_id | TEXT | Policyholder |
| agent_id | TEXT | Issuing agent |
| lead_id | TEXT | Originating lead |
| product_id | TEXT | Product sold |
| issue_date | DATE | Issue date |
| start_date | DATE | Cover start |
| end_date | DATE | Cover end (one-year term) |
| sum_insured_inr | INTEGER | Sum insured |
| annual_premium_inr | REAL | Annual premium in INR |
| payment_mode | TEXT | `Annual`, `Half-yearly`, `Quarterly`, `Monthly` |
| policy_status | TEXT | `Active`, `Renewed`, `Lapsed`, or `Cancelled` |
| city | TEXT | Policy city |

## claims

| Column | Type | Description |
| --- | --- | --- |
| claim_id | TEXT | Primary key |
| policy_id | TEXT | Policy claimed against |
| claim_date | DATE | Date of claim |
| claim_type | TEXT | Product-specific claim type |
| claimed_amount_inr | REAL | Amount claimed |
| settled_amount_inr | REAL | Amount settled (0 if rejected or pending) |
| claim_status | TEXT | `Approved`, `Partial`, `Rejected`, `Pending` |
| reported_within_days | INTEGER | Days from incident to report |
| settlement_days | REAL | Days to settle; blank if pending |
| is_cashless | INTEGER | 1 if cashless health claim |

## renewals

| Column | Type | Description |
| --- | --- | --- |
| renewal_id | TEXT | Primary key |
| policy_id | TEXT | Policy due for renewal |
| due_date | DATE | Renewal due date |
| previous_premium_inr | REAL | Premium on the expiring term |
| offered_premium_inr | REAL | Renewal offer |
| premium_change_pct | REAL | Percent change vs previous premium |
| renewed_flag | INTEGER | 1 if the customer renewed |
| renewed_date | DATE | Renewal date; blank if lapsed |
| lapse_reason | TEXT | Blank if renewed |
| outreach_channel | TEXT | Channel used for renewal outreach |

## Metric definitions used in this project

- **Conversion rate** = issued policies / leads.
- **Claim ratio** = settled claim amount / written annual premium. This is a simplified portfolio ratio, not an earned-premium actuarial loss ratio.
- **Renewal rate** = renewed policies / policies whose first term ended on or before 2025-12-31.
- **Churn / lapse rate** = 1 − renewal rate, on the same eligible set.

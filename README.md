# Insurance policies, claims, and conversion analytics

Portfolio project by **Umer Farooq** for a Data Analyst role.

This repo walks through a realistic analytics workflow for an Indian insurance aggregator:
lead conversion, policy issuance, claims, and first-term renewal. The work is built to show
hands-on **SQL** and **Python**, plus charts that a business team could take into Excel or Power BI.

> **Data notice:** every table in this project is **synthetic**. It was generated with a seeded
> Python script. It is not Policybazaar data, insurer data, or real customer data.

## Business problem

An insurance aggregator needs a clear view of four questions:

1. Which lead sources actually convert into issued policies?
2. Where is the claim ratio high by product and city?
3. Which products and premium changes are linked to weaker renewal?
4. Which customer segments look higher risk on health claims?

The analysis uses a simplified book of health, motor, and term-life policies across 15 Indian cities,
with premiums in INR and lead sources similar to a comparison platform.

## Dataset

| Item | Detail |
| --- | --- |
| Type | Synthetic, reproducible |
| Generator | `python/generate_data.py` |
| Seed | `42` |
| Period | Leads from 2023-01-01 to 2025-12-31 |
| Licence | Original synthetic data created for this repository. Free to use for learning and portfolio review. |
| Why synthetic | Public insurance datasets are usually US auto/health files in USD. They do not include an Indian aggregator funnel (lead source → quote → policy), INR premiums, or health/motor/term products together. |

Public datasets reviewed while scoping the project included Kaggle insurance-claims extracts
(Apache 2.0 / CC BY 4.0) and the UCI COIL 2000 insurance benchmark (CC BY 4.0). Those files are useful
for claims EDA, but they do not match this business problem, so they were not mixed into the tables.

### Tables after cleaning

| Table | Rows | Grain |
| --- | ---: | --- |
| agents | 72 | One sales agent |
| customers | 6,200 | One customer / prospect |
| products | 8 | One product |
| leads | 12,000 | One inbound lead |
| policies | 2,530 | One issued policy |
| claims | 439 | One claim |
| renewals | 1,621 | One first-term renewal decision |

The raw extract is intentionally messy: mixed city spellings (`Gurgaon` / `Gurugram`), currency strings,
duplicate leads, missing ages, mixed date formats, and a few orphan claims. Cleaning and validation
are in `python/clean_validate.py`. The schema is in [`data/schema.md`](data/schema.md).

## Tools

- **SQL (SQLite):** joins, CTEs, subqueries, `CASE`, aggregations, `RANK`, running totals, `LAG`
- **Python:** Pandas, NumPy, Matplotlib, Seaborn, scikit-learn
- **Notebook:** executed EDA and a simple logistic regression
- **Optional BI:** Power BI-ready CSVs in `reports/powerbi/`

## Project structure

```
data/
  raw/                 messy synthetic extract
  cleaned/             cleaned tables + validation report
  schema.md            column dictionary and metric definitions
sql/
  00_schema.sql        SQLite table definitions
  01_...15_*.sql       business queries
  results/             query outputs from the last run
python/
  generate_data.py
  clean_validate.py
  build_database.py
  run_sql.py
  create_notebook.py
  export_powerbi.py
  write_insights.py
notebooks/
  01_eda_and_analysis.ipynb
reports/
  insights.md
  charts/
  powerbi/
  powerbi_dashboard_layout.md
images/                chart copies for the README
Makefile
run_all.sh
requirements.txt
```

## How to run

```bash
python3 -m pip install -r requirements.txt
make all
```

Or:

```bash
bash run_all.sh
```

`make all` regenerates the data, cleans it, builds `data/insurance.db`, runs the SQL queries,
executes the notebook, and writes the reports.

To inspect one query:

```bash
sqlite3 data/insurance.db < sql/04_conversion_funnel_by_lead_source.sql
```

## Key SQL highlights

| Query | Business question | SQL techniques |
| --- | --- | --- |
| `01_portfolio_kpis.sql` | What are the headline KPIs? | aggregations, scalar subqueries |
| `02_claim_ratio_by_product_city.sql` | Where is claim ratio high? | joins, CTEs, `CASE` |
| `03_renewal_churn_by_product.sql` | Which products renew poorly? | joins, `CASE` |
| `04_conversion_funnel_by_lead_source.sql` | Which sources convert? | CTE, `CASE` |
| `05_top_agents.sql` | Who writes the most premium? | joins, `RANK` |
| `06_monthly_premium_trend.sql` | How did premium build over time? | running total window |
| `07_mom_premium_change.sql` | Which months jumped or dropped? | `LAG`, `CASE` |
| `08_high_risk_segments.sql` | Which age/smoker groups look risky? | CTE, `CASE`, joins |
| `09_claims_above_city_avg.sql` | Which claims are unusually large? | subquery, joins |
| `10_settlement_tat_by_product.sql` | How long do claims take to settle? | joins, `CASE` |
| `11_lead_source_premium_yield.sql` | Which sources produce premium per lead? | CTE, left join |
| `12_customer_multi_product.sql` | Do multi-line customers renew differently? | CTE, subquery |
| `13_agent_rank_within_city.sql` | Who leads each city? | `RANK() PARTITION BY` |
| `14_premium_bands.sql` | Does claim ratio change by premium band? | `CASE`, joins |
| `15_early_claims_and_renewal.sql` | Do early claims line up with lapse? | CTE, subquery, `CASE` |

Metric definitions:

- **Conversion rate** = issued policies / leads
- **Claim ratio** = settled claim amount / written annual premium
- **Renewal rate** = renewed policies / policies whose first term ended by 2025-12-31

The claim ratio is a simplified portfolio measure. It is not an earned-premium actuarial loss ratio.

## Key insights

These numbers come from the seed-42 run. Full write-up: [`reports/insights.md`](reports/insights.md).

1. **12,000 leads produced 2,530 policies**, a **21.08%** conversion rate and **₹6.45 crore** written premium.
2. **Referral converted at 36.14%** and Partner Bank at **36.01%**. Facebook/Instagram converted at **11.37%**. Partner Bank also had the highest premium per lead (**₹9,895**).
3. **Health claim ratio is 29.80%** and **motor is 32.46%**. Term life is **208.49%** because a few death claims pay a large sum insured. The overall claim ratio of **66.64%** should not be read without that split.
4. **First-term renewal is 73.72%**. Two-wheeler comprehensive renewed at **78.82%**; term with return of premium renewed at **68.25%**.
5. **Renewal falls when the offered premium increase is larger.** Policies with a hike above 10% renewed at **63.01%**, versus **78.03%** when the increase was 10% or less.
6. **Health smokers aged 40-49** have a **51.93%** claim ratio, versus **20.13%** for non-smokers in the same age band.

A balanced logistic regression on renewal reached **ROC-AUC 0.619** on the hold-out set, with **61.7%** recall on lapsed policies. Accuracy was **58.9%**, below the **73.6%** majority-class baseline, because the model is trying to catch lapses rather than label everyone as renewed. It is an explainable baseline, not a production model.

## Charts

![Conversion by lead source](images/conversion_by_lead_source.png)

![Claim ratio by product line](images/claim_ratio_by_product_line.png)

![Health and motor claim ratio by city](images/claim_ratio_city_heatmap.png)

![Monthly written premium](images/monthly_premium_trend.png)

![Renewal rate by product](images/renewal_rate_by_product.png)

![Renewal vs premium change](images/renewal_vs_premium_change.png)

![Health claim ratio by age and smoking status](images/health_claim_ratio_smoker_age.png)

## Power BI

Load `reports/powerbi/policy_analytics.csv` and `reports/powerbi/lead_funnel.csv`.
A suggested five-page layout is in [`reports/powerbi_dashboard_layout.md`](reports/powerbi_dashboard_layout.md).

## What I'd do next

- Add media cost by lead source so conversion can be compared with cost per issued policy.
- Replace the simplified claim ratio with earned premium and a basic IBNR view.
- Track second-year renewal, not only the first term.
- Build the Power BI dashboard and add a city / product slicer for the claims page.
- If real aggregator data became available, repeat the same SQL checks before trusting the synthetic patterns.

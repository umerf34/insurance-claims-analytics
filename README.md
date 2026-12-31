# Insurance leads, claims, and renewals

I'm Umer Farooq. I work as a data analyst (SQL, Python, Excel, Power BI) and put this together as a portfolio project.

I wanted to look at a few questions an Indian insurance aggregator would actually ask. Which lead sources turn into issued policies? Where is the claim ratio high by product and city? Does a bigger renewal hike line up with more people leaving? And which health groups look worse on claims?

The book is health, motor, and term life across 15 Indian cities. Premiums are in INR. Lead sources look like a comparison site: referral, partner bank, Google Ads, Facebook/Instagram, and a few others.

The data is synthetic. I generated it with `python/generate_data.py` using seed 42. It is not Policybazaar data, insurer data, or real customer data.

## Why the data is made up

I checked a couple of public files first: Kaggle insurance-claims extracts (Apache 2.0 / CC BY 4.0) and the UCI COIL 2000 insurance benchmark (CC BY 4.0). They're usable for claims EDA, but they're mostly US auto/health in USD. No Indian aggregator funnel (lead to quote to policy), no INR, and not health + motor + term in one book. So I didn't mix them in.

Licence: original synthetic data created for this repository. Free to use for learning and portfolio review.

Leads run from 2023-01-01 to 2025-12-31.

After cleaning:

| Table | Rows | Grain |
| --- | ---: | --- |
| agents | 72 | One sales agent |
| customers | 6,200 | One customer / prospect |
| products | 8 | One product |
| leads | 12,000 | One inbound lead |
| policies | 2,530 | One issued policy |
| claims | 439 | One claim |
| renewals | 1,621 | One first-term renewal decision |

The raw extract is messy on purpose. City names don't match (`Gurgaon` / `Gurugram`), some premiums are currency strings, there are duplicate leads, missing ages, mixed date formats, and a few orphan claims. Cleaning is in `python/clean_validate.py`. Column notes are in [`data/schema.md`](data/schema.md).

## Tools

SQL on SQLite: joins, CTEs, subqueries, CASE, aggregations, RANK, running totals, LAG.

Python: Pandas, NumPy, Matplotlib, Seaborn, scikit-learn. The notebook has the EDA and a small logistic regression.

Power BI is optional. The CSVs in `reports/powerbi/` can be loaded as-is. I haven't built a `.pbix` file.

## What's in the repo

```
data/raw/                 messy synthetic extract
data/cleaned/             cleaned tables + validation report
data/schema.md            columns and metric definitions
sql/                      schema + queries 01 to 15
sql/results/              query outputs from the last run
python/                   generate, clean, load, run SQL, notebook, exports
notebooks/                EDA and the renewal model
reports/                  insights, charts, Power BI files
images/                   chart copies for this README
```

## How to run

```bash
python3 -m pip install -r requirements.txt
make all
```

Or `bash run_all.sh`. Same pipeline: regenerate the data, clean it, build `data/insurance.db`, run the SQL, execute the notebook, write the reports.

One query:

```bash
sqlite3 data/insurance.db < sql/04_conversion_funnel_by_lead_source.sql
```

Queries `01` to `15` each have the question in a comment at the top. Results land in `sql/results/`.

How I defined the main rates:

- Conversion rate = issued policies / leads
- Claim ratio = settled claim amount / written annual premium
- Renewal rate = renewed policies / policies whose first term ended by 2025-12-31

The claim ratio here is a simple settled/written number. It is not an earned-premium actuarial loss ratio.

## What I found

These numbers are from the seed-42 run. Longer notes are in [`reports/insights.md`](reports/insights.md).

12,000 leads produced 2,530 policies. That's 21.08% conversion and ₹6.45 crore written premium.

Referral converted at 36.14%. Partner Bank was close at 36.01%, and it also had the highest premium per lead (₹9,895). Facebook/Instagram converted at 11.37%.

Health claim ratio is 29.80%. Motor is 32.46%. Term life is 208.49%, because a few death claims pay a large sum insured. The overall 66.64% doesn't mean much unless you split it that way.

First-term renewal is 73.72%. Two-wheeler comprehensive renewed at 78.82%. Term with return of premium renewed at 68.25%.

Renewal drops when the offered premium increase is larger. Policies with a hike above 10% renewed at 63.01%, versus 78.03% when the increase was 10% or less.

Health smokers aged 40-49 have a 51.93% claim ratio. Non-smokers in the same age band are at 20.13%.

I also fit a balanced logistic regression on renewal. Hold-out ROC-AUC was 0.619, with 61.7% recall on lapsed policies. Accuracy was 58.9%, below the 73.6% majority-class baseline, because I was trying to catch lapses rather than label everyone as renewed. It's a simple baseline I can explain. Not a production model.

## Charts

![Conversion by lead source](images/conversion_by_lead_source.png)

![Claim ratio by product line](images/claim_ratio_by_product_line.png)

![Health and motor claim ratio by city](images/claim_ratio_city_heatmap.png)

![Monthly written premium](images/monthly_premium_trend.png)

![Renewal rate by product](images/renewal_rate_by_product.png)

![Renewal vs premium change](images/renewal_vs_premium_change.png)

![Health claim ratio by age and smoking status](images/health_claim_ratio_smoker_age.png)

## Power BI

Load `reports/powerbi/policy_analytics.csv` and `reports/powerbi/lead_funnel.csv`. I sketched a five-page layout in [`reports/powerbi_dashboard_layout.md`](reports/powerbi_dashboard_layout.md).

## What I'd do next

I'd add media cost by lead source, otherwise conversion vs premium per lead is not a real ROI. The claim ratio should use earned premium, plus a basic IBNR view. I only looked at first-term renewal. Second year would tell me more. And if real aggregator data ever showed up, I'd rerun the same SQL checks before trusting these patterns.

There's no media cost, earned premium, or real customer behaviour in this file. The generator plants directional patterns so the SQL and Python work can be practised.

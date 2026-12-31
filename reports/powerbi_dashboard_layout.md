# Power BI layout (suggested)

This repo does not include a `.pbix` file. The CSVs in `reports/powerbi/` are ready to import.

## Tables

- `lead_funnel.csv` — one row per lead. Use this for acquisition and conversion.
- `policy_analytics.csv` — one row per issued policy, with customer, agent, product, claim totals, and renewal outcome.

If both tables are loaded, relate them on `lead_id`. I'd keep `policy_analytics` as the main table for premium, claims, and renewal visuals.

## Pages I would build

1. Overview
   Cards for leads, policies, conversion %, written premium, settled claims, claim ratio, renewal rate. Line chart of monthly written premium. Slicers for year, product line, city.

2. Acquisition
   Funnel or stacked bar: leads → quotes → proposals → issued, by lead source. Bar chart of premium per lead by source. Media cost is not in the data, so this is yield, not ROI.

3. Claims
   Claim ratio by product line, with term life shown separately from health and motor. City × product line matrix. Table of large claims above the city average.

4. Retention
   Renewal rate by product and by premium-change band. Lapse reasons. A "due in the next 30 days" list would need a live extract.

5. Agents
   Rank agents by written premium, with a city slicer. Scatter of policies issued vs average premium.

## Measures (DAX sketches)

```DAX
Conversion % = DIVIDE(SUM(lead_funnel[converted_flag]), COUNTROWS(lead_funnel))
Claim Ratio = DIVIDE(SUM(policy_analytics[settled_amount_inr]), SUM(policy_analytics[annual_premium_inr]))
Renewal Rate = DIVIDE(SUM(policy_analytics[renewed_flag]), COUNTROWS(FILTER(policy_analytics, NOT ISBLANK(policy_analytics[renewed_flag]))))
```

If the audience is the general-insurance team, use a separate claim-ratio measure that filters out term life.

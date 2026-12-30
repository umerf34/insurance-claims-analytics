# Power BI dashboard layout (suggested)

This repository does not include a `.pbix` file. The CSVs in `reports/powerbi/` are ready to import.

## Data model

- `lead_funnel.csv` — one row per lead. Use this for acquisition and conversion pages.
- `policy_analytics.csv` — one row per issued policy, with customer, agent, product, claim totals, and renewal outcome.

Create relationships on `lead_id` if both tables are loaded. Keep `policy_analytics` as the main fact table for premium, claims, and renewal visuals.

## Suggested pages

1. **Executive overview**
   - Cards: leads, policies, conversion %, written premium, settled claims, claim ratio, renewal rate.
   - Line chart: monthly written premium.
   - Slicers: year, product line, city.

2. **Acquisition funnel**
   - Funnel or stacked bar: leads → quotes → proposals → issued, by lead source.
   - Bar chart: premium per lead by source.
   - Note: media cost is not in the data, so this is yield, not ROI.

3. **Claims**
   - Claim ratio by product line, with term life shown separately from health and motor.
   - Heatmap or matrix: city × product line.
   - Table: large claims above the city average.

4. **Retention**
   - Renewal rate by product and by premium-change band.
   - Lapse reasons.
   - Optional: list of policies due in the next 30 days (would need a live extract).

5. **Agent performance**
   - Rank agents by written premium, with a city slicer.
   - Scatter: policies issued vs average premium.

## Measures (DAX sketches)

```DAX
Conversion % = DIVIDE(SUM(lead_funnel[converted_flag]), COUNTROWS(lead_funnel))
Claim Ratio = DIVIDE(SUM(policy_analytics[settled_amount_inr]), SUM(policy_analytics[annual_premium_inr]))
Renewal Rate = DIVIDE(SUM(policy_analytics[renewed_flag]), COUNTROWS(FILTER(policy_analytics, NOT ISBLANK(policy_analytics[renewed_flag]))))
```

Use a separate claim-ratio measure that filters out term life when the audience is the general-insurance team.

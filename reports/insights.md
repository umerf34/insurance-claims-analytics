# Insights

All figures below come from the synthetic dataset generated with seed 42. They describe this sample book only. They are not Policybazaar results.

## Headline numbers

- Leads: 12,000
- Policies issued: 2,530
- Lead-to-policy conversion: 21.08%
- Written premium: ₹64,488,542
- Settled claims: ₹42,975,796
- Overall claim ratio: 66.64%
- Health + motor claim ratio: 30.62%
- First-term renewal rate: 73.72% (lapse rate 26.28%)

## What stood out

Referral and partner-bank leads convert much better than paid social. Referral converted at 36.14%. Facebook/Instagram converted at 11.37%. Partner Bank also produced the highest written premium per lead (₹9,895).

Health and motor claim ratios are moderate. Term life is what pulls the overall ratio up. Health is 29.80% and motor is 32.46%. Term life is 208.49% because a small number of death claims pay a large sum insured.

Larger renewal premium increases line up with weaker retention. Policies offered a premium increase of more than 10% renewed at 63.01% (465 policies), versus 78.03% when the increase was 10% or less (1,156 policies).

Renewal is uneven across products. Two-Wheeler Comprehensive renewed at 78.82%. Term with Return of Premium renewed at 68.25%.

Health smokers aged 40-49 have a higher claim ratio than non-smokers in the same age band. Smokers: 51.93%. Non-smokers: 20.13%.

Issued premium peaked in 2025-01 at ₹2,455,403 across 78 policies. January 2026 is a partial spillover month: some late-December 2025 leads convert after year-end. The monthly series is in `sql/results/06_monthly_premium_trend.csv`.

## One result I would not use

Policies with a claim in the first 30 days renewed at 82.61%, versus 75.40% for policies with no claim. Only 23 renewal-eligible policies had such an early claim, so this slice is too small for a retention decision.

## What I would tell a business team

Put more assisted follow-up on high-intent sources (referral, partner bank, organic) and look harder at paid-social lead quality.

Track health and motor claim ratios separately from term life.

When the offered renewal hike is above 10%, test a smaller increase, or at least explain the change more clearly.

Review health pricing and underwriting for smokers in the 40-49 band.

## What this does not cover

No media cost, so premium-per-lead is not a full ROI.

No earned premium or IBNR, so the claim ratio is a simplified settled/written measure.

No real customer behaviour. The generator plants directional patterns so the SQL and Python work can be practised.

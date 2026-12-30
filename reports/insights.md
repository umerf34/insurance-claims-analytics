# Insights summary

All figures below come from the synthetic dataset generated with seed 42.
They describe this sample book only. They are not Policybazaar results.

## Headline KPIs

- Leads: **12,000**
- Policies issued: **2,530**
- Lead-to-policy conversion: **21.08%**
- Written premium: **₹64,488,542**
- Settled claims: **₹42,975,796**
- Overall claim ratio: **66.64%**
- Health + motor claim ratio: **30.62%**
- First-term renewal rate: **73.72%** (lapse rate **26.28%**)

## Key findings

1. **Referral and partner-bank leads convert far better than paid social.** Referral converted at **36.14%**, while Facebook/Instagram converted at **11.37%**. Partner Bank also produced the highest written premium per lead (**₹9,895**).

2. **Health and motor claim ratios are moderate; term life dominates the overall ratio.** Health claim ratio is **29.80%** and motor is **32.46%**. Term life is **208.49%** because a small number of death claims pay a large sum insured.

3. **Larger renewal premium increases line up with weaker retention.** Policies offered a premium increase of more than 10% renewed at **63.01%** (465 policies), versus **78.03%** when the increase was 10% or less (1,156 policies).

4. **Renewal is uneven across products.** Two-Wheeler Comprehensive renewed at **78.82%**, while Term with Return of Premium renewed at **68.25%**.

5. **Health smokers aged 40-49 show a higher claim ratio than non-smokers in the same age band.** Smokers: **51.93%**. Non-smokers: **20.13%**.

6. **Issued premium peaked in 2025-01** at **₹2,455,403** across 78 policies. January 2026 is a partial spillover month: some late-December 2025 leads convert after year-end. The monthly series is in `sql/results/06_monthly_premium_trend.csv`.

## A result that should not be over-read

Policies with a claim in the first 30 days renewed at **82.61%**, versus **75.40%** for policies with no claim. Only **23** renewal-eligible policies had such an early claim, so this slice is too small for a retention decision.

## Suggested actions for a business team

- Shift more assisted follow-up toward high-intent sources (referral, partner bank, organic) and review paid-social lead quality.
- Track health and motor claim ratios separately from term life.
- Test smaller renewal increases, or clearer value communication, when the offered hike is above 10%.
- Review health pricing and underwriting for smokers in the 40-49 band.

## What this analysis does not include

- Media cost, so premium-per-lead is not a full ROI.
- Earned premium or IBNR, so the claim ratio is a simplified settled/written measure.
- Real customer behaviour. The generator plants directional patterns so the SQL and Python work can be practised.

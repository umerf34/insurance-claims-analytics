"""Write reports/insights.md from the latest SQL results and cleaned tables."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "sql" / "results"
CLEAN = ROOT / "data" / "cleaned"
OUT = ROOT / "reports" / "insights.md"


def inr(value: float) -> str:
    return f"₹{value:,.0f}"


def main() -> None:
    kpi = pd.read_csv(RESULTS / "01_portfolio_kpis.csv").iloc[0]
    funnel = pd.read_csv(RESULTS / "04_conversion_funnel_by_lead_source.csv")
    renewal = pd.read_csv(RESULTS / "03_renewal_churn_by_product.csv")
    risk = pd.read_csv(RESULTS / "08_high_risk_segments.csv")
    yield_df = pd.read_csv(RESULTS / "11_lead_source_premium_yield.csv")
    monthly = pd.read_csv(RESULTS / "06_monthly_premium_trend.csv")
    early = pd.read_csv(RESULTS / "15_early_claims_and_renewal.csv")

    policies = pd.read_csv(CLEAN / "policies.csv")
    claims = pd.read_csv(CLEAN / "claims.csv")
    products = pd.read_csv(CLEAN / "products.csv")
    renewals = pd.read_csv(CLEAN / "renewals.csv")

    book = policies.merge(products, on="product_id")
    settled = claims.groupby("policy_id")["settled_amount_inr"].sum()
    book["settled"] = book["policy_id"].map(settled).fillna(0)
    line_ratio = (
        book.groupby("product_line")
        .apply(lambda d: 100 * d["settled"].sum() / d["annual_premium_inr"].sum(), include_groups=False)
        .round(2)
    )
    gi = book[book["product_line"].isin(["Health", "Motor"])]
    gi_ratio = 100 * gi["settled"].sum() / gi["annual_premium_inr"].sum()

    best_source = funnel.iloc[0]
    worst_source = funnel.iloc[-1]
    best_yield = yield_df.iloc[0]
    worst_product = renewal.iloc[0]
    best_product = renewal.iloc[-1]

    health_smoker = risk[
        (risk.product_line == "Health") & (risk.age_band == "40-49") & (risk.smoker_group == "Smoker")
    ]
    health_nonsmoker = risk[
        (risk.product_line == "Health") & (risk.age_band == "40-49") & (risk.smoker_group == "Non-smoker")
    ]

    renewals = renewals.copy()
    high_increase = renewals[renewals.premium_change_pct > 10]
    modest_increase = renewals[renewals.premium_change_pct <= 10]
    peak_month = monthly.loc[monthly.written_premium_inr.idxmax()]

    smoker_ratio = float(health_smoker.claim_ratio_pct.iloc[0]) if len(health_smoker) else float("nan")
    nonsmoker_ratio = float(health_nonsmoker.claim_ratio_pct.iloc[0]) if len(health_nonsmoker) else float("nan")

    early_30 = early[early.claim_timing == "Claim within 30 days"].iloc[0]
    no_claim = early[early.claim_timing == "No claim"].iloc[0]

    lines = [
        "# Insights summary",
        "",
        "All figures below come from the synthetic dataset generated with seed 42.",
        "They describe this sample book only. They are not Policybazaar results.",
        "",
        "## Headline KPIs",
        "",
        f"- Leads: **{int(kpi.total_leads):,}**",
        f"- Policies issued: **{int(kpi.policies_issued):,}**",
        f"- Lead-to-policy conversion: **{kpi.conversion_rate_pct:.2f}%**",
        f"- Written premium: **{inr(kpi.written_premium_inr)}**",
        f"- Settled claims: **{inr(kpi.settled_claims_inr)}**",
        f"- Overall claim ratio: **{kpi.claim_ratio_pct:.2f}%**",
        f"- Health + motor claim ratio: **{gi_ratio:.2f}%**",
        f"- First-term renewal rate: **{kpi.renewal_rate_pct:.2f}%** (lapse rate **{kpi.lapse_rate_pct:.2f}%**)",
        "",
        "## Key findings",
        "",
        f"1. **Referral and partner-bank leads convert far better than paid social.** "
        f"{best_source.lead_source} converted at **{best_source.lead_to_policy_pct:.2f}%**, "
        f"while {worst_source.lead_source} converted at **{worst_source.lead_to_policy_pct:.2f}%**. "
        f"{best_yield.lead_source} also produced the highest written premium per lead "
        f"(**{inr(best_yield.premium_per_lead_inr)}**).",
        "",
        f"2. **Health and motor claim ratios are moderate; term life dominates the overall ratio.** "
        f"Health claim ratio is **{line_ratio.get('Health', float('nan')):.2f}%** and motor is "
        f"**{line_ratio.get('Motor', float('nan')):.2f}%**. Term life is **{line_ratio.get('Term Life', float('nan')):.2f}%** "
        f"because a small number of death claims pay a large sum insured.",
        "",
        f"3. **Larger renewal premium increases line up with weaker retention.** "
        f"Policies offered a premium increase of more than 10% renewed at "
        f"**{100 * high_increase.renewed_flag.mean():.2f}%** "
        f"({len(high_increase):,} policies), versus "
        f"**{100 * modest_increase.renewed_flag.mean():.2f}%** "
        f"when the increase was 10% or less ({len(modest_increase):,} policies).",
        "",
        f"4. **Renewal is uneven across products.** "
        f"{best_product.product_name} renewed at **{best_product.renewal_rate_pct:.2f}%**, "
        f"while {worst_product.product_name} renewed at **{worst_product.renewal_rate_pct:.2f}%**.",
        "",
        f"5. **Health smokers aged 40-49 show a higher claim ratio than non-smokers in the same age band.** "
        f"Smokers: **{smoker_ratio:.2f}%**. Non-smokers: **{nonsmoker_ratio:.2f}%**.",
        "",
        f"6. **Issued premium peaked in {peak_month.issue_month}** at "
        f"**{inr(peak_month.written_premium_inr)}** across {int(peak_month.policies_issued):,} policies. "
        "January 2026 is a partial spillover month: some late-December 2025 leads convert after year-end. "
        "The monthly series is in `sql/results/06_monthly_premium_trend.csv`.",
        "",
        "## A result that should not be over-read",
        "",
        f"Policies with a claim in the first 30 days renewed at **{early_30.renewal_rate_pct:.2f}%**, "
        f"versus **{no_claim.renewal_rate_pct:.2f}%** for policies with no claim. "
        f"Only **{int(early_30.policies_due)}** renewal-eligible policies had such an early claim, "
        "so this slice is too small for a retention decision.",
        "",
        "## Suggested actions for a business team",
        "",
        "- Shift more assisted follow-up toward high-intent sources (referral, partner bank, organic) and review paid-social lead quality.",
        "- Track health and motor claim ratios separately from term life.",
        "- Test smaller renewal increases, or clearer value communication, when the offered hike is above 10%.",
        "- Review health pricing and underwriting for smokers in the 40-49 band.",
        "",
        "## What this analysis does not include",
        "",
        "- Media cost, so premium-per-lead is not a full ROI.",
        "- Earned premium or IBNR, so the claim ratio is a simplified settled/written measure.",
        "- Real customer behaviour. The generator plants directional patterns so the SQL and Python work can be practised.",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

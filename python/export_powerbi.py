"""Export a denormalised CSV that can be loaded into Power BI or Excel."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned"
OUT_DIR = ROOT / "reports" / "powerbi"


def main() -> None:
    customers = pd.read_csv(CLEAN / "customers.csv")
    leads = pd.read_csv(CLEAN / "leads.csv")
    policies = pd.read_csv(CLEAN / "policies.csv")
    claims = pd.read_csv(CLEAN / "claims.csv")
    renewals = pd.read_csv(CLEAN / "renewals.csv")
    products = pd.read_csv(CLEAN / "products.csv")
    agents = pd.read_csv(CLEAN / "agents.csv")

    claim_summary = claims.groupby("policy_id", as_index=False).agg(
        claim_count=("claim_id", "count"),
        claimed_amount_inr=("claimed_amount_inr", "sum"),
        settled_amount_inr=("settled_amount_inr", "sum"),
        pending_claims=("claim_status", lambda s: int((s == "Pending").sum())),
    )

    export = (
        policies.merge(products, on="product_id", how="left")
        .merge(customers, on="customer_id", how="left", suffixes=("", "_customer"))
        .merge(agents, on="agent_id", how="left", suffixes=("", "_agent"))
        .merge(
            leads[["lead_id", "lead_source", "lead_date", "quoted_premium_inr"]],
            on="lead_id",
            how="left",
        )
        .merge(claim_summary, on="policy_id", how="left")
        .merge(
            renewals[
                [
                    "policy_id",
                    "due_date",
                    "offered_premium_inr",
                    "premium_change_pct",
                    "renewed_flag",
                    "lapse_reason",
                ]
            ],
            on="policy_id",
            how="left",
        )
    )

    export["claim_count"] = export["claim_count"].fillna(0).astype(int)
    export["claimed_amount_inr"] = export["claimed_amount_inr"].fillna(0)
    export["settled_amount_inr"] = export["settled_amount_inr"].fillna(0)
    export["pending_claims"] = export["pending_claims"].fillna(0).astype(int)
    export["claim_ratio"] = export["settled_amount_inr"] / export["annual_premium_inr"]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    policy_path = OUT_DIR / "policy_analytics.csv"
    export.to_csv(policy_path, index=False)

    leads_path = OUT_DIR / "lead_funnel.csv"
    leads.merge(products[["product_id", "product_name", "product_line"]], on="product_id").to_csv(
        leads_path, index=False
    )

    print(f"Wrote {policy_path.relative_to(ROOT)} ({len(export):,} rows)")
    print(f"Wrote {leads_path.relative_to(ROOT)} ({len(leads):,} rows)")


if __name__ == "__main__":
    main()

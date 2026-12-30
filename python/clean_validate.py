"""
Clean and validate the synthetic raw insurance extract.

Steps:
1. Standardise city names, gender labels, product names, and lead sources.
2. Parse currency strings and mixed date formats.
3. Drop duplicate leads and orphan claims.
4. Impute missing ages with the median age.
5. Check primary keys, foreign keys, and simple business rules.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "cleaned"

CITY_CANONICAL = {
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "noida": "Noida",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "pune": "Pune",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "hyderabad": "Hyderabad",
    "chennai": "Chennai",
    "madras": "Chennai",
    "kolkata": "Kolkata",
    "calcutta": "Kolkata",
    "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur",
    "lucknow": "Lucknow",
    "chandigarh": "Chandigarh",
    "kochi": "Kochi",
    "indore": "Indore",
}

GENDER_CANONICAL = {
    "m": "Male",
    "male": "Male",
    "f": "Female",
    "female": "Female",
}

SOURCE_CANONICAL = {
    "referral": "Referral",
    "partner bank": "Partner Bank",
    "organic search": "Organic Search",
    "app": "App",
    "call center": "Call Center",
    "google ads": "Google Ads",
    "affiliate": "Affiliate",
    "facebook/instagram": "Facebook/Instagram",
}

STATUS_CANONICAL = {
    "approved": "Approved",
    "rejected": "Rejected",
    "pending": "Pending",
    "partial": "Partial",
}


def parse_inr(value) -> float:
    """Convert values such as '₹12,450.00' or '12,450.00' to float."""
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value).strip().replace("₹", "").replace(",", "").replace("INR", "").strip()
    if text == "":
        return np.nan
    return float(text)


def parse_date(series: pd.Series) -> pd.Series:
    """Parse ISO dates and DD/MM/YYYY dates into datetime64."""
    iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)


def canonical_city(value: str) -> str:
    key = str(value).strip().lower()
    if key not in CITY_CANONICAL:
        raise ValueError(f"Unmapped city value: {value!r}")
    return CITY_CANONICAL[key]


def load_raw() -> dict[str, pd.DataFrame]:
    tables = ["agents", "customers", "products", "leads", "policies", "claims", "renewals"]
    return {name: pd.read_csv(RAW_DIR / f"{name}.csv") for name in tables}


def clean_tables(raw: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], list[str]]:
    notes: list[str] = []
    agents = raw["agents"].copy()
    customers = raw["customers"].copy()
    products = raw["products"].copy()
    leads = raw["leads"].copy()
    policies = raw["policies"].copy()
    claims = raw["claims"].copy()
    renewals = raw["renewals"].copy()

    # --- customers ---
    missing_age = int(customers["age"].isna().sum())
    median_age = float(customers["age"].median())
    customers["age"] = customers["age"].fillna(median_age).round().astype(int)
    notes.append(f"Imputed {missing_age} missing customer ages with median age {median_age:.0f}.")

    customers["gender"] = customers["gender"].str.strip().str.lower().map(GENDER_CANONICAL)
    customers["city"] = customers["city"].map(canonical_city)
    customers["signup_date"] = parse_date(customers["signup_date"])
    customers["full_name"] = customers["full_name"].str.strip()

    # --- agents / products ---
    agents["city"] = agents["city"].map(canonical_city)
    agents["hire_date"] = parse_date(agents["hire_date"])
    agents["agent_name"] = agents["agent_name"].str.strip()
    products["product_name"] = products["product_name"].str.strip()

    # --- leads ---
    before_leads = len(leads)
    leads = leads.drop_duplicates(subset=["lead_id"], keep="first")
    notes.append(f"Removed {before_leads - len(leads)} duplicate lead rows.")
    leads["city"] = leads["city"].map(canonical_city)
    leads["lead_source"] = leads["lead_source"].str.strip().str.lower().map(SOURCE_CANONICAL)
    leads["lead_date"] = parse_date(leads["lead_date"])
    leads["quoted_premium_inr"] = leads["quoted_premium_inr"].map(parse_inr)
    leads["drop_reason"] = leads["drop_reason"].fillna("").astype(str).str.strip()
    leads["policy_id"] = leads["policy_id"].fillna("").astype(str).str.strip()
    leads["converted_flag"] = leads["converted_flag"].astype(int)

    # --- policies ---
    policies["city"] = policies["city"].map(canonical_city)
    policies["annual_premium_inr"] = policies["annual_premium_inr"].map(parse_inr)
    for col in ["issue_date", "start_date", "end_date"]:
        policies[col] = parse_date(policies[col])
    policies["sum_insured_inr"] = policies["sum_insured_inr"].astype(int)

    # --- claims ---
    claims["claimed_amount_inr"] = claims["claimed_amount_inr"].map(parse_inr)
    claims["settled_amount_inr"] = claims["settled_amount_inr"].map(parse_inr)
    claims["claim_date"] = parse_date(claims["claim_date"])
    claims["claim_status"] = claims["claim_status"].str.strip().str.lower().map(STATUS_CANONICAL)
    before_claims = len(claims)
    valid_policies = set(policies["policy_id"])
    claims = claims[claims["policy_id"].isin(valid_policies)].copy()
    notes.append(f"Dropped {before_claims - len(claims)} orphan claims with unknown policy_id.")

    # --- renewals ---
    renewals["due_date"] = parse_date(renewals["due_date"])
    renewals["renewed_date"] = parse_date(renewals["renewed_date"])
    renewals["lapse_reason"] = renewals["lapse_reason"].fillna("").astype(str).str.strip()
    renewals["renewed_flag"] = renewals["renewed_flag"].astype(int)

    cleaned = {
        "agents": agents,
        "customers": customers,
        "products": products,
        "leads": leads,
        "policies": policies,
        "claims": claims,
        "renewals": renewals,
    }
    return cleaned, notes


def validate(cleaned: dict[str, pd.DataFrame]) -> list[str]:
    checks: list[str] = []
    agents, customers = cleaned["agents"], cleaned["customers"]
    products, leads = cleaned["products"], cleaned["leads"]
    policies, claims, renewals = cleaned["policies"], cleaned["claims"], cleaned["renewals"]

    def pk_ok(df: pd.DataFrame, col: str, name: str) -> None:
        dupes = int(df[col].duplicated().sum())
        nulls = int(df[col].isna().sum())
        if dupes or nulls:
            raise AssertionError(f"{name}.{col} failed PK check: dupes={dupes}, nulls={nulls}")
        checks.append(f"PASS  {name}.{col} is unique and non-null ({len(df):,} rows).")

    pk_ok(agents, "agent_id", "agents")
    pk_ok(customers, "customer_id", "customers")
    pk_ok(products, "product_id", "products")
    pk_ok(leads, "lead_id", "leads")
    pk_ok(policies, "policy_id", "policies")
    pk_ok(claims, "claim_id", "claims")
    pk_ok(renewals, "renewal_id", "renewals")

    def fk_ok(child: pd.DataFrame, child_col: str, parent: pd.DataFrame, parent_col: str, label: str) -> None:
        missing = ~child[child_col].isin(parent[parent_col])
        n_missing = int(missing.sum())
        if n_missing:
            raise AssertionError(f"FK fail {label}: {n_missing} unmatched rows")
        checks.append(f"PASS  {label} ({len(child):,} rows).")

    fk_ok(leads, "customer_id", customers, "customer_id", "leads.customer_id -> customers")
    fk_ok(leads, "product_id", products, "product_id", "leads.product_id -> products")
    fk_ok(leads, "agent_id", agents, "agent_id", "leads.agent_id -> agents")
    fk_ok(policies, "customer_id", customers, "customer_id", "policies.customer_id -> customers")
    fk_ok(policies, "agent_id", agents, "agent_id", "policies.agent_id -> agents")
    fk_ok(policies, "product_id", products, "product_id", "policies.product_id -> products")
    fk_ok(policies, "lead_id", leads, "lead_id", "policies.lead_id -> leads")
    fk_ok(claims, "policy_id", policies, "policy_id", "claims.policy_id -> policies")
    fk_ok(renewals, "policy_id", policies, "policy_id", "renewals.policy_id -> policies")

    converted = leads[leads["converted_flag"] == 1]
    if not converted["policy_id"].isin(policies["policy_id"]).all():
        raise AssertionError("Converted leads are missing matching policies.")
    checks.append(f"PASS  {len(converted):,} converted leads have a matching policy.")

    if (policies["annual_premium_inr"] <= 0).any():
        raise AssertionError("Found non-positive premiums.")
    checks.append("PASS  All policy premiums are positive.")

    if (claims["settled_amount_inr"] - claims["claimed_amount_inr"] > 1).any():
        raise AssertionError("Settled amount exceeds claimed amount.")
    checks.append("PASS  Settled claim amounts do not exceed claimed amounts.")

    if customers["age"].between(18, 80).all():
        checks.append("PASS  Customer ages are within 18-80.")
    else:
        raise AssertionError("Customer ages outside expected range.")

    if leads["lead_source"].isna().any() or customers["gender"].isna().any():
        raise AssertionError("Unmapped categorical values remain after cleaning.")
    checks.append("PASS  Lead source and gender values are fully mapped.")

    return checks


def write_cleaned(cleaned: dict[str, pd.DataFrame]) -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    for name, frame in cleaned.items():
        out = frame.copy()
        for col in out.columns:
            if pd.api.types.is_datetime64_any_dtype(out[col]):
                out[col] = out[col].dt.strftime("%Y-%m-%d")
        path = CLEAN_DIR / f"{name}.csv"
        out.to_csv(path, index=False)
        print(f"Wrote {path.relative_to(ROOT)}  ({len(out):,} rows)")


def main() -> None:
    raw = load_raw()
    cleaned, notes = clean_tables(raw)
    checks = validate(cleaned)
    write_cleaned(cleaned)

    report = CLEAN_DIR / "validation_report.md"
    lines = [
        "# Data cleaning and validation report",
        "",
        "Source: synthetic raw extract in `data/raw/`.",
        "",
        "## Cleaning actions",
        "",
    ]
    lines.extend(f"- {note}" for note in notes)
    lines.extend(["", "## Validation checks", ""])
    lines.extend(f"- {check}" for check in checks)
    lines.extend(
        [
            "",
            "## Row counts after cleaning",
            "",
            "| Table | Rows |",
            "| --- | ---: |",
        ]
    )
    for name, frame in cleaned.items():
        lines.append(f"| {name} | {len(frame):,} |")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {report.relative_to(ROOT)}")
    print("Cleaning and validation complete.")


if __name__ == "__main__":
    main()

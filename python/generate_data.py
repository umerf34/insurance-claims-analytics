"""
Generate a reproducible synthetic insurance-aggregator dataset.

This is NOT real Policybazaar, insurer, or customer data.
Every table is created from a fixed random seed so the same CSVs
are produced on every run.

The generator writes intentionally messy raw CSVs (mixed city spellings,
currency symbols, duplicate leads, date formats) so the cleaning step
has real work to do.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
AS_OF_DATE = pd.Timestamp("2025-12-31")
START_DATE = pd.Timestamp("2023-01-01")
END_DATE = pd.Timestamp("2025-12-31")

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

N_CUSTOMERS = 6200
N_LEADS = 12000
N_AGENTS = 72

CITIES = [
    # city, state, metro flag, motor risk multiplier, health cost multiplier
    ("Gurugram", "Haryana", 1, 1.18, 1.12),
    ("Delhi", "Delhi", 1, 1.22, 1.15),
    ("Noida", "Uttar Pradesh", 1, 1.12, 1.08),
    ("Mumbai", "Maharashtra", 1, 1.20, 1.18),
    ("Pune", "Maharashtra", 1, 1.08, 1.05),
    ("Bengaluru", "Karnataka", 1, 1.10, 1.10),
    ("Hyderabad", "Telangana", 1, 1.09, 1.06),
    ("Chennai", "Tamil Nadu", 1, 1.07, 1.04),
    ("Kolkata", "West Bengal", 1, 1.05, 1.02),
    ("Ahmedabad", "Gujarat", 0, 0.98, 0.96),
    ("Jaipur", "Rajasthan", 0, 0.95, 0.94),
    ("Lucknow", "Uttar Pradesh", 0, 0.94, 0.93),
    ("Chandigarh", "Chandigarh", 0, 0.92, 0.95),
    ("Kochi", "Kerala", 0, 0.90, 0.97),
    ("Indore", "Madhya Pradesh", 0, 0.91, 0.92),
]

CITY_WEIGHTS = np.array(
    [0.11, 0.13, 0.08, 0.12, 0.07, 0.09, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03, 0.03]
)

# Messy spellings used only in the raw extract.
CITY_ALIASES = {
    "Gurugram": ["Gurugram", "Gurgaon", "gurugram", " Gurgaon "],
    "Delhi": ["Delhi", "New Delhi", "delhi", "NEW DELHI"],
    "Noida": ["Noida", "noida", "Noida "],
    "Mumbai": ["Mumbai", "Bombay", "mumbai"],
    "Bengaluru": ["Bengaluru", "Bangalore", "bengaluru"],
    "Pune": ["Pune", "pune"],
    "Hyderabad": ["Hyderabad", "hyderabad"],
    "Chennai": ["Chennai", "Madras", "chennai"],
    "Kolkata": ["Kolkata", "Calcutta", "kolkata"],
}

PRODUCTS = [
    # product_id, name, line, insurer, typical sum insured, premium low, premium high, claim freq, claim severity mean
    ("HLT-IND", "Individual Health", "Health", "Niva Bupa", 500_000, 7_500, 28_000, 0.18, 42_000),
    ("HLT-FAM", "Family Floater", "Health", "Star Health", 1_000_000, 14_000, 72_000, 0.22, 68_000),
    ("HLT-TOP", "Super Top-up", "Health", "Care Health", 2_000_000, 3_200, 14_000, 0.09, 95_000),
    ("MTR-CAR", "Comprehensive Car", "Motor", "ICICI Lombard", 800_000, 9_000, 42_000, 0.28, 28_000),
    ("MTR-TW", "Two-Wheeler Comprehensive", "Motor", "Bajaj Allianz", 80_000, 1_400, 6_500, 0.24, 9_500),
    ("MTR-TP", "Third Party Motor", "Motor", "New India Assurance", 750_000, 2_100, 9_800, 0.14, 18_000),
    ("TRM-STD", "Term Life", "Term Life", "HDFC Life", 10_000_000, 8_500, 36_000, 0.008, 8_500_000),
    ("TRM-ROP", "Term with Return of Premium", "Term Life", "Max Life", 7_500_000, 22_000, 85_000, 0.007, 6_500_000),
]

LEAD_SOURCES = {
    "Referral": {"share": 0.08, "conv": 0.41},
    "Partner Bank": {"share": 0.10, "conv": 0.36},
    "Organic Search": {"share": 0.17, "conv": 0.27},
    "App": {"share": 0.12, "conv": 0.25},
    "Call Center": {"share": 0.10, "conv": 0.21},
    "Google Ads": {"share": 0.22, "conv": 0.17},
    "Affiliate": {"share": 0.07, "conv": 0.14},
    "Facebook/Instagram": {"share": 0.14, "conv": 0.11},
}

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Rohan", "Kabir", "Rahul", "Amit", "Nikhil", "Siddharth",
    "Ananya", "Aadhya", "Diya", "Myra", "Sara", "Anika", "Ira", "Kiara",
    "Pari", "Navya", "Priya", "Neha", "Sneha", "Kavya", "Meera", "Pooja",
    "Riya", "Isha", "Tanvi", "Aditi", "Karan", "Varun", "Harsh", "Yash",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Patel", "Reddy", "Nair", "Iyer",
    "Khan", "Das", "Mehta", "Joshi", "Chopra", "Malhotra", "Banerjee", "Pillai",
    "Rao", "Mishra", "Agarwal", "Kapoor", "Bhat", "Kulkarni", "Desai", "Saxena",
]
OCCUPATIONS = [
    "Salaried - IT", "Salaried - BFSI", "Salaried - Other", "Self-employed",
    "Business owner", "Government", "Student", "Homemaker",
]
PAYMENT_MODES = ["Annual", "Half-yearly", "Quarterly", "Monthly"]
AGENT_CHANNELS = ["Tele-sales", "Field", "Partner Desk"]
DROP_REASONS = [
    "Price too high", "Bought elsewhere", "No response", "KYC incomplete",
    "Medical decline", "Changed mind",
]
LAPSE_REASONS = [
    "Premium increase", "Found cheaper quote", "Claim experience",
    "Payment failed", "No contact", "Switched insurer",
]
HEALTH_CLAIM_TYPES = ["Hospitalisation", "Day-care procedure", "Pre/post hospitalisation", "Critical illness"]
MOTOR_CLAIM_TYPES = ["Own damage", "Third party injury", "Theft", "Windshield / minor"]
TERM_CLAIM_TYPES = ["Death claim"]


def _choice(rng: np.random.Generator, values, p=None):
    return rng.choice(values, p=p)


def _random_dates(rng: np.random.Generator, n: int, start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
    span = (end - start).days
    offsets = rng.integers(0, span + 1, size=n)
    return start + pd.to_timedelta(offsets, unit="D")


def _seasonal_lead_dates(rng: np.random.Generator, n: int, product_line: str) -> pd.DatetimeIndex:
    """Draw lead dates with product-specific seasonality."""
    dates = _random_dates(rng, n, START_DATE, END_DATE)
    months = dates.month.to_numpy()
    # Keep a date with higher probability in peak months; otherwise redraw once.
    if product_line == "Health":
        peak = np.isin(months, [1, 2, 3, 11])
    elif product_line == "Motor":
        peak = np.isin(months, [3, 4, 9, 10])
    else:
        peak = np.isin(months, [1, 2, 3, 12])
    redraw = (~peak) & (rng.random(n) < 0.35)
    if redraw.any():
        replacement = _random_dates(rng, int(redraw.sum()), START_DATE, END_DATE)
        dates = dates.to_numpy().copy()
        dates[redraw] = replacement.to_numpy()
        dates = pd.DatetimeIndex(dates)
    return dates


def build_products() -> pd.DataFrame:
    rows = []
    for pid, name, line, insurer, si, *_ in PRODUCTS:
        rows.append(
            {
                "product_id": pid,
                "product_name": name,
                "product_line": line,
                "insurer_partner": insurer,
                "typical_sum_insured_inr": si,
            }
        )
    return pd.DataFrame(rows)


def build_agents(rng: np.random.Generator) -> pd.DataFrame:
    cities = [c[0] for c in CITIES]
    rows = []
    for i in range(1, N_AGENTS + 1):
        city = _choice(rng, cities, p=CITY_WEIGHTS)
        hire = START_DATE - pd.Timedelta(days=int(rng.integers(60, 1400)))
        rows.append(
            {
                "agent_id": f"AGT{i:03d}",
                "agent_name": f"{_choice(rng, FIRST_NAMES)} {_choice(rng, LAST_NAMES)}",
                "city": city,
                "channel": _choice(rng, AGENT_CHANNELS, p=[0.62, 0.23, 0.15]),
                "hire_date": hire.strftime("%Y-%m-%d"),
                "team": f"{city} Sales",
            }
        )
    return pd.DataFrame(rows)


def build_customers(rng: np.random.Generator) -> pd.DataFrame:
    cities = [c[0] for c in CITIES]
    states = {c[0]: c[1] for c in CITIES}
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        city = _choice(rng, cities, p=CITY_WEIGHTS)
        age = int(np.clip(rng.normal(36, 11), 21, 68))
        gender = _choice(rng, ["Male", "Female"], p=[0.58, 0.42])
        income = int(np.clip(rng.lognormal(mean=13.15, sigma=0.45), 180_000, 4_500_000))
        smoker = int(rng.random() < (0.22 if gender == "Male" else 0.08))
        signup = _random_dates(rng, 1, START_DATE, END_DATE)[0]
        rows.append(
            {
                "customer_id": f"CUST{i:05d}",
                "full_name": f"{_choice(rng, FIRST_NAMES)} {_choice(rng, LAST_NAMES)}",
                "age": age,
                "gender": gender,
                "city": city,
                "state": states[city],
                "annual_income_inr": income,
                "occupation": _choice(rng, OCCUPATIONS),
                "smoker_flag": smoker,
                "marital_status": _choice(rng, ["Single", "Married", "Other"], p=[0.34, 0.62, 0.04]),
                "signup_date": signup.strftime("%Y-%m-%d"),
            }
        )
    return pd.DataFrame(rows)


def _premium_for(rng, product_row, age, smoker, city_health_mult, income) -> float:
    _, _, line, _, _, low, high, *_ = product_row
    base = rng.uniform(low, high)
    if line == "Health":
        base *= 1.0 + max(age - 30, 0) * 0.018
        base *= 1.18 if smoker else 1.0
        base *= city_health_mult
    elif line == "Motor":
        base *= 1.12 if age < 25 else 1.0
    else:
        base *= 1.0 + max(age - 30, 0) * 0.035
        base *= 1.25 if smoker else 1.0
    # Higher income customers buy slightly richer covers.
    base *= 1.0 + min(income / 4_500_000, 1.0) * 0.12
    return round(float(base), 2)


def build_leads_policies_claims_renewals(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    agents: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    product_lookup = {p[0]: p for p in PRODUCTS}
    product_ids = [p[0] for p in PRODUCTS]
    product_probs = np.array([0.16, 0.18, 0.08, 0.18, 0.14, 0.10, 0.11, 0.05])
    source_names = list(LEAD_SOURCES.keys())
    source_probs = np.array([LEAD_SOURCES[s]["share"] for s in source_names])
    city_meta = {c[0]: c for c in CITIES}

    customer_ids = customers["customer_id"].to_numpy()
    customer_city = customers.set_index("customer_id")["city"].to_dict()
    customer_age = customers.set_index("customer_id")["age"].to_dict()
    customer_smoker = customers.set_index("customer_id")["smoker_flag"].to_dict()
    customer_income = customers.set_index("customer_id")["annual_income_inr"].to_dict()

    agents_by_city = {city: grp["agent_id"].tolist() for city, grp in agents.groupby("city")}
    all_agents = agents["agent_id"].tolist()

    leads = []
    policies = []
    claims = []
    renewals = []

    policy_seq = 1
    claim_seq = 1
    renewal_seq = 1

    for i in range(1, N_LEADS + 1):
        customer_id = _choice(rng, customer_ids)
        product_id = _choice(rng, product_ids, p=product_probs)
        product = product_lookup[product_id]
        line = product[2]
        source = _choice(rng, source_names, p=source_probs)
        city = customer_city[customer_id]
        lead_date = _seasonal_lead_dates(rng, 1, line)[0]
        age = customer_age[customer_id]
        smoker = customer_smoker[customer_id]
        income = customer_income[customer_id]
        metro, motor_mult, health_mult = city_meta[city][2], city_meta[city][3], city_meta[city][4]

        quoted = _premium_for(rng, product, age, smoker, health_mult, income)
        conv_p = LEAD_SOURCES[source]["conv"]
        if line == "Term Life":
            conv_p *= 0.82
        if quoted > 40_000:
            conv_p *= 0.88
        converted = int(rng.random() < conv_p)

        city_agents = agents_by_city.get(city) or all_agents
        agent_id = _choice(rng, city_agents)

        if converted:
            funnel_stage = "Policy Issued"
            drop_reason = ""
            days_to_convert = int(rng.integers(1, 28))
        else:
            # Drop at different funnel stages.
            stage_roll = rng.random()
            if stage_roll < 0.38:
                funnel_stage = "Lead"
            elif stage_roll < 0.72:
                funnel_stage = "Quote Generated"
            else:
                funnel_stage = "Proposal Submitted"
            drop_reason = _choice(rng, DROP_REASONS)
            days_to_convert = np.nan

        lead_id = f"LED{i:05d}"
        policy_id = ""
        if converted:
            policy_id = f"POL{policy_seq:05d}"
            start = lead_date + pd.Timedelta(days=int(days_to_convert))
            end = start + pd.DateOffset(years=1) - pd.Timedelta(days=1)
            payment_mode = _choice(rng, PAYMENT_MODES, p=[0.48, 0.18, 0.16, 0.18])
            sum_insured = int(product[4] * rng.choice([0.5, 1.0, 1.0, 1.5, 2.0]))

            # Status depends on whether the first term has ended by the as-of date.
            matured = end <= AS_OF_DATE
            had_claim = False
            rejected_claim = False

            # Claims during the first policy year (or until as-of if still active).
            cover_end = min(end, AS_OF_DATE)
            exposure_days = max((cover_end - start).days, 0)
            freq = product[7]
            if line == "Health":
                freq += 0.07 if age >= 50 else 0.0
                freq += 0.05 if smoker else 0.0
                freq += 0.02 if metro else 0.0
            elif line == "Motor":
                freq *= motor_mult
                freq += 0.05 if age < 25 else 0.0
            # Scale annual frequency by exposure.
            expected_claims = freq * (exposure_days / 365.0)
            n_claims = int(rng.poisson(expected_claims))
            n_claims = min(n_claims, 3 if line != "Term Life" else 1)

            for _ in range(n_claims):
                if exposure_days < 5:
                    break
                claim_offset = int(rng.integers(3, exposure_days + 1))
                claim_date = start + pd.Timedelta(days=claim_offset)
                if line == "Health":
                    claim_type = _choice(rng, HEALTH_CLAIM_TYPES)
                    severity = rng.lognormal(mean=np.log(product[8] * health_mult), sigma=0.55)
                    if age >= 50:
                        severity *= 1.25
                    if smoker:
                        severity *= 1.15
                elif line == "Motor":
                    claim_type = _choice(rng, MOTOR_CLAIM_TYPES, p=[0.62, 0.12, 0.08, 0.18])
                    severity = rng.lognormal(mean=np.log(product[8] * motor_mult), sigma=0.50)
                else:
                    claim_type = "Death claim"
                    severity = float(sum_insured) * rng.uniform(0.85, 1.0)

                claimed = round(float(min(severity, sum_insured * 1.05)), 2)
                status_roll = rng.random()
                if status_roll < 0.08:
                    status = "Rejected"
                    settled = 0.0
                    settlement_days = int(rng.integers(7, 35))
                    rejected_claim = True
                elif status_roll < 0.16:
                    status = "Pending"
                    settled = 0.0
                    settlement_days = np.nan
                elif status_roll < 0.28:
                    status = "Partial"
                    settled = round(claimed * rng.uniform(0.45, 0.85), 2)
                    settlement_days = int(rng.integers(8, 40))
                else:
                    status = "Approved"
                    settled = round(claimed * rng.uniform(0.88, 1.0), 2)
                    settlement_days = int(rng.integers(4, 28))

                had_claim = True
                claims.append(
                    {
                        "claim_id": f"CLM{claim_seq:05d}",
                        "policy_id": policy_id,
                        "claim_date": claim_date.strftime("%Y-%m-%d"),
                        "claim_type": claim_type,
                        "claimed_amount_inr": claimed,
                        "settled_amount_inr": settled,
                        "claim_status": status,
                        "reported_within_days": int(rng.integers(0, 12)),
                        "settlement_days": settlement_days,
                        "is_cashless": int(line == "Health" and rng.random() < 0.64),
                    }
                )
                claim_seq += 1

            if matured:
                # Renewal decision for policies whose first term has ended.
                prev_premium = quoted
                increase = rng.normal(0.07, 0.05)
                if had_claim:
                    increase += 0.06
                if line == "Motor" and not had_claim:
                    increase -= 0.04  # NCB-like relief
                increase = float(np.clip(increase, -0.08, 0.28))
                offered = round(prev_premium * (1 + increase), 2)

                renew_p = 0.79
                if increase > 0.10:
                    renew_p -= 0.13
                if increase > 0.18:
                    renew_p -= 0.08
                if rejected_claim:
                    renew_p -= 0.10
                if source in ("Referral", "Partner Bank"):
                    renew_p += 0.05
                if source == "Facebook/Instagram":
                    renew_p -= 0.06
                if payment_mode == "Monthly":
                    renew_p -= 0.05
                if line == "Term Life":
                    renew_p += 0.04
                renewed = int(rng.random() < float(np.clip(renew_p, 0.35, 0.93)))
                status = "Renewed" if renewed else "Lapsed"
                lapse_reason = "" if renewed else _choice(rng, LAPSE_REASONS)
                renewed_date = ""
                if renewed:
                    renewed_date = (end + pd.Timedelta(days=int(rng.integers(0, 12)))).strftime("%Y-%m-%d")

                renewals.append(
                    {
                        "renewal_id": f"REN{renewal_seq:05d}",
                        "policy_id": policy_id,
                        "due_date": end.strftime("%Y-%m-%d"),
                        "previous_premium_inr": prev_premium,
                        "offered_premium_inr": offered,
                        "premium_change_pct": round(increase * 100, 2),
                        "renewed_flag": renewed,
                        "renewed_date": renewed_date,
                        "lapse_reason": lapse_reason,
                        "outreach_channel": _choice(rng, ["Call", "SMS", "App", "Email", "Agent"]),
                    }
                )
                renewal_seq += 1
            else:
                status = "Active" if rng.random() > 0.03 else "Cancelled"

            policies.append(
                {
                    "policy_id": policy_id,
                    "customer_id": customer_id,
                    "agent_id": agent_id,
                    "lead_id": lead_id,
                    "product_id": product_id,
                    "issue_date": start.strftime("%Y-%m-%d"),
                    "start_date": start.strftime("%Y-%m-%d"),
                    "end_date": end.strftime("%Y-%m-%d"),
                    "sum_insured_inr": sum_insured,
                    "annual_premium_inr": quoted,
                    "payment_mode": payment_mode,
                    "policy_status": status,
                    "city": city,
                }
            )
            policy_seq += 1

        leads.append(
            {
                "lead_id": lead_id,
                "customer_id": customer_id,
                "lead_date": lead_date.strftime("%Y-%m-%d"),
                "lead_source": source,
                "product_id": product_id,
                "city": city,
                "quoted_premium_inr": quoted,
                "funnel_stage": funnel_stage,
                "drop_reason": drop_reason,
                "converted_flag": converted,
                "agent_id": agent_id,
                "days_to_convert": days_to_convert,
                "policy_id": policy_id,
            }
        )

    return (
        pd.DataFrame(leads),
        pd.DataFrame(policies),
        pd.DataFrame(claims),
        pd.DataFrame(renewals),
    )


def dirty_extracts(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    agents: pd.DataFrame,
    products: pd.DataFrame,
    leads: pd.DataFrame,
    policies: pd.DataFrame,
    claims: pd.DataFrame,
    renewals: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Write raw files that look like a messy operations extract."""
    raw_customers = customers.copy()
    raw_agents = agents.copy()
    raw_products = products.copy()
    raw_leads = leads.copy()
    raw_policies = policies.copy()
    raw_claims = claims.copy()
    raw_renewals = renewals.copy()

    # Mixed city spellings and whitespace.
    def messy_city(city: str) -> str:
        aliases = CITY_ALIASES.get(city)
        if aliases and rng.random() < 0.28:
            return _choice(rng, aliases)
        if rng.random() < 0.04:
            return f" {city} "
        return city

    raw_customers["city"] = raw_customers["city"].map(messy_city)
    raw_leads["city"] = raw_leads["city"].map(messy_city)
    raw_policies["city"] = raw_policies["city"].map(messy_city)

    # Missing ages and mixed gender labels.
    miss_idx = rng.choice(raw_customers.index, size=int(0.035 * len(raw_customers)), replace=False)
    raw_customers.loc[miss_idx, "age"] = np.nan
    gender_map_idx = rng.choice(raw_customers.index, size=int(0.12 * len(raw_customers)), replace=False)
    raw_customers.loc[gender_map_idx, "gender"] = raw_customers.loc[gender_map_idx, "gender"].map(
        {"Male": "M", "Female": "F"}
    )

    # Product names with extra spaces / casing issues.
    raw_products["product_name"] = raw_products["product_name"].map(
        lambda x: f" {x} " if rng.random() < 0.4 else x
    )
    raw_leads["lead_source"] = raw_leads["lead_source"].map(
        lambda x: x.lower() if rng.random() < 0.08 else x
    )

    # Duplicate a slice of leads (same lead_id, later extract).
    dupes = raw_leads.sample(n=120, random_state=SEED).copy()
    raw_leads = pd.concat([raw_leads, dupes], ignore_index=True)

    # Currency strings and mixed date formats.
    raw_policies["annual_premium_inr"] = raw_policies["annual_premium_inr"].map(
        lambda v: f"₹{v:,.2f}" if rng.random() < 0.55 else v
    )
    raw_claims["claimed_amount_inr"] = raw_claims["claimed_amount_inr"].map(
        lambda v: f"{v:,.2f}" if rng.random() < 0.40 else v
    )
    raw_claims["claim_status"] = raw_claims["claim_status"].map(
        lambda x: x.lower() if rng.random() < 0.15 else x
    )

    def maybe_dmy(date_str: str) -> str:
        if rng.random() < 0.18:
            ts = pd.Timestamp(date_str)
            return ts.strftime("%d/%m/%Y")
        return date_str

    raw_policies["issue_date"] = raw_policies["issue_date"].map(maybe_dmy)
    raw_claims["claim_date"] = raw_claims["claim_date"].map(maybe_dmy)

    # A handful of orphan claims with unknown policy ids, to be dropped in cleaning.
    orphans = []
    for j in range(1, 7):
        orphans.append(
            {
                "claim_id": f"CLM9{j:04d}",
                "policy_id": f"POLX{j:04d}",
                "claim_date": "2024-06-15",
                "claim_type": "Own damage",
                "claimed_amount_inr": 12000 + j * 500,
                "settled_amount_inr": 0,
                "claim_status": "Pending",
                "reported_within_days": 2,
                "settlement_days": np.nan,
                "is_cashless": 0,
            }
        )
    raw_claims = pd.concat([raw_claims, pd.DataFrame(orphans)], ignore_index=True)

    return {
        "agents": raw_agents,
        "customers": raw_customers,
        "products": raw_products,
        "leads": raw_leads,
        "policies": raw_policies,
        "claims": raw_claims,
        "renewals": raw_renewals,
    }


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    products = build_products()
    agents = build_agents(rng)
    customers = build_customers(rng)
    leads, policies, claims, renewals = build_leads_policies_claims_renewals(rng, customers, agents)
    raw = dirty_extracts(rng, customers, agents, products, leads, policies, claims, renewals)

    for name, frame in raw.items():
        path = RAW_DIR / f"{name}.csv"
        frame.to_csv(path, index=False)
        print(f"Wrote {path.relative_to(ROOT)}  ({len(frame):,} rows)")

    readme = RAW_DIR / "README.md"
    readme.write_text(
        "# Raw extract\n\n"
        "These CSVs are **synthetic**. They were generated by `python/generate_data.py` "
        f"with seed `{SEED}`.\n\n"
        "They include realistic mess: mixed city names, currency symbols, duplicate leads, "
        "missing ages, mixed date formats, and a few orphan claim rows.\n"
        "Run `python/clean_validate.py` to produce `data/cleaned/`.\n",
        encoding="utf-8",
    )
    print("Raw generation complete.")


if __name__ == "__main__":
    main()

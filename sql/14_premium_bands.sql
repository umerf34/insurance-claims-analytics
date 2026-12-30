-- 14. Policy count and claim ratio by premium band
-- Business question: Do higher-premium policies have a different claim ratio?
-- Techniques: CASE, JOINs, aggregations.

WITH banded AS (
    SELECT
        p.policy_id,
        p.annual_premium_inr,
        CASE
            WHEN p.annual_premium_inr < 10000 THEN '1. Under 10k'
            WHEN p.annual_premium_inr < 25000 THEN '2. 10k-25k'
            WHEN p.annual_premium_inr < 50000 THEN '3. 25k-50k'
            ELSE '4. 50k+'
        END AS premium_band
    FROM policies AS p
),
claim_settled AS (
    SELECT
        policy_id,
        SUM(settled_amount_inr) AS settled_inr
    FROM claims
    GROUP BY policy_id
)
SELECT
    b.premium_band,
    COUNT(*) AS policies,
    ROUND(SUM(b.annual_premium_inr), 2) AS written_premium_inr,
    ROUND(AVG(b.annual_premium_inr), 2) AS avg_premium_inr,
    ROUND(SUM(COALESCE(cs.settled_inr, 0)), 2) AS settled_claims_inr,
    ROUND(
        100.0 * SUM(COALESCE(cs.settled_inr, 0)) / SUM(b.annual_premium_inr),
        2
    ) AS claim_ratio_pct
FROM banded AS b
LEFT JOIN claim_settled AS cs
    ON b.policy_id = cs.policy_id
GROUP BY b.premium_band
ORDER BY b.premium_band;

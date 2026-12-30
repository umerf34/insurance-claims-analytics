-- 02. Claim ratio by product line and city
-- Business question: Where is claims cost high relative to premium?
-- Techniques: JOINs, aggregations, CASE.
-- Claim ratio = settled claims / written premium. Pending claims contribute 0 settled amount.

WITH policy_premium AS (
    SELECT
        p.policy_id,
        p.city,
        pr.product_line,
        p.annual_premium_inr
    FROM policies AS p
    JOIN products AS pr
        ON p.product_id = pr.product_id
),
claim_settled AS (
    SELECT
        policy_id,
        SUM(settled_amount_inr) AS settled_inr,
        COUNT(*) AS claim_count
    FROM claims
    GROUP BY policy_id
)
SELECT
    pp.product_line,
    pp.city,
    COUNT(*) AS policies,
    ROUND(SUM(pp.annual_premium_inr), 2) AS written_premium_inr,
    ROUND(SUM(COALESCE(cs.settled_inr, 0)), 2) AS settled_claims_inr,
    SUM(COALESCE(cs.claim_count, 0)) AS claims,
    ROUND(
        100.0 * SUM(COALESCE(cs.settled_inr, 0)) / SUM(pp.annual_premium_inr),
        2
    ) AS claim_ratio_pct,
    CASE
        WHEN 100.0 * SUM(COALESCE(cs.settled_inr, 0)) / SUM(pp.annual_premium_inr) >= 80
            THEN 'High'
        WHEN 100.0 * SUM(COALESCE(cs.settled_inr, 0)) / SUM(pp.annual_premium_inr) >= 50
            THEN 'Watch'
        ELSE 'Stable'
    END AS claim_ratio_band
FROM policy_premium AS pp
LEFT JOIN claim_settled AS cs
    ON pp.policy_id = cs.policy_id
GROUP BY pp.product_line, pp.city
HAVING COUNT(*) >= 20
ORDER BY claim_ratio_pct DESC, pp.product_line, pp.city;

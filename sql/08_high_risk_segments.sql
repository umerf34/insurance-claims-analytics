-- 08. High-risk customer segments
-- Business question: Which age / smoker / product groups generate the highest claim ratio?
-- Techniques: CTE, CASE, JOINs, aggregations.

WITH policy_features AS (
    SELECT
        p.policy_id,
        p.annual_premium_inr,
        pr.product_line,
        CASE
            WHEN c.age < 30 THEN '21-29'
            WHEN c.age < 40 THEN '30-39'
            WHEN c.age < 50 THEN '40-49'
            ELSE '50+'
        END AS age_band,
        CASE WHEN c.smoker_flag = 1 THEN 'Smoker' ELSE 'Non-smoker' END AS smoker_group
    FROM policies AS p
    JOIN customers AS c
        ON p.customer_id = c.customer_id
    JOIN products AS pr
        ON p.product_id = pr.product_id
),
claim_settled AS (
    SELECT
        policy_id,
        SUM(settled_amount_inr) AS settled_inr
    FROM claims
    GROUP BY policy_id
)
SELECT
    pf.product_line,
    pf.age_band,
    pf.smoker_group,
    COUNT(*) AS policies,
    ROUND(SUM(pf.annual_premium_inr), 2) AS written_premium_inr,
    ROUND(SUM(COALESCE(cs.settled_inr, 0)), 2) AS settled_claims_inr,
    ROUND(
        100.0 * SUM(COALESCE(cs.settled_inr, 0)) / SUM(pf.annual_premium_inr),
        2
    ) AS claim_ratio_pct
FROM policy_features AS pf
LEFT JOIN claim_settled AS cs
    ON pf.policy_id = cs.policy_id
GROUP BY pf.product_line, pf.age_band, pf.smoker_group
HAVING COUNT(*) >= 25
ORDER BY claim_ratio_pct DESC;

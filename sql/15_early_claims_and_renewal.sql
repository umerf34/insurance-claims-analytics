-- 15. Early claims and first-year renewal
-- Business question: Are policies with a claim in the first 30 days less likely to renew?
-- Techniques: CTE, JOINs, CASE, aggregations, subquery.

WITH first_claim AS (
    SELECT
        policy_id,
        MIN(claim_date) AS first_claim_date
    FROM claims
    GROUP BY policy_id
),
renewal_flags AS (
    SELECT
        r.policy_id,
        r.renewed_flag,
        p.start_date,
        fc.first_claim_date,
        CASE
            WHEN fc.first_claim_date IS NULL THEN 'No claim'
            WHEN julianday(fc.first_claim_date) - julianday(p.start_date) <= 30 THEN 'Claim within 30 days'
            ELSE 'Claim after 30 days'
        END AS claim_timing
    FROM renewals AS r
    JOIN policies AS p
        ON r.policy_id = p.policy_id
    LEFT JOIN first_claim AS fc
        ON r.policy_id = fc.policy_id
)
SELECT
    claim_timing,
    COUNT(*) AS policies_due,
    SUM(renewed_flag) AS renewed,
    ROUND(100.0 * SUM(renewed_flag) / COUNT(*), 2) AS renewal_rate_pct,
    ROUND(
        100.0 * COUNT(*) / (SELECT COUNT(*) FROM renewal_flags),
        2
    ) AS share_of_renewal_book_pct
FROM renewal_flags
GROUP BY claim_timing
ORDER BY renewal_rate_pct ASC;

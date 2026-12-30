-- 12. Customers holding more than one product line
-- Business question: How common is cross-sell, and do multi-line customers renew differently?
-- Techniques: CTE, subquery, JOINs, CASE.

WITH customer_lines AS (
    SELECT
        p.customer_id,
        COUNT(DISTINCT pr.product_line) AS product_lines_held,
        COUNT(*) AS policies_held,
        SUM(p.annual_premium_inr) AS total_premium_inr
    FROM policies AS p
    JOIN products AS pr
        ON p.product_id = pr.product_id
    GROUP BY p.customer_id
),
renewal_outcome AS (
    SELECT
        p.customer_id,
        AVG(r.renewed_flag) AS renewal_rate
    FROM renewals AS r
    JOIN policies AS p
        ON r.policy_id = p.policy_id
    GROUP BY p.customer_id
)
SELECT
    CASE
        WHEN cl.product_lines_held = 1 THEN 'Single product line'
        ELSE 'Multi product line'
    END AS customer_type,
    COUNT(*) AS customers,
    ROUND(AVG(cl.policies_held), 2) AS avg_policies,
    ROUND(AVG(cl.total_premium_inr), 2) AS avg_premium_inr,
    ROUND(100.0 * AVG(ro.renewal_rate), 2) AS avg_renewal_rate_pct
FROM customer_lines AS cl
LEFT JOIN renewal_outcome AS ro
    ON cl.customer_id = ro.customer_id
GROUP BY CASE
    WHEN cl.product_lines_held = 1 THEN 'Single product line'
    ELSE 'Multi product line'
END
ORDER BY customers DESC;

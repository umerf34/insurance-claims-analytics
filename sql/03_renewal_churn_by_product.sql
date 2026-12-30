-- 03. Renewal and lapse rate by product
-- Business question: Which products keep customers at the first renewal?
-- Techniques: JOINs, aggregations, CASE.
-- Only policies whose first term has ended appear in the renewals table.

SELECT
    pr.product_line,
    pr.product_name,
    COUNT(*) AS policies_due,
    SUM(r.renewed_flag) AS renewed,
    SUM(CASE WHEN r.renewed_flag = 0 THEN 1 ELSE 0 END) AS lapsed,
    ROUND(100.0 * SUM(r.renewed_flag) / COUNT(*), 2) AS renewal_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN r.renewed_flag = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS lapse_rate_pct,
    ROUND(AVG(r.premium_change_pct), 2) AS avg_premium_change_pct
FROM renewals AS r
JOIN policies AS p
    ON r.policy_id = p.policy_id
JOIN products AS pr
    ON p.product_id = pr.product_id
GROUP BY pr.product_line, pr.product_name
ORDER BY renewal_rate_pct ASC;

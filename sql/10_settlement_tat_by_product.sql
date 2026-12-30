-- 10. Claim settlement turnaround by product line
-- Business question: How long do settled claims take, and does TAT differ by product?
-- Techniques: JOINs, aggregations, CASE.
-- Pending claims are excluded because they do not yet have a settlement duration.

SELECT
    pr.product_line,
    COUNT(*) AS settled_claims,
    ROUND(AVG(c.settlement_days), 1) AS avg_settlement_days,
    ROUND(MIN(c.settlement_days), 1) AS min_settlement_days,
    ROUND(MAX(c.settlement_days), 1) AS max_settlement_days,
    SUM(CASE WHEN c.settlement_days > 21 THEN 1 ELSE 0 END) AS claims_over_21_days,
    ROUND(
        100.0 * SUM(CASE WHEN c.settlement_days > 21 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS pct_over_21_days
FROM claims AS c
JOIN policies AS p
    ON c.policy_id = p.policy_id
JOIN products AS pr
    ON p.product_id = pr.product_id
WHERE c.settlement_days IS NOT NULL
GROUP BY pr.product_line
ORDER BY avg_settlement_days DESC;

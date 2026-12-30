-- 09. Claims larger than the city average
-- Business question: Which individual claims sit well above the typical settled amount in that city?
-- Techniques: subquery, JOINs.
-- Useful as a watch-list for large-loss review, not as a fraud label.

SELECT
    c.claim_id,
    c.policy_id,
    p.city,
    pr.product_line,
    c.claim_type,
    c.claim_status,
    ROUND(c.settled_amount_inr, 2) AS settled_amount_inr,
    ROUND(city_avg.avg_settled_inr, 2) AS city_avg_settled_inr,
    ROUND(c.settled_amount_inr / city_avg.avg_settled_inr, 2) AS times_city_avg
FROM claims AS c
JOIN policies AS p
    ON c.policy_id = p.policy_id
JOIN products AS pr
    ON p.product_id = pr.product_id
JOIN (
    SELECT
        p2.city,
        AVG(c2.settled_amount_inr) AS avg_settled_inr
    FROM claims AS c2
    JOIN policies AS p2
        ON c2.policy_id = p2.policy_id
    WHERE c2.claim_status IN ('Approved', 'Partial')
    GROUP BY p2.city
) AS city_avg
    ON p.city = city_avg.city
WHERE c.claim_status IN ('Approved', 'Partial')
  AND c.settled_amount_inr > 2 * city_avg.avg_settled_inr
ORDER BY times_city_avg DESC
LIMIT 25;

-- 06. Monthly written premium and running total
-- Business question: How did issued premium build over 2023-2025?
-- Techniques: aggregations, running total window function.

WITH monthly AS (
    SELECT
        strftime('%Y-%m', issue_date) AS issue_month,
        COUNT(*) AS policies_issued,
        ROUND(SUM(annual_premium_inr), 2) AS written_premium_inr
    FROM policies
    GROUP BY strftime('%Y-%m', issue_date)
)
SELECT
    issue_month,
    policies_issued,
    written_premium_inr,
    ROUND(
        SUM(written_premium_inr) OVER (
            ORDER BY issue_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ),
        2
    ) AS running_premium_inr
FROM monthly
ORDER BY issue_month;

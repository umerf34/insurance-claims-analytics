-- 07. Month-on-month premium change
-- Business question: In which months did issued premium jump or drop versus the previous month?
-- Techniques: CTE, LAG window function, CASE.

WITH monthly AS (
    SELECT
        strftime('%Y-%m', issue_date) AS issue_month,
        SUM(annual_premium_inr) AS written_premium_inr
    FROM policies
    GROUP BY strftime('%Y-%m', issue_date)
)
SELECT
    issue_month,
    ROUND(written_premium_inr, 2) AS written_premium_inr,
    ROUND(LAG(written_premium_inr) OVER (ORDER BY issue_month), 2) AS prev_month_premium_inr,
    ROUND(
        written_premium_inr - LAG(written_premium_inr) OVER (ORDER BY issue_month),
        2
    ) AS mom_change_inr,
    ROUND(
        100.0 * (written_premium_inr - LAG(written_premium_inr) OVER (ORDER BY issue_month))
        / LAG(written_premium_inr) OVER (ORDER BY issue_month),
        2
    ) AS mom_change_pct,
    CASE
        WHEN LAG(written_premium_inr) OVER (ORDER BY issue_month) IS NULL THEN 'Baseline'
        WHEN written_premium_inr > LAG(written_premium_inr) OVER (ORDER BY issue_month) THEN 'Up'
        WHEN written_premium_inr < LAG(written_premium_inr) OVER (ORDER BY issue_month) THEN 'Down'
        ELSE 'Flat'
    END AS mom_direction
FROM monthly
ORDER BY issue_month;

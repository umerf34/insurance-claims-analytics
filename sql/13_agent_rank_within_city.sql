-- 13. Agent rank within each city
-- Business question: Who is the top premium writer in each city?
-- Techniques: JOINs, aggregations, RANK partitioned by city.
-- The outer query keeps the top 3 agents per city. SQLite cannot filter a
-- window function in the same SELECT WHERE clause, so RANK is applied first.

WITH agent_city AS (
    SELECT
        a.city,
        a.agent_id,
        a.agent_name,
        a.channel,
        COUNT(p.policy_id) AS policies_issued,
        ROUND(SUM(p.annual_premium_inr), 2) AS written_premium_inr
    FROM agents AS a
    JOIN policies AS p
        ON a.agent_id = p.agent_id
    GROUP BY a.city, a.agent_id, a.agent_name, a.channel
),
ranked AS (
    SELECT
        city,
        RANK() OVER (PARTITION BY city ORDER BY written_premium_inr DESC) AS city_rank,
        agent_id,
        agent_name,
        channel,
        policies_issued,
        written_premium_inr
    FROM agent_city
)
SELECT
    city,
    city_rank,
    agent_id,
    agent_name,
    channel,
    policies_issued,
    written_premium_inr
FROM ranked
WHERE city_rank <= 3
ORDER BY city, city_rank;

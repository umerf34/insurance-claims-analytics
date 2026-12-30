-- 05. Top agents by issued premium
-- Business question: Which agents write the most premium, and how do they rank overall?
-- Techniques: JOINs, aggregations, RANK window function.

WITH agent_book AS (
    SELECT
        a.agent_id,
        a.agent_name,
        a.city,
        a.channel,
        COUNT(p.policy_id) AS policies_issued,
        ROUND(SUM(p.annual_premium_inr), 2) AS written_premium_inr,
        ROUND(AVG(p.annual_premium_inr), 2) AS avg_premium_inr
    FROM agents AS a
    JOIN policies AS p
        ON a.agent_id = p.agent_id
    GROUP BY a.agent_id, a.agent_name, a.city, a.channel
)
SELECT
    RANK() OVER (ORDER BY written_premium_inr DESC) AS premium_rank,
    agent_id,
    agent_name,
    city,
    channel,
    policies_issued,
    written_premium_inr,
    avg_premium_inr
FROM agent_book
ORDER BY premium_rank, agent_id
LIMIT 15;

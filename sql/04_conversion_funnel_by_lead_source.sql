-- 04. Conversion funnel by lead source
-- Business question: Which acquisition channels turn leads into issued policies?
-- Techniques: CTE, CASE, aggregations.
-- Funnel stages are stored as the furthest stage reached, so later stages include earlier ones.

WITH funnel AS (
    SELECT
        lead_source,
        COUNT(*) AS leads,
        SUM(CASE WHEN funnel_stage IN ('Quote Generated', 'Proposal Submitted', 'Policy Issued') THEN 1 ELSE 0 END) AS reached_quote,
        SUM(CASE WHEN funnel_stage IN ('Proposal Submitted', 'Policy Issued') THEN 1 ELSE 0 END) AS reached_proposal,
        SUM(CASE WHEN funnel_stage = 'Policy Issued' THEN 1 ELSE 0 END) AS issued,
        ROUND(AVG(CASE WHEN converted_flag = 1 THEN days_to_convert END), 1) AS avg_days_to_convert
    FROM leads
    GROUP BY lead_source
)
SELECT
    lead_source,
    leads,
    reached_quote,
    reached_proposal,
    issued,
    ROUND(100.0 * reached_quote / leads, 2) AS lead_to_quote_pct,
    ROUND(100.0 * reached_proposal / NULLIF(reached_quote, 0), 2) AS quote_to_proposal_pct,
    ROUND(100.0 * issued / NULLIF(reached_proposal, 0), 2) AS proposal_to_issue_pct,
    ROUND(100.0 * issued / leads, 2) AS lead_to_policy_pct,
    avg_days_to_convert
FROM funnel
ORDER BY lead_to_policy_pct DESC;

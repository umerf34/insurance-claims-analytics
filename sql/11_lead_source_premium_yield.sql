-- 11. Premium yield by lead source
-- Business question: After conversion, which channels produce the most written premium per lead?
-- Techniques: CTE, LEFT JOIN, aggregations.
-- This is a simple yield metric, not a full marketing ROI (media cost is not in the dataset).

WITH source_leads AS (
    SELECT
        lead_source,
        COUNT(*) AS leads,
        SUM(converted_flag) AS issued_policies
    FROM leads
    GROUP BY lead_source
),
source_premium AS (
    SELECT
        l.lead_source,
        SUM(p.annual_premium_inr) AS written_premium_inr
    FROM leads AS l
    JOIN policies AS p
        ON l.policy_id = p.policy_id
    WHERE l.converted_flag = 1
    GROUP BY l.lead_source
)
SELECT
    sl.lead_source,
    sl.leads,
    sl.issued_policies,
    ROUND(100.0 * sl.issued_policies / sl.leads, 2) AS conversion_rate_pct,
    ROUND(COALESCE(sp.written_premium_inr, 0), 2) AS written_premium_inr,
    ROUND(COALESCE(sp.written_premium_inr, 0) / sl.leads, 2) AS premium_per_lead_inr,
    ROUND(
        COALESCE(sp.written_premium_inr, 0) / NULLIF(sl.issued_policies, 0),
        2
    ) AS avg_premium_per_policy_inr
FROM source_leads AS sl
LEFT JOIN source_premium AS sp
    ON sl.lead_source = sp.lead_source
ORDER BY premium_per_lead_inr DESC;

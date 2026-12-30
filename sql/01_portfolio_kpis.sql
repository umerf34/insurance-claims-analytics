-- 01. Portfolio snapshot
-- Business question: What is the overall size of the book, and what are the headline KPIs?
-- Techniques: aggregations, CASE, scalar subqueries.

SELECT
    (SELECT COUNT(*) FROM leads) AS total_leads,
    (SELECT COUNT(*) FROM policies) AS policies_issued,
    ROUND(
        100.0 * (SELECT COUNT(*) FROM policies) / (SELECT COUNT(*) FROM leads),
        2
    ) AS conversion_rate_pct,
    ROUND((SELECT SUM(annual_premium_inr) FROM policies), 2) AS written_premium_inr,
    ROUND((SELECT SUM(settled_amount_inr) FROM claims), 2) AS settled_claims_inr,
    ROUND(
        100.0 * (SELECT SUM(settled_amount_inr) FROM claims)
        / (SELECT SUM(annual_premium_inr) FROM policies),
        2
    ) AS claim_ratio_pct,
    (SELECT COUNT(*) FROM renewals) AS policies_due_for_renewal,
    ROUND(
        100.0 * (SELECT SUM(renewed_flag) FROM renewals) / (SELECT COUNT(*) FROM renewals),
        2
    ) AS renewal_rate_pct,
    ROUND(
        100.0 - 100.0 * (SELECT SUM(renewed_flag) FROM renewals) / (SELECT COUNT(*) FROM renewals),
        2
    ) AS lapse_rate_pct;

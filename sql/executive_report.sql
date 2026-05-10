-- executive_report.sql
-- Single query that produces the full executive summary
-- Designed to be understood by non-technical senior leaders
-- One row = one trust = complete picture

SELECT
    w.trust_name                                AS "Trust",
    w.region                                    AS "Region",

    -- Performance with plain English labels
    ROUND(AVG(w.vacancy_rate_pct), 1)  || '%'  AS "Vacancy Rate",
    ROUND(AVG(w.sickness_rate_pct), 1) || '%'  AS "Sickness Rate",
    ROUND(AVG(a.four_hour_target_pct), 1) || '%' AS "A&E 4hr Performance",
    ROUND(AVG(b.occupancy_rate_pct), 1) || '%' AS "Bed Occupancy",
    ROUND(AVG(b.avg_length_of_stay), 1)        AS "Avg Length of Stay (days)",

    -- Traffic light ratings
    CASE
        WHEN AVG(w.vacancy_rate_pct) <= 5  THEN 'GREEN'
        WHEN AVG(w.vacancy_rate_pct) <= 8  THEN 'AMBER'
        ELSE 'RED'
    END                                         AS "Vacancy RAG",

    CASE
        WHEN AVG(a.four_hour_target_pct) >= 95 THEN 'GREEN'
        WHEN AVG(a.four_hour_target_pct) >= 85 THEN 'AMBER'
        ELSE 'RED'
    END                                         AS "A&E RAG",

    CASE
        WHEN AVG(b.occupancy_rate_pct) <= 85 THEN 'GREEN'
        WHEN AVG(b.occupancy_rate_pct) <= 92 THEN 'AMBER'
        ELSE 'RED'
    END                                         AS "Occupancy RAG"

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period
GROUP BY w.trust_name, w.region
ORDER BY w.region, w.trust_name;
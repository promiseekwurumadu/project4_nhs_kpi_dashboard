-- kpi_queries.sql
-- Core analytical queries for the NHS KPI Dashboard
-- Each query answers a specific business question
-- These can be run directly in any SQL tool
-- (PostgreSQL, SQL Server, DBeaver, Azure Data Studio)

-- ── QUERY 1: TRUST LEVEL KPI SCORECARD ───────────────────────────
-- Answers: How is each trust performing across all key metrics?
-- This is the foundation of any executive dashboard

SELECT
    w.trust_name,
    w.region,
    w.trust_type,

    -- Workforce metrics (average across all months)
    ROUND(AVG(w.vacancy_rate_pct), 1)      AS avg_vacancy_rate,
    ROUND(AVG(w.nursing_vacancy_pct), 1)   AS avg_nursing_vacancy,
    ROUND(AVG(w.sickness_rate_pct), 1)     AS avg_sickness_rate,
    ROUND(AVG(w.agency_rate_pct), 1)       AS avg_agency_rate,

    -- Operational metrics
    ROUND(AVG(a.four_hour_target_pct), 1)  AS avg_ae_performance,
    ROUND(AVG(b.occupancy_rate_pct), 1)    AS avg_bed_occupancy,
    ROUND(AVG(b.avg_length_of_stay), 1)    AS avg_length_of_stay,

    -- Volume metrics
    SUM(a.total_attendances)               AS total_ae_attendances,
    SUM(w.vacancies)                       AS total_vacancies

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period
GROUP BY
    w.trust_name,
    w.region,
    w.trust_type
ORDER BY
    avg_vacancy_rate DESC;


-- ── QUERY 2: MONTHLY TREND ANALYSIS ──────────────────────────────
-- Answers: How is performance changing over time nationally?
-- Essential for identifying whether things are getting better or worse

SELECT
    w.period,
    COUNT(DISTINCT w.trust_name)            AS trusts_reporting,

    -- National averages per month
    ROUND(AVG(w.vacancy_rate_pct), 1)       AS national_avg_vacancy,
    ROUND(AVG(w.sickness_rate_pct), 1)      AS national_avg_sickness,
    ROUND(AVG(a.four_hour_target_pct), 1)   AS national_avg_ae,
    ROUND(AVG(b.occupancy_rate_pct), 1)     AS national_avg_occupancy,

    -- Count trusts in RED zone each month
    SUM(CASE WHEN w.vacancy_rate_pct > 12     THEN 1 ELSE 0 END) AS trusts_red_vacancy,
    SUM(CASE WHEN a.four_hour_target_pct < 75 THEN 1 ELSE 0 END) AS trusts_red_ae,
    SUM(CASE WHEN b.occupancy_rate_pct > 95   THEN 1 ELSE 0 END) AS trusts_red_beds

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period
GROUP BY w.period
ORDER BY w.period;


-- ── QUERY 3: REGIONAL BENCHMARKING ───────────────────────────────
-- Answers: Which regions are performing best and worst?
-- Benchmarking = comparing against peers, not just a fixed target

SELECT
    w.region,
    COUNT(DISTINCT w.trust_name)            AS number_of_trusts,
    ROUND(AVG(w.vacancy_rate_pct), 1)       AS avg_vacancy_rate,
    ROUND(AVG(w.nursing_vacancy_pct), 1)    AS avg_nursing_vacancy,
    ROUND(AVG(w.sickness_rate_pct), 1)      AS avg_sickness_rate,
    ROUND(AVG(a.four_hour_target_pct), 1)   AS avg_ae_performance,
    ROUND(AVG(b.occupancy_rate_pct), 1)     AS avg_bed_occupancy,

    -- Rank regions by A&E performance
    -- RANK() is a window function — same in PostgreSQL and SQL Server
    RANK() OVER (
        ORDER BY AVG(a.four_hour_target_pct) DESC
    ) AS ae_performance_rank

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period
GROUP BY w.region
ORDER BY ae_performance_rank;


-- ── QUERY 4: WINTER PRESSURE IMPACT ANALYSIS ─────────────────────
-- Answers: How much worse does performance get in winter?
-- This is diagnostic analysis — not just describing what happened
-- but explaining WHY

SELECT
    CASE WHEN w.is_winter_month = 1
         THEN 'Winter (Dec-Mar)'
         ELSE 'Non-Winter'
    END                                      AS season,

    COUNT(*)                                 AS data_points,
    ROUND(AVG(a.four_hour_target_pct), 1)    AS avg_ae_performance,
    ROUND(AVG(b.occupancy_rate_pct), 1)      AS avg_bed_occupancy,
    ROUND(AVG(b.avg_length_of_stay), 1)      AS avg_length_of_stay,
    ROUND(AVG(w.sickness_rate_pct), 1)       AS avg_sickness_rate,

    -- Minimum performance (worst single month)
    ROUND(MIN(a.four_hour_target_pct), 1)    AS worst_ae_performance,
    ROUND(MAX(b.occupancy_rate_pct), 1)      AS worst_bed_occupancy

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period
GROUP BY w.is_winter_month
ORDER BY w.is_winter_month DESC;


-- ── QUERY 5: RISK FLAGGING ────────────────────────────────────────
-- Answers: Which trusts need immediate attention RIGHT NOW?
-- This is the query that goes to the CEO every Monday morning

SELECT
    w.trust_name,
    w.region,
    w.period,
    w.vacancy_rate_pct,
    w.sickness_rate_pct,
    a.four_hour_target_pct,
    b.occupancy_rate_pct,

    -- Count how many KPIs are in RED zone
    (
        CASE WHEN w.vacancy_rate_pct     > 12   THEN 1 ELSE 0 END +
        CASE WHEN w.sickness_rate_pct    > 7    THEN 1 ELSE 0 END +
        CASE WHEN a.four_hour_target_pct < 75   THEN 1 ELSE 0 END +
        CASE WHEN b.occupancy_rate_pct   > 95   THEN 1 ELSE 0 END
    )                                            AS red_kpi_count,

    -- Overall risk rating
    CASE
        WHEN (
            CASE WHEN w.vacancy_rate_pct     > 12 THEN 1 ELSE 0 END +
            CASE WHEN w.sickness_rate_pct    > 7  THEN 1 ELSE 0 END +
            CASE WHEN a.four_hour_target_pct < 75 THEN 1 ELSE 0 END +
            CASE WHEN b.occupancy_rate_pct   > 95 THEN 1 ELSE 0 END
        ) >= 3 THEN 'CRITICAL'
        WHEN (
            CASE WHEN w.vacancy_rate_pct     > 8  THEN 1 ELSE 0 END +
            CASE WHEN w.sickness_rate_pct    > 5  THEN 1 ELSE 0 END +
            CASE WHEN a.four_hour_target_pct < 85 THEN 1 ELSE 0 END +
            CASE WHEN b.occupancy_rate_pct   > 92 THEN 1 ELSE 0 END
        ) >= 2 THEN 'HIGH RISK'
        ELSE 'MONITOR'
    END                                          AS risk_rating

FROM workforce w
LEFT JOIN ae_performance a
       ON w.trust_name = a.trust_name
      AND w.period     = a.period
LEFT JOIN bed_occupancy b
       ON w.trust_name = b.trust_name
      AND w.period     = b.period

-- Only show the most recent month
WHERE w.period = (SELECT MAX(period) FROM workforce)

-- Only show trusts with at least one RED KPI
HAVING red_kpi_count > 0

ORDER BY red_kpi_count DESC, w.vacancy_rate_pct DESC;
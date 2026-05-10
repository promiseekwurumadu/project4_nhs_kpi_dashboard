-- create_tables.sql
-- Defines the structure of our NHS KPI database
-- These are the same CREATE TABLE statements we'd use
-- in PostgreSQL, SQL Server, or any enterprise database
-- The only difference from PostgreSQL is TEXT instead of VARCHAR
-- and no SERIAL — SQLite handles identity columns differently

-- ── WORKFORCE TABLE ───────────────────────────────────────────────
-- One row per trust per month
-- Tracks staffing levels, vacancies, sickness and agency use

CREATE TABLE IF NOT EXISTS workforce (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    period               TEXT NOT NULL,        -- format: YYYY-MM
    trust_name           TEXT NOT NULL,
    region               TEXT,
    trust_type           TEXT,
    total_posts          INTEGER,
    filled_posts         INTEGER,
    vacancies            INTEGER,
    vacancy_rate_pct     REAL,                 -- % of posts unfilled
    nursing_posts        INTEGER,
    nursing_vacancies    INTEGER,
    nursing_vacancy_pct  REAL,                 -- % of nursing posts unfilled
    sickness_rate_pct    REAL,                 -- % working days lost
    agency_rate_pct      REAL                  -- % shifts filled by agency
);

-- ── A&E PERFORMANCE TABLE ─────────────────────────────────────────
-- One row per trust per month
-- Tracks emergency department performance against NHS targets

CREATE TABLE IF NOT EXISTS ae_performance (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    period               TEXT NOT NULL,
    trust_name           TEXT NOT NULL,
    total_attendances    INTEGER,              -- total A&E visits
    four_hour_target_pct REAL,                -- % seen within 4 hours
    total_admissions     INTEGER,             -- patients admitted from A&E
    avg_wait_minutes     REAL,                -- average wait time
    is_winter_month      INTEGER              -- 1 = winter, 0 = not
);

-- ── BED OCCUPANCY TABLE ───────────────────────────────────────────
-- One row per trust per month
-- Tracks bed availability and patient flow

CREATE TABLE IF NOT EXISTS bed_occupancy (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    period               TEXT NOT NULL,
    trust_name           TEXT NOT NULL,
    available_beds       INTEGER,             -- total staffed beds
    occupied_beds        INTEGER,             -- beds with patients
    occupancy_rate_pct   REAL,               -- % of beds occupied
    avg_length_of_stay   REAL,               -- avg days per patient
    is_winter_month      INTEGER
);
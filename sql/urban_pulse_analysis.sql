-- ==========================================
-- URBAN PULSE
-- SQL ANALYSIS
-- ==========================================

USE urban_pulse;


-- 1. Total number of complaints

SELECT
    COUNT(*) AS total_complaints
FROM urban_pulse_data;


-- 2. Complaints by borough

SELECT
    borough,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY borough
ORDER BY total_complaints DESC;


-- 3. Top 10 complaint types

SELECT
    complaint_type,
    COUNT(*) AS complaint_count
FROM urban_pulse_data
GROUP BY complaint_type
ORDER BY complaint_count DESC
LIMIT 10;


-- 4. Complaints handled by each agency

SELECT
    agency,
    agency_name,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY agency, agency_name
ORDER BY total_complaints DESC;


-- 5. Complaint status distribution

SELECT
    status,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY status
ORDER BY total_complaints DESC;

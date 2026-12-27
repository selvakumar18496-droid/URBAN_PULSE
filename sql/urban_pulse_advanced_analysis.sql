-- ==========================================
-- URBAN PULSE
-- SQL ADVANCED ANALYSIS
-- ==========================================

USE urban_pulse;

-- 1. Average complaint resolution time
SELECT
    COUNT(resolution_hours) AS resolved_complaints,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours,
    ROUND(MIN(resolution_hours), 2) AS fastest_resolution_hours,
    ROUND(MAX(resolution_hours), 2) AS slowest_resolution_hours
FROM urban_pulse_data
WHERE resolution_hours IS NOT NULL
  AND resolution_hours >= 0;


-- 2. Average resolution time by borough
SELECT
    borough,
    COUNT(resolution_hours) AS resolved_complaints,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours
FROM urban_pulse_data
WHERE resolution_hours IS NOT NULL
  AND resolution_hours >= 0
GROUP BY borough
ORDER BY average_resolution_hours DESC;

-- 3. Average resolution time by complaint type
SELECT
    complaint_type,
    COUNT(resolution_hours) AS resolved_complaints,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours
FROM urban_pulse_data
WHERE resolution_hours IS NOT NULL
  AND resolution_hours >= 0
GROUP BY complaint_type
HAVING COUNT(resolution_hours) >= 100
ORDER BY average_resolution_hours DESC
LIMIT 10;

-- 4. Top 10 fastest-resolved complaint types
SELECT
    complaint_type,
    COUNT(resolution_hours) AS resolved_complaints,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours
FROM urban_pulse_data
WHERE resolution_hours IS NOT NULL
  AND resolution_hours >= 0
GROUP BY complaint_type
HAVING COUNT(resolution_hours) >= 100
ORDER BY average_resolution_hours ASC
LIMIT 10;

-- 5. Average resolution time by agency
SELECT
    agency,
    agency_name,
    COUNT(resolution_hours) AS resolved_complaints,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours
FROM urban_pulse_data
WHERE resolution_hours IS NOT NULL
  AND resolution_hours >= 0
GROUP BY agency, agency_name
HAVING COUNT(resolution_hours) >= 100
ORDER BY average_resolution_hours DESC;

-- 6. Unresolved complaints by borough
SELECT
    borough,
    COUNT(*) AS unresolved_complaints
FROM urban_pulse_data
WHERE status <> 'Closed'
GROUP BY borough
ORDER BY unresolved_complaints DESC;

-- 7. Unresolved complaints by agency
SELECT
    agency,
    agency_name,
    COUNT(*) AS unresolved_complaints
FROM urban_pulse_data
WHERE status <> 'Closed'
GROUP BY agency, agency_name
ORDER BY unresolved_complaints DESC;

-- 8. Unresolved complaint percentage by agency
SELECT
    agency,
    agency_name,
    COUNT(*) AS total_complaints,
    SUM(CASE
        WHEN status <> 'Closed' THEN 1
        ELSE 0
    END) AS unresolved_complaints,
    ROUND(
        SUM(CASE
            WHEN status <> 'Closed' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS unresolved_percentage
FROM urban_pulse_data
GROUP BY agency, agency_name
ORDER BY unresolved_percentage DESC;

-- 9. Unresolved complaints by complaint type
SELECT
    complaint_type,
    COUNT(*) AS unresolved_complaints
FROM urban_pulse_data
WHERE status <> 'Closed'
GROUP BY complaint_type
ORDER BY unresolved_complaints DESC
LIMIT 10;

-- 10. Complaint status distribution by borough
SELECT
    borough,
    status,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY borough, status
ORDER BY borough, total_complaints DESC;

-- 11. Complaints by day of the week
SELECT
    DAYNAME(created_date) AS day_of_week,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY DAYOFWEEK(created_date), DAYNAME(created_date)
ORDER BY DAYOFWEEK(created_date);

-- 12. Complaints by hour of the day
SELECT
    HOUR(created_date) AS complaint_hour,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY HOUR(created_date)
ORDER BY complaint_hour;

-- 13. Complaints by month
SELECT
    DATE_FORMAT(created_date, '%Y-%m') AS complaint_month,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY DATE_FORMAT(created_date, '%Y-%m')
ORDER BY complaint_month;

-- 14. Complaints by date
SELECT
    DATE(created_date) AS complaint_date,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
GROUP BY DATE(created_date)
ORDER BY total_complaints DESC;

-- 15. Overall complaint closure percentage
SELECT
    COUNT(*) AS total_complaints,
    SUM(CASE
        WHEN status = 'Closed' THEN 1
        ELSE 0
    END) AS closed_complaints,
    SUM(CASE
        WHEN status <> 'Closed' THEN 1
        ELSE 0
    END) AS unresolved_complaints,
    ROUND(
        SUM(CASE
            WHEN status = 'Closed' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS closure_percentage
FROM urban_pulse_data;

-- 16. Closure percentage by borough
SELECT
    borough,
    COUNT(*) AS total_complaints,
    SUM(CASE
        WHEN status = 'Closed' THEN 1
        ELSE 0
    END) AS closed_complaints,
    ROUND(
        SUM(CASE
            WHEN status = 'Closed' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS closure_percentage
FROM urban_pulse_data
GROUP BY borough
ORDER BY closure_percentage DESC;

-- 17. Closure percentage by complaint type
SELECT
    complaint_type,
    COUNT(*) AS total_complaints,
    SUM(CASE
        WHEN status = 'Closed' THEN 1
        ELSE 0
    END) AS closed_complaints,
    ROUND(
        SUM(CASE
            WHEN status = 'Closed' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS closure_percentage
FROM urban_pulse_data
GROUP BY complaint_type
HAVING COUNT(*) >= 100
ORDER BY closure_percentage ASC
LIMIT 10;

-- 18. Highest closure percentage by complaint type
SELECT
    complaint_type,
    COUNT(*) AS total_complaints,
    SUM(CASE
        WHEN status = 'Closed' THEN 1
        ELSE 0
    END) AS closed_complaints,
    ROUND(
        SUM(CASE
            WHEN status = 'Closed' THEN 1
            ELSE 0
        END) * 100.0 / COUNT(*),
        2
    ) AS closure_percentage
FROM urban_pulse_data
GROUP BY complaint_type
HAVING COUNT(*) >= 100
ORDER BY closure_percentage DESC
LIMIT 10;

-- 19. Top 10 ZIP codes by complaint volume

SELECT
    incident_zip,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
WHERE incident_zip IS NOT NULL
GROUP BY incident_zip
ORDER BY total_complaints DESC
LIMIT 10;

-- 20. Top 10 community boards by complaint volume

SELECT
    community_board,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
WHERE community_board IS NOT NULL
GROUP BY community_board
ORDER BY total_complaints DESC
LIMIT 10;

-- 21. Top 5 complaint types in each borough

SELECT
    borough,
    complaint_type,
    total_complaints,
    complaint_rank
FROM (
    SELECT
        borough,
        complaint_type,
        COUNT(*) AS total_complaints,
        ROW_NUMBER() OVER (
            PARTITION BY borough
            ORDER BY COUNT(*) DESC
        ) AS complaint_rank
    FROM urban_pulse_data
    WHERE borough IS NOT NULL
      AND complaint_type IS NOT NULL
      AND borough <> 'Unspecified'
    GROUP BY borough, complaint_type
) AS ranked_complaints
WHERE complaint_rank <= 5
ORDER BY borough, complaint_rank;

-- 22. Valid and missing geographic coordinates by borough

SELECT
    borough,
    COUNT(*) AS total_complaints,

    SUM(
        CASE
            WHEN latitude IS NOT NULL
             AND longitude IS NOT NULL
            THEN 1
            ELSE 0
        END
    ) AS valid_coordinates,

    SUM(
        CASE
            WHEN latitude IS NULL
              OR longitude IS NULL
            THEN 1
            ELSE 0
        END
    ) AS missing_coordinates,

    ROUND(
        SUM(
            CASE
                WHEN latitude IS NOT NULL
                 AND longitude IS NOT NULL
                THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS coordinate_coverage_percentage

FROM urban_pulse_data
WHERE borough IS NOT NULL
GROUP BY borough
ORDER BY coordinate_coverage_percentage DESC;

-- 23. Validate geographic coordinates

SELECT
    COUNT(*) AS total_records,

    SUM(
        CASE
            WHEN latitude IS NOT NULL
             AND longitude IS NOT NULL
            THEN 1 ELSE 0
        END
    ) AS records_with_coordinates,

    SUM(
        CASE
            WHEN latitude BETWEEN 40.4 AND 41.0
             AND longitude BETWEEN -74.3 AND -73.6
            THEN 1 ELSE 0
        END
    ) AS coordinates_within_nyc_bounds,

    SUM(
        CASE
            WHEN latitude IS NOT NULL
             AND longitude IS NOT NULL
             AND (
                 latitude NOT BETWEEN 40.4 AND 41.0
                 OR longitude NOT BETWEEN -74.3 AND -73.6
             )
            THEN 1 ELSE 0
        END
    ) AS coordinates_outside_nyc_bounds

FROM urban_pulse_data;

-- 24. Top 10 geographic complaint hotspots

SELECT
    ROUND(latitude, 3) AS latitude_area,
    ROUND(longitude, 3) AS longitude_area,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
WHERE latitude IS NOT NULL
  AND longitude IS NOT NULL
GROUP BY
    ROUND(latitude, 3),
    ROUND(longitude, 3)
ORDER BY total_complaints DESC
LIMIT 10;

-- 25. Complaint status distribution by borough

SELECT
    borough,
    status,
    COUNT(*) AS total_complaints
FROM urban_pulse_data
WHERE borough IS NOT NULL
GROUP BY borough, status
ORDER BY borough, total_complaints DESC;


USE urban_pulse;

-- URBAN PULSE
-- Additional analytical queries
-- MySQL 8.0

-- Check the latest dataset
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT unique_key) AS distinct_ids,
    MIN(created_date) AS earliest_created,
    MAX(created_date) AS latest_created
FROM urban_pulse_data_latest;


WITH valid_data AS (
    SELECT resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
),
ranked_data AS (
    SELECT
        resolution_hours,
        ROW_NUMBER() OVER (ORDER BY resolution_hours) AS row_num,
        COUNT(*) OVER () AS total_rows,
        NTILE(4) OVER (ORDER BY resolution_hours) AS quartile
    FROM valid_data
),
median_value AS (
    SELECT AVG(resolution_hours) AS median_hours
    FROM ranked_data
    WHERE row_num IN (
        FLOOR((total_rows + 1) / 2),
        FLOOR((total_rows + 2) / 2)
    )
),
quartile_values AS (
    SELECT
        AVG(CASE WHEN quartile = 1 THEN resolution_hours END) AS q1_approx,
        AVG(CASE WHEN quartile = 4 THEN resolution_hours END) AS q3_approx
    FROM ranked_data
)
SELECT
    COUNT(*) AS valid_records,
    ROUND(AVG(resolution_hours), 2) AS mean_hours,
    ROUND((SELECT median_hours FROM median_value), 2) AS median_hours,
    ROUND(STDDEV_POP(resolution_hours), 2) AS standard_deviation,
    ROUND(MIN(resolution_hours), 2) AS minimum_hours,
    ROUND(MAX(resolution_hours), 2) AS maximum_hours,
    ROUND((SELECT q1_approx FROM quartile_values), 2) AS q1_approx,
    ROUND((SELECT q3_approx FROM quartile_values), 2) AS q3_approx
FROM valid_data;

WITH valid_data AS (
    SELECT
        complaint_type,
        resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
      AND complaint_type IS NOT NULL
),
ranked_data AS (
    SELECT
        complaint_type,
        resolution_hours,
        ROW_NUMBER() OVER (
            PARTITION BY complaint_type
            ORDER BY resolution_hours
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY complaint_type
        ) AS total_rows
    FROM valid_data
),
category_medians AS (
    SELECT
        complaint_type,
        COUNT(*) AS valid_records,
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((total_rows + 1) / 2),
                    FLOOR((total_rows + 2) / 2)
                )
                THEN resolution_hours
            END
        ) AS median_resolution_hours
    FROM ranked_data
    GROUP BY complaint_type
)
SELECT
    complaint_type,
    valid_records,
    ROUND(median_resolution_hours, 2) AS median_resolution_hours
FROM category_medians
WHERE valid_records >= 100
ORDER BY median_resolution_hours DESC;

WITH valid_data AS (
    SELECT
        agency_name,
        resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
      AND agency_name IS NOT NULL
),
ranked_data AS (
    SELECT
        agency_name,
        resolution_hours,
        ROW_NUMBER() OVER (
            PARTITION BY agency_name
            ORDER BY resolution_hours
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY agency_name
        ) AS total_rows
    FROM valid_data
),
agency_medians AS (
    SELECT
        agency_name,
        COUNT(*) AS valid_records,
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((total_rows + 1) / 2),
                    FLOOR((total_rows + 2) / 2)
                )
                THEN resolution_hours
            END
        ) AS median_resolution_hours
    FROM ranked_data
    GROUP BY agency_name
)
SELECT
    agency_name,
    valid_records,
    ROUND(median_resolution_hours, 2) AS median_resolution_hours
FROM agency_medians
WHERE valid_records >= 100
ORDER BY median_resolution_hours DESC;

WITH valid_data AS (
    SELECT resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
),
quartile_data AS (
    SELECT
        resolution_hours,
        NTILE(4) OVER (ORDER BY resolution_hours) AS quartile
    FROM valid_data
),
quartile_limits AS (
    SELECT
        AVG(CASE WHEN quartile = 1 THEN resolution_hours END) AS q1,
        AVG(CASE WHEN quartile = 4 THEN resolution_hours END) AS q3
    FROM quartile_data
),
iqr_limits AS (
    SELECT
        q1,
        q3,
        q3 - q1 AS iqr,
        q1 - 1.5 * (q3 - q1) AS lower_limit,
        q3 + 1.5 * (q3 - q1) AS upper_limit
    FROM quartile_limits
)
SELECT
    COUNT(*) AS valid_records,
    ROUND(q1, 2) AS q1_approx,
    ROUND(q3, 2) AS q3_approx,
    ROUND(iqr, 2) AS iqr_approx,
    ROUND(lower_limit, 2) AS lower_boundary,
    ROUND(upper_limit, 2) AS upper_boundary,
    SUM(
        CASE
            WHEN resolution_hours < lower_limit
              OR resolution_hours > upper_limit
            THEN 1
            ELSE 0
        END
    ) AS outlier_records,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN resolution_hours < lower_limit
                  OR resolution_hours > upper_limit
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS outlier_percentage
FROM valid_data
CROSS JOIN iqr_limits
GROUP BY
    q1, q3, iqr, lower_limit, upper_limit;


WITH valid_data AS (
    SELECT resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
),
statistics AS (
    SELECT
        COUNT(*) AS valid_records,
        AVG(resolution_hours) AS mean_hours,
        STDDEV_POP(resolution_hours) AS std_dev
    FROM valid_data
)
SELECT
    s.valid_records,
    ROUND(s.mean_hours, 2) AS mean_hours,
    ROUND(s.std_dev, 2) AS standard_deviation,

    ROUND(
        AVG(POWER(v.resolution_hours - s.mean_hours, 3))
        / NULLIF(POWER(s.std_dev, 3), 0),
        2
    ) AS skewness,

    ROUND(
        AVG(POWER(v.resolution_hours - s.mean_hours, 4))
        / NULLIF(POWER(s.std_dev, 4), 0) - 3,
        2
    ) AS excess_kurtosis

FROM valid_data v
CROSS JOIN statistics s
GROUP BY
    s.valid_records,
    s.mean_hours,
    s.std_dev;

    WITH category_volume AS (
    SELECT
        complaint_type,
        COUNT(*) AS total_requests
    FROM urban_pulse_data_latest
    WHERE complaint_type IS NOT NULL
    GROUP BY complaint_type
),
valid_data AS (
    SELECT
        complaint_type,
        resolution_hours
    FROM urban_pulse_data_latest
    WHERE resolution_hours IS NOT NULL
      AND resolution_hours >= 0
      AND complaint_type IS NOT NULL
),
ranked_data AS (
    SELECT
        complaint_type,
        resolution_hours,
        ROW_NUMBER() OVER (
            PARTITION BY complaint_type
            ORDER BY resolution_hours
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY complaint_type
        ) AS total_rows
    FROM valid_data
),
category_medians AS (
    SELECT
        complaint_type,
        COUNT(*) AS valid_records,
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((total_rows + 1) / 2),
                    FLOOR((total_rows + 2) / 2)
                )
                THEN resolution_hours
            END
        ) AS median_resolution_hours
    FROM ranked_data
    GROUP BY complaint_type
),
combined_data AS (
    SELECT
        v.complaint_type,
        v.total_requests,
        m.valid_records,
        m.median_resolution_hours
    FROM category_volume v
    INNER JOIN category_medians m
        ON v.complaint_type = m.complaint_type
    WHERE m.valid_records >= 30
),
ranked_categories AS (
    SELECT
        *,
        NTILE(4) OVER (
            ORDER BY total_requests
        ) AS volume_quartile,
        NTILE(4) OVER (
            ORDER BY median_resolution_hours
        ) AS resolution_quartile
    FROM combined_data
)
SELECT
    complaint_type,
    total_requests,
    valid_records,
    ROUND(median_resolution_hours, 2) AS median_resolution_hours
FROM ranked_categories
WHERE volume_quartile = 4
  AND resolution_quartile = 4
ORDER BY
    median_resolution_hours DESC;
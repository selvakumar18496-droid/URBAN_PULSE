
# URBAN PULSE
## Analyst Findings Report — 15 Core Investigations

### 1. Project Overview

URBAN PULSE is an end-to-end analytics project using NYC 311 service request data to investigate citizen complaints, agency workload, resolution durations and geographic patterns.

- Dataset: 100,000 records
- Distinct request IDs: 100,000
- Duplicate IDs: 0
- Analysis period: 16–26 December 2026
- Data source: NYC Open Data — 311 Service Requests

### 2. Total Distinct Request Volume

Total distinct requests: 100,000.

All 100,000 records have unique request IDs.

### 3. Top 10 Complaint Categories

| Complaint Category | Requests |
|---|---:|
| Illegal Parking | 17,089 |
| Heat/Hot Water | 15,166 |
| Noise - Residential | 10,187 |
| Blocked Driveway | 5,183 |
| Unsanitary Condition | 3,581 |
| Abandoned Vehicle | 2,368 |
| Water Leak | 2,363 |
| Plumbing | 2,281 |
| Paint/Plaster | 2,142 |
| Traffic Signal Condition | 1,987 |

### 4. Agency Workload Distribution

| Agency | Requests |
|---|---:|
| NYPD | 40,422 |
| HPD | 31,660 |
| DOT | 6,354 |
| DSNY | 6,037 |
| DEP | 5,020 |
| DOB | 2,316 |
| DHS | 2,264 |
| DPR | 2,088 |
| DOHMH | 1,919 |
| TLC | 981 |
| DCWP | 634 |
| EDC | 173 |
| Office of the Sheriff | 130 |
| OTI | 2 |

### 5. Request Volume by Borough

| Borough | Requests |
|---|---:|
| Brooklyn | 31,391 |
| Queens | 23,020 |
| Bronx | 21,906 |
| Manhattan | 20,574 |
| Staten Island | 3,011 |
| Unspecified | 98 |

### 6. Monthly Request Trend

All 100,000 records fall within December 2026.

A longer historical dataset is needed to establish meaningful month-to-month trends.

### 7. Demand by Weekday and Hour

**Weekday demand**

| Weekday | Requests |
|---|---:|
| Thursday | 22,771 |
| Friday | 19,910 |
| Wednesday | 16,497 |
| Monday | 11,173 |
| Tuesday | 10,408 |
| Saturday | 9,660 |
| Sunday | 9,581 |

**Hourly demand**

- Peak hour: 2 PM (6,059 requests)
- Lowest hour: 3 AM (1,268 requests)

### 8. Recorded Request Statuses

| Status | Requests |
|---|---:|
| Closed | 69,572 |
| In Progress | 26,804 |
| Open | 3,275 |
| Assigned | 281 |
| Pending | 64 |
| Unspecified | 4 |

### 9. Descriptive Statistics for Valid Resolution Durations

- Valid records: 71,783
- Mean: 22.39 hours
- Median: 3.31 hours
- Standard deviation: 34.54 hours
- Minimum: 0 hours
- Maximum: 208.62 hours
- Q1: 0.86 hours
- Q3: 33.95 hours

### 10. Median Resolution Duration by Complaint Category

The analysis identified long median resolution durations in categories including:

- Smoking or Vaping: 123.10 hours (2 valid records)
- Unsanitary Pigeon Condition: 122.27 hours (13 valid records)
- Curb Condition: 121.41 hours (48 valid records)
- General: 92.85 hours (173 valid records)
- Sidewalk Condition: 91.55 hours (221 valid records)

Small sample sizes should be considered when interpreting these results.

### 11. Median Resolution Duration by Agency

- Taxi and Limousine Commission: 72.61 hours (180 records)
- HPD: 67.68 hours (14,631 records)
- DOHMH: 51.99 hours (552 records)
- DSNY: 29.56 hours (4,484 records)
- DOT: 15.79 hours (3,467 records)
- NYPD: 1.34 hours (39,962 records)

### 12. IQR-Based Outlier Investigation

- Q1: 0.86 hours
- Q3: 33.95 hours
- IQR: 33.09 hours
- Lower boundary: -48.77 hours
- Upper boundary: 83.59 hours
- Outlier records: 6,420
- Outlier percentage: 8.94%

### 13. Resolution-Time Skewness and Distribution

- Mean: 22.39 hours
- Median: 3.31 hours
- Skewness: 1.80
- Excess kurtosis: 2.74
- Distribution: Right-skewed

### 14. Geographic Complaint Concentration

- Records with usable coordinates: 98,677
- Coordinate coverage: 98.68%
- Brooklyn has the highest borough request volume.

Geographic results are based on available coordinates and borough summaries.

### 15. Recorded Closure-Rate Comparison

- Closed requests: 69,572
- Overall recorded closure rate: 69.57%
- Non-closed requests: 30,428

Closure rates are descriptive measures and should not be treated as direct agency performance rankings.

### 16. High-Volume Categories with Long Median Resolution Durations

| Complaint Category | Total Requests | Median Hours |
|---|---:|---:|
| General | 1,282 | 92.85 |
| Flooring/Stairs | 810 | 90.94 |
| Door/Window | 1,676 | 89.02 |
| Appliance | 748 | 88.38 |
| Water Leak | 2,363 | 86.97 |
| Unsanitary Condition | 3,581 | 86.87 |
| Paint/Plaster | 2,142 | 83.32 |
| Plumbing | 2,281 | 68.89 |
| Electric | 1,169 | 68.71 |
| Heat/Hot Water | 15,166 | 65.35 |

### 17. Overall Conclusion

The analysis identifies major complaint categories, agency workload patterns, weekday and hourly demand, resolution-time variation and geographic concentration.

The findings highlight complaint categories that may deserve further operational investigation.

All findings should be interpreted within the limitations of the December 2026 dataset, missing resolution information and differences in agency responsibilities.

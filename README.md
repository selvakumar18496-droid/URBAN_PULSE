# URBAN PULSE
## Citizen Complaint Intelligence & Resolution Analytics

URBAN PULSE is an end-to-end civic data analytics project built around New York City (NYC) 311 service requests. It demonstrates a workflow for extracting public data, cleaning and validating records, storing data in MySQL, analyzing service-request patterns with Python and SQL, and presenting results in an interactive Streamlit dashboard.

## Project objectives
- Extract NYC 311 service-request records from the NYC Open Data API.
- Clean and standardize fields and validate identifiers, dates, durations, and coordinates.
- Store and validate the cleaned dataset in MySQL.
- Analyze complaint demand, borough distribution, agency workload, status, resolution duration, and geography.
- Present the analysis in an interactive dashboard with filters, charts, KPIs, a map, and CSV export.

## Technology stack
- Python and Pandas
- NYC Open Data API
- MySQL 8.0 and MySQL Workbench
- SQL
- Streamlit
- Visual Studio Code

## Current dashboard dataset
The current dashboard code reads `data/cleaned/urban_pulse_cleaned_latest.csv`.

The dashboard screenshot showed 100,000 records and a displayed creation-date range of **16–26 December 2026**.

| KPI | Value |
|---|---:|
| Total Requests | 100,000 |
| Recorded Closure | 69.57% |
| Open Requests | 30,428 |
| Median Resolution | 3.31 hours |
| Over 72 Hours | 11.49% |

The 72-hour cutoff is a project-defined analytical threshold, not an official NYC service-level standard. Resolution-time measures use valid, non-negative durations. A recorded `Closed` status does not establish citizen satisfaction or independently verified resolution.

> **Snapshot caution:** Earlier SQL analysis outputs were recorded separately from the current dashboard snapshot. Do not assume every earlier SQL total or average exactly matches the latest dashboard file. Refresh SQL outputs from the same published dataset before formal comparisons.

## Repository structure
The following is an illustrative structure. Keep your existing filenames if they differ.

```text
URBAN_PULSE/
├── dashboard/
│   └── urban_pulse_dashboard.py
├── data/
│   ├── raw/       # Generated locally by the extraction script
│   └── cleaned/   # Generated locally by the cleaning script
├── reports/
│   ├── URBAN_PULSE_Final_Project_Report.docx
│   ├── URBAN_PULSE_Project_Summary.pdf
│   ├── URBAN_PULSE_Findings_and_Insights.xlsx
│   └── URBAN_PULSE_Dashboard_Screenshots/
├── scripts/
│   ├── extract_data.py
│   └── clean_data.py
├── sql/
│   ├── urban_pulse_analysis.sql
│   └── urban_pulse_advanced_analysis.sql
├── .gitignore
├── README.md
└── requirements.txt
```

Do not commit passwords, private credentials, or large raw datasets unless you have checked the applicable data-use and repository-size requirements. If your project files have different names, update this structure to match the actual repository.


## Setup Instructions

### 1. Clone the repository

```powershell
git clone https://github.com/selvakumar18496-droid/URBAN_PULSE.git
cd URBAN_PULSE
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure MySQL

Set your MySQL password as an environment variable:

```powershell
$env:URBANPULSE_DB_PASSWORD="YOUR_MYSQL_PASSWORD"
```

Replace `YOUR_MYSQL_PASSWORD` with your own MySQL password. Do not publish it on GitHub.

### 5. Extract and clean the dataset

```powershell
python scripts/extract_data.py
python scripts/clean_data.py
```

### 6. Run the Streamlit dashboard

```powershell
python -m streamlit run dashboard/urban_pulse_dashboard.py
```

**Note:** MySQL configuration and database import may also be required for the database-related features. The dataset CSV files are generated locally and are not included in the GitHub repository.

## Dashboard pages
1. **Overview** — leading complaint types, borough distribution, daily trend, and summary.
2. **Demand Patterns** — hourly and weekday complaint patterns.
3. **Agency & Status** — agency workload, status distribution, unresolved rates, and status by borough.
4. **Resolution Analysis** — valid resolution records, average and median durations, data coverage, and exploratory priority groups.
5. **Geography & Data Quality** — approximate NYC map, coordinate hotspots, missing values, duplicate IDs, and negative resolution durations.
6. **Records & Downloads** — filtered record preview and CSV export.

Sidebar filters allow exploration by borough, complaint type, and creation-date range.

## Analytical interpretation and limitations
- 311 requests represent issues reported through the service-request system; they are not a complete measure of all problems in the city.
- The current dashboard covers a limited extraction window, so do not infer annual, seasonal, or long-term trends.
- Missing closure or resolution timestamps affect resolution-time coverage.
- Agencies handle different complaint categories and case complexity; raw rates are not direct performance rankings.
- Approximate coordinate bounds and rounded coordinate groups do not verify exact address accuracy.
- The 72-hour threshold is project-defined and should not be described as an official NYC SLA.

## SQL analysis
SQL scripts are stored in the `sql/` folder and can be opened and executed using MySQL Workbench after configuring the `urban_pulse` database and loading the cleaned dataset into the expected table. Check the table names and column names in your local SQL scripts before running queries against a newly created database.


## Analyst Investigations

URBAN PULSE includes 15 core analyst investigations covering complaint demand, agency workload, resolution performance and geographic patterns.

1. Total distinct request volume
2. Top 10 complaint categories by count
3. Agency workload distribution
4. Request volume by borough
5. Monthly request trend
6. Demand by weekday and hour
7. Recorded request status distribution
8. Descriptive statistics for resolution durations
9. Median resolution duration by complaint category
10. Median resolution duration by agency
11. IQR-based outlier investigation
12. Resolution-time skewness and distribution
13. Geographic complaint concentration
14. Recorded closure-rate comparison
15. High-volume categories with long median resolution duration

### Detailed Findings Report

See the [URBAN PULSE Analyst Findings Report](reports/URBAN_PULSE_Analyst_Findings.md).

### Additional Analysis Scripts

The following Python scripts support the investigations:

- `scripts/resolution_descriptive_stats.py`
- `scripts/median_resolution_by_category.py`
- `scripts/median_resolution_by_agency.py`
- `scripts/resolution_iqr_outliers.py`
- `scripts/resolution_distribution_analysis.py`
- `scripts/high_volume_slow_resolution.py`
- `scripts/validate_analyst_report.py`

### Generated Analysis Charts

- `reports/resolution_time_distribution.png`
- `reports/resolution_time_boxplot.png`
- `reports/high_volume_slow_resolution.png`

**Note:** Analysis CSV outputs are generated locally and are not included in the GitHub repository.


## Reports and evidence
The `reports/` folder contains the final report, project summary, findings workbook, and dashboard screenshots. The screenshots document the working dashboard pages; they do not replace the source code or database implementation.

## Security
- Never commit database passwords, API secrets, `.env` files, or private credentials.
- Keep the virtual environment (`venv/`) out of version control.
- Review data licensing, privacy, and repository-size limits before publishing raw or cleaned data.
- Use environment variables or a local secrets file excluded by `.gitignore` for credentials.

## Project Status

Core development completed:

- Data extraction and cleaning
- Data validation and exploratory data analysis (EDA)
- MySQL database integration
- SQL analysis
- Interactive Streamlit dashboard
- Final project documentation
- GitHub repository publication

## Dashboard Screenshots

URBAN PULSE includes six interactive dashboard pages:

1. **Overview** – Key performance indicators and complaint summary.
2. **Demand Patterns** – Complaint trends by weekday and hour.
3. **Agency & Status** – Agency workload and complaint status.
4. **Resolution Analysis** – Resolution time and closure analysis.
5. **Geography & Data Quality** – Geographic distribution and data quality.
6. **Records & Downloads** – Filtered complaint records and data export.

Explore the screenshots in the [`reports/URBAN_PULSE_Dashboard_Screenshots/`](reports/URBAN_PULSE_Dashboard_Screenshots/) folder.
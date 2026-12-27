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
│   ├── raw/
│   └── cleaned/
│       └── urban_pulse_cleaned_latest.csv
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

## Setup

### 1. Create and activate a virtual environment
From the project root in Windows PowerShell:

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure the MySQL password securely
Set the password in the current PowerShell session. Replace the placeholder locally; do not share the password or put it in source code.

```powershell
$env:URBANPULSE_DB_PASSWORD="YOUR_MYSQL_PASSWORD"
```

The Python database scripts should read this value using `os.getenv("URBANPULSE_DB_PASSWORD")`. Configure the MySQL database, user, host, and schema according to your local setup.

### 4. Dataset availability

The raw and cleaned CSV datasets are not included in this GitHub repository to keep the repository lightweight. You can generate the datasets locally using the extraction and cleaning scripts below.

The project retrieves public NYC 311 service-request data through the NYC Open Data API. Internet access is required for data extraction.

### 5. Prepare the data
Run the extraction and cleaning scripts from the project root when you need to refresh the dataset:

```powershell
python scripts/extract_data.py
python scripts/clean_data.py
```

Confirm that the cleaned CSV expected by the dashboard exists at `data/cleaned/urban_pulse_cleaned_latest.csv`.

### 6. Run the dashboard

```powershell
python -m streamlit run dashboard/urban_pulse_dashboard.py
```

Streamlit will print a local URL in the terminal. Open that URL in your browser.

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

## Reports and evidence
The `reports/` folder contains the final report, project summary, findings workbook, and dashboard screenshots. The screenshots document the working dashboard pages; they do not replace the source code or database implementation.

## Security
- Never commit database passwords, API secrets, `.env` files, or private credentials.
- Keep the virtual environment (`venv/`) out of version control.
- Review data licensing, privacy, and repository-size limits before publishing raw or cleaned data.
- Use environment variables or a local secrets file excluded by `.gitignore` for credentials.

## Project status
Core extraction, cleaning, validation, MySQL loading, SQL analysis, and the Streamlit dashboard have been completed. Final documentation and repository preparation are in progress.

## Dashboard Screenshots

URBAN PULSE includes six interactive dashboard pages:

1. **Overview** – Key performance indicators and complaint summary.
2. **Demand Patterns** – Complaint trends by weekday and hour.
3. **Agency & Status** – Agency workload and complaint status.
4. **Resolution Analysis** – Resolution time and closure analysis.
5. **Geography & Data Quality** – Geographic distribution and data quality.
6. **Records & Downloads** – Filtered complaint records and data export.

Explore the screenshots in the [`reports/URBAN_PULSE_Dashboard_Screenshots/`](reports/URBAN_PULSE_Dashboard_Screenshots/) folder.
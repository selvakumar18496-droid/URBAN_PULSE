
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# URBAN PULSE
# Citizen Complaint Intelligence & Resolution Analytics
# ============================================================

st.set_page_config(
    page_title="URBAN PULSE Dashboard",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------- DESIGN ----------------------------

st.markdown(
    """
    <style>
    .stApp { background-color: #F4F7FB; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    h1 { color: #12304A; font-weight: 800; }
    h2, h3 { color: #174A6E; font-weight: 700; }
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DCE5EF;
        padding: 16px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetricValue"] {
        color: #087E8B;
        font-weight: 700;
    }
    section[data-testid="stSidebar"] { background-color: #E8F0F7; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------- CONSTANTS -------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "cleaned"
    / "urban_pulse_cleaned_latest.csv"
)

REQUIRED_COLUMNS = [
    "unique_key",
    "created_date",
    "closed_date",
    "agency",
    "complaint_type",
    "status",
    "borough",
    "resolution_hours",
    "latitude",
    "longitude",
]


# ------------------------- DATA LOADING ----------------------

@st.cache_data(show_spinner="Loading the latest cleaned NYC 311 dataset...")
def load_data(file_path: str) -> pd.DataFrame:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {path}"
        )

    data = pd.read_csv(path)

    if data.empty:
        raise ValueError(
            "The cleaned dataset contains no records."
        )

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Required columns are missing: {', '.join(missing)}"
        )

    for column in [
        "created_date",
        "closed_date",
        "due_date",
        "resolution_action_updated_date"
    ]:
        if column in data.columns:
            data[column] = pd.to_datetime(
                data[column],
                errors="coerce"
            )

    data["resolution_hours"] = pd.to_numeric(
        data["resolution_hours"],
        errors="coerce"
    )

    data["latitude"] = pd.to_numeric(
        data["latitude"],
        errors="coerce"
    )

    data["longitude"] = pd.to_numeric(
        data["longitude"],
        errors="coerce"
    )

    for column in [
        "borough",
        "complaint_type",
        "agency",
        "status"
    ]:
        data[column] = (
            data[column]
            .astype("string")
            .str.strip()
        )

    return data


try:
    df = load_data(str(DATA_FILE))

except FileNotFoundError as error:
    st.error(str(error))
    st.info(
        "Run scripts/clean_data.py and confirm that "
        "data/cleaned/urban_pulse_cleaned_latest.csv exists."
    )
    st.stop()

except (
    ValueError,
    OSError,
    pd.errors.ParserError
) as error:
    st.error(
        f"Unable to load or validate the dataset: {error}"
    )
    st.stop()

except Exception as error:
    st.error(
        "An unexpected error occurred while loading the dataset."
    )
    st.caption(f"Technical details: {error}")
    st.stop()


# ------------------------- PREPARE COMMON FIELDS ------------

df["status_clean"] = (
    df["status"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)

df["is_closed"] = (
    df["status_clean"]
    .str.casefold()
    .eq("closed")
)

df["valid_resolution"] = (
    df["resolution_hours"].notna()
    & (df["resolution_hours"] >= 0)
)

# Approximate NYC bounding box.
# This is not exact address validation.
df["valid_nyc_coordinates"] = (
    df["latitude"].between(40.4, 41.0)
    & df["longitude"].between(-74.3, -73.6)
)


# ------------------------- SIDEBAR FILTERS -------------------

st.sidebar.title("🏙️ URBAN PULSE")
st.sidebar.caption("NYC 311 Complaint Analytics")
st.sidebar.success(
    f"Dataset loaded: {len(df):,} records"
)
st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

borough_values = sorted(
    df["borough"].dropna().astype(str).unique().tolist()
)

complaint_values = sorted(
    df["complaint_type"].dropna().astype(str).unique().tolist()
)

selected_borough = st.sidebar.selectbox(
    "Select Borough",
    ["All"] + borough_values
)

selected_complaint = st.sidebar.selectbox(
    "Select Complaint Type",
    ["All"] + complaint_values
)

valid_created = df["created_date"].dropna()

if valid_created.empty:
    st.error(
        "The dataset does not contain valid complaint creation dates."
    )
    st.stop()

min_date = valid_created.min().date()
max_date = valid_created.max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(selected_dates, (tuple, list)):

    if len(selected_dates) == 2:
        start_date, end_date = selected_dates

    elif len(selected_dates) == 1:
        start_date = end_date = selected_dates[0]

    else:
        start_date, end_date = min_date, max_date

else:
    start_date = end_date = selected_dates

if start_date > end_date:
    start_date, end_date = end_date, start_date

filtered_df = df.copy()

if selected_borough != "All":
    filtered_df = filtered_df[
        filtered_df["borough"].astype("string")
        == selected_borough
    ]

if selected_complaint != "All":
    filtered_df = filtered_df[
        filtered_df["complaint_type"].astype("string")
        == selected_complaint
    ]

filtered_df = filtered_df[
    filtered_df["created_date"].dt.date.between(
        start_date,
        end_date
    )
].copy()

st.sidebar.caption(
    f"Filtered records: {len(filtered_df):,}"
)

st.sidebar.caption(
    f"Selected dates: {start_date} to {end_date}"
)


# ------------------------- HEADER ---------------------------

st.title("🏙️ URBAN PULSE")

st.subheader(
    "Citizen Complaint Intelligence & Resolution Analytics"
)

st.write(
    "An interactive dashboard to explore NYC 311 complaints, "
    "service demand, borough distribution, agency workload "
    "and resolution patterns."
)

st.caption(
    f"Dataset period: {min_date} to {max_date} | "
    f"Source file: {DATA_FILE.name}"
)

st.divider()

if filtered_df.empty:

    st.warning(
        "No complaint records match the selected filters. "
        "Change the borough, complaint type or date range."
    )

    st.stop()


# ------------------------- FIVE OFFICIAL KPIs ----------------

total_requests = int(
    filtered_df["unique_key"].nunique()
)

closed_requests = int(
    filtered_df["is_closed"].sum()
)

open_requests = (
    len(filtered_df) - closed_requests
)

closure_rate = (
    closed_requests / len(filtered_df) * 100
)

valid_resolution = filtered_df.loc[
    filtered_df["valid_resolution"]
].copy()

median_resolution = (
    float(valid_resolution["resolution_hours"].median())
    if not valid_resolution.empty
    else None
)

over_72_count = int(
    (valid_resolution["resolution_hours"] > 72).sum()
)

over_72_rate = (
    over_72_count / len(valid_resolution) * 100
    if not valid_resolution.empty
    else 0.0
)

st.header("📊 Key Performance Indicators")

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Total Requests",
    f"{total_requests:,}"
)

k2.metric(
    "Recorded Closure",
    f"{closure_rate:.2f}%"
)

k3.metric(
    "Open Requests",
    f"{open_requests:,}"
)

k4.metric(
    "Median Resolution",
    f"{median_resolution:.2f} hrs"
    if median_resolution is not None
    else "N/A"
)

k5.metric(
    "Over 72 Hours",
    f"{over_72_rate:.2f}%"
)

st.caption(
    "Closure is based on recorded status, not citizen satisfaction. "
    "The 72-hour threshold is an illustrative project-defined cutoff, "
    "not an official NYC service-level standard. The Over 72 Hours KPI "
    "uses only valid, non-negative resolution durations."
)

st.divider()


# ------------------------- NAVIGATION ------------------------

page = st.sidebar.radio(
    "Analyst Pages",
    [
        "Overview",
        "Demand Patterns",
        "Agency & Status",
        "Resolution Analysis",
        "Geography & Data Quality",
        "Records & Downloads",
    ],
)



# ------------------------- PAGE: OVERVIEW ---------------------

if page == "Overview":

    st.header("📊 Complaint Overview")

    left, right = st.columns(2)

    with left:
        st.subheader("Top 10 Complaint Types")

        complaint_counts = (
            filtered_df["complaint_type"]
            .value_counts()
            .head(10)
        )

        if not complaint_counts.empty:
            st.bar_chart(complaint_counts)
        else:
            st.info("No complaint-type data available.")

    with right:
        st.subheader("Complaints by Borough")

        borough_counts = (
            filtered_df["borough"]
            .fillna("Unknown")
            .value_counts()
        )

        if not borough_counts.empty:
            st.bar_chart(borough_counts)
        else:
            st.info("No borough data available.")

    st.subheader("Daily Complaint Trend")

    daily = (
        filtered_df.dropna(subset=["created_date"])
        .assign(
            complaint_date=lambda x: x["created_date"].dt.date
        )
        .groupby("complaint_date")
        .size()
        .rename("Total Complaints")
    )

    if not daily.empty:
        st.line_chart(daily)
    else:
        st.info("No valid creation dates for this selection.")

    st.subheader("Complaint Type Summary")

    summary = (
        filtered_df.groupby("complaint_type", dropna=False)
        .size()
        .reset_index(name="Total Complaints")
        .sort_values("Total Complaints", ascending=False)
        .head(15)
    )

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )


# ------------------------- PAGE: DEMAND PATTERNS --------------

elif page == "Demand Patterns":

    st.header("📅 Demand Pattern Analysis")

    hourly_data = filtered_df.dropna(
        subset=["created_date"]
    ).copy()

    if not hourly_data.empty:

        hourly_data["Hour"] = (
            hourly_data["created_date"].dt.hour
        )

        hourly_counts = (
            hourly_data.groupby("Hour")
            .size()
            .reindex(range(24), fill_value=0)
        )

        peak_hour = int(hourly_counts.idxmax())
        peak_count = int(hourly_counts.max())

        active_hours = hourly_counts[
            hourly_counts > 0
        ]

        a, b = st.columns(2)

        a.metric(
            "Peak Complaint Hour",
            f"{peak_hour:02d}:00",
            f"{peak_count:,} complaints"
        )

        if not active_hours.empty:

            low_hour = int(active_hours.idxmin())

            b.metric(
                "Lowest Active Complaint Hour",
                f"{low_hour:02d}:00",
                f"{int(active_hours.min()):,} complaints"
            )

        else:
            b.metric(
                "Lowest Active Complaint Hour",
                "N/A"
            )

        st.subheader("Complaints by Hour")

        st.bar_chart(
            hourly_counts.rename("Total Complaints")
        )

    else:
        st.info(
            "No valid complaint timestamps for hourly analysis."
        )

    st.divider()

    weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]

    weekday_data = filtered_df.dropna(
        subset=["created_date"]
    ).copy()

    if not weekday_data.empty:

        weekday_data["Day"] = (
            weekday_data["created_date"].dt.day_name()
        )

        weekday_counts = (
            weekday_data["Day"]
            .value_counts()
            .reindex(weekday_order, fill_value=0)
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Busiest Weekday",
            weekday_counts.idxmax(),
            f"{int(weekday_counts.max()):,} complaints"
        )

        c2.metric(
            "Lowest Weekday",
            weekday_counts.idxmin(),
            f"{int(weekday_counts.min()):,} complaints"
        )

        st.subheader("Complaints by Day of the Week")

        st.bar_chart(
            weekday_counts.rename("Total Complaints")
        )

        st.dataframe(
            weekday_counts.rename_axis("Day").reset_index(
                name="Total Complaints"
            ),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No valid complaint dates for weekday analysis."
        )

    st.caption(
        "The extracted dataset covers a limited date window. "
        "Daily and weekday patterns should not be treated as "
        "long-term trends."
    )


# ------------------------- PAGE: AGENCY & STATUS --------------

elif page == "Agency & Status":

    st.header("🏢 Agency Workload and Complaint Status")

    agency_counts = (
        filtered_df["agency"]
        .fillna("Unknown")
        .value_counts()
        .head(15)
    )

    st.subheader("Complaints by Agency")

    if not agency_counts.empty:
        st.bar_chart(
            agency_counts.rename("Total Complaints")
        )
    else:
        st.info("No agency data available.")

    status_counts = filtered_df["status_clean"].value_counts()

    st.subheader("Complaint Status Distribution")

    if not status_counts.empty:

        left, right = st.columns(2)

        with left:
            st.bar_chart(
                status_counts.rename("Total Complaints")
            )

        with right:

            status_pct = (
                status_counts / status_counts.sum() * 100
            ).round(2)

            st.dataframe(
                status_pct.rename_axis("Status").reset_index(
                    name="Percentage"
                ),
                use_container_width=True,
                hide_index=True
            )

    st.subheader("Unresolved Complaint Rate by Agency")

    agency_status = (
        filtered_df.groupby("agency", dropna=False)
        .agg(
            total_complaints=("is_closed", "size"),
            closed_complaints=("is_closed", "sum"),
        )
        .reset_index()
    )

    agency_status["unresolved_complaints"] = (
        agency_status["total_complaints"]
        - agency_status["closed_complaints"]
    )

    agency_status["unresolved_rate"] = (
        agency_status["unresolved_complaints"]
        / agency_status["total_complaints"] * 100
    )

    eligible = agency_status[
        agency_status["total_complaints"] >= 100
    ].copy()

    eligible = eligible.sort_values(
        "unresolved_rate",
        ascending=False
    )

    if not eligible.empty:

        chart_data = eligible.set_index("agency")[
            ["unresolved_rate"]
        ]

        st.bar_chart(chart_data)

        display_agency = eligible.copy()

        display_agency["unresolved_rate"] = (
            display_agency["unresolved_rate"].round(2)
        )

        st.dataframe(
            display_agency,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No agencies meet the minimum 100-record threshold."
        )

    st.caption(
        "Unresolved means any status other than Closed. "
        "Agencies handle different complaint types and case "
        "complexity, so rates are not direct performance rankings. "
        "Agencies with fewer than 100 records are excluded."
    )

    st.divider()

    st.subheader("Complaint Status by Borough")

    borough_status = pd.crosstab(
        filtered_df["borough"].fillna("Unknown"),
        filtered_df["status_clean"]
    )

    if not borough_status.empty:

        st.bar_chart(borough_status)

        st.dataframe(
            borough_status.reset_index(),
            use_container_width=True,
            hide_index=True
        )


# ------------------------- PAGE: RESOLUTION ANALYSIS ----------

elif page == "Resolution Analysis":

    st.header("⏱️ Resolution Analysis")

    if valid_resolution.empty:

        st.info(
            "No valid resolution-time records for the selected filters."
        )

    else:

        avg_hours = float(
            valid_resolution["resolution_hours"].mean()
        )

        med_hours = float(
            valid_resolution["resolution_hours"].median()
        )

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "Valid Resolution Records",
            f"{len(valid_resolution):,}"
        )

        r2.metric(
            "Average Resolution",
            f"{avg_hours:.2f} hrs"
        )

        r3.metric(
            "Median Resolution",
            f"{med_hours:.2f} hrs"
        )

        st.subheader(
            "Average Resolution Time by Complaint Type"
        )

        resolution_by_type = (
            valid_resolution.groupby("complaint_type")[
                "resolution_hours"
            ]
            .mean()
            .sort_values(ascending=False)
            .head(15)
        )

        st.bar_chart(
            resolution_by_type.rename("Average Hours")
        )

        st.subheader("Borough-wise Resolution Time")

        by_borough = (
            valid_resolution.dropna(subset=["borough"])
            .groupby("borough")
            .agg(
                valid_records=("resolution_hours", "count"),
                average_hours=("resolution_hours", "mean"),
                median_hours=("resolution_hours", "median"),
            )
            .reset_index()
            .sort_values("average_hours", ascending=False)
        )

        if not by_borough.empty:

            st.bar_chart(
                by_borough.set_index("borough")[
                    ["average_hours", "median_hours"]
                ]
            )

            display_borough = by_borough.copy()

            display_borough[
                ["average_hours", "median_hours"]
            ] = display_borough[
                ["average_hours", "median_hours"]
            ].round(2)

            st.dataframe(
                display_borough,
                use_container_width=True,
                hide_index=True
            )

        st.subheader(
            "Resolution Data Coverage by Complaint Type"
        )

        coverage = (
            filtered_df.groupby("complaint_type", dropna=False)
            .agg(
                total_complaints=("unique_key", "count"),
                valid_resolution_records=("valid_resolution", "sum"),
            )
            .reset_index()
        )

        coverage["coverage_percentage"] = (
            coverage["valid_resolution_records"]
            / coverage["total_complaints"] * 100
        )

        eligible_coverage = coverage[
            coverage["total_complaints"] >= 100
        ]

        lowest_coverage = eligible_coverage.sort_values(
            "coverage_percentage"
        ).head(10)

        if not lowest_coverage.empty:

            st.bar_chart(
                lowest_coverage.set_index("complaint_type")[
                    ["coverage_percentage"]
                ]
            )

            display_coverage = lowest_coverage.copy()

            display_coverage["coverage_percentage"] = (
                display_coverage["coverage_percentage"].round(2)
            )

            st.dataframe(
                display_coverage,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "Resolution duration is calculated from creation and "
            "closure timestamps. Missing resolution data does not "
            "necessarily mean a request is unresolved. Comparisons "
            "may be affected by complaint mix and data coverage."
        )

    st.divider()

    st.subheader(
        "High-Demand / Longer-Resolution Complaint Categories"
    )

    priority_valid = filtered_df.loc[
        filtered_df["valid_resolution"]
    ].copy()

    priority_volume = (
        filtered_df.groupby("complaint_type", dropna=False)
        .size()
        .rename("total_complaints")
        .reset_index()
    )

    priority_time = (
        priority_valid.groupby("complaint_type", dropna=False)
        .agg(
            valid_records=("resolution_hours", "count"),
            average_hours=("resolution_hours", "mean"),
        )
        .reset_index()
    )

    priority = priority_volume.merge(
        priority_time,
        on="complaint_type",
        how="left"
    )

    priority["valid_records"] = (
        priority["valid_records"].fillna(0)
    )

    priority = priority[
        (priority["total_complaints"] >= 100)
        & (priority["valid_records"] >= 100)
    ].copy()

    if len(priority) >= 2:

        volume_mid = priority["total_complaints"].median()
        time_mid = priority["average_hours"].median()

        priority["priority_group"] = (
            "Lower Volume / Shorter Resolution"
        )

        priority.loc[
            (priority["total_complaints"] >= volume_mid)
            & (priority["average_hours"] >= time_mid),
            "priority_group",
        ] = "High Volume / Longer Resolution"

        priority.loc[
            (priority["total_complaints"] >= volume_mid)
            & (priority["average_hours"] < time_mid),
            "priority_group",
        ] = "High Volume / Shorter Resolution"

        priority.loc[
            (priority["total_complaints"] < volume_mid)
            & (priority["average_hours"] >= time_mid),
            "priority_group",
        ] = "Lower Volume / Longer Resolution"

        st.scatter_chart(
            priority,
            x="total_complaints",
            y="average_hours",
            color="priority_group",
            size="valid_records",
            height=450,
        )

        high_priority = priority[
            priority["priority_group"]
            == "High Volume / Longer Resolution"
        ].sort_values(
            "total_complaints",
            ascending=False
        )

        st.dataframe(
            high_priority,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Not enough complaint categories meet the "
            "minimum sample requirements."
        )

    st.caption(
        "Priority groups use median volume and median average "
        "resolution time among eligible categories. This is an "
        "exploratory prioritization aid, not an official service "
        "priority or agency performance score."
    )


# ------------------------- PAGE: GEOGRAPHY & DATA QUALITY -----

elif page == "Geography & Data Quality":

    st.header("🗺️ Geographic Complaint Analysis")

    geo = filtered_df.loc[
        filtered_df["valid_nyc_coordinates"]
    ].copy()

    st.metric(
        "Records with Approximate NYC Coordinates",
        f"{len(geo):,}"
    )

    if not geo.empty:

        map_data = geo[
            ["latitude", "longitude"]
        ].dropna()

        if len(map_data) > 15000:
            map_data = map_data.sample(
                n=15000,
                random_state=42
            )

        st.subheader("Complaint Locations")

        st.map(
            map_data,
            latitude="latitude",
            longitude="longitude",
            use_container_width=True
        )

        st.caption(
            f"Displaying {len(map_data):,} points from "
            f"{len(geo):,} records with coordinates inside "
            "approximate NYC bounds."
        )

        st.subheader("Top Geographic Hotspots")

        geo["latitude_grid"] = geo["latitude"].round(3)
        geo["longitude_grid"] = geo["longitude"].round(3)

        hotspots = (
            geo.groupby(
                ["latitude_grid", "longitude_grid"]
            )
            .size()
            .reset_index(name="complaint_count")
            .sort_values(
                "complaint_count",
                ascending=False
            )
            .head(15)
        )

        hotspots["location"] = (
            hotspots["latitude_grid"].astype(str)
            + ", "
            + hotspots["longitude_grid"].astype(str)
        )

        st.bar_chart(
            hotspots.set_index("location")[["complaint_count"]]
        )

        st.dataframe(
            hotspots,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No records with valid approximate NYC coordinates "
            "in this selection."
        )

    st.divider()

    st.header("🔍 Data Quality Summary")

    total_rows = len(filtered_df)

    duplicate_ids = int(
        filtered_df["unique_key"].duplicated().sum()
    )

    missing_coordinates = int(
        filtered_df[
            ["latitude", "longitude"]
        ].isna().any(axis=1).sum()
    )

    invalid_resolution_count = int(
        (
            filtered_df["resolution_hours"].notna()
            & (filtered_df["resolution_hours"] < 0)
        ).sum()
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric(
        "Filtered Records",
        f"{total_rows:,}"
    )

    q2.metric(
        "Duplicate IDs",
        f"{duplicate_ids:,}"
    )

    q3.metric(
        "Missing Coordinates",
        f"{missing_coordinates:,}"
    )

    q4.metric(
        "Negative Resolution Durations",
        f"{invalid_resolution_count:,}"
    )

    missing_summary = (
        filtered_df.isna()
        .sum()
        .rename("Missing Values")
        .reset_index()
    )

    missing_summary.columns = [
        "Column",
        "Missing Values"
    ]

    missing_summary["Missing Percentage"] = (
        missing_summary["Missing Values"]
        / total_rows * 100
    ).round(2)

    missing_summary = missing_summary[
        missing_summary["Missing Values"] > 0
    ].sort_values(
        "Missing Values",
        ascending=False
    )

    st.subheader("Missing Values by Column")

    if not missing_summary.empty:

        st.dataframe(
            missing_summary,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success(
            "No missing values in the filtered records."
        )

    st.caption(
        "Coordinate checks use approximate NYC bounding-box "
        "limits and do not confirm exact address accuracy. "
        "Missing values may be expected in optional source fields."
    )


# ------------------------- PAGE: RECORDS & DOWNLOADS ---------

elif page == "Records & Downloads":

    st.header("📥 Filtered Complaint Records")

    st.write(
        "Download the records matching the selected borough, "
        "complaint type and date filters."
    )

    csv_bytes = (
        filtered_df.to_csv(index=False)
        .encode("utf-8-sig")
    )

    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="urban_pulse_filtered_data.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.subheader("Record Preview")

    st.caption(
        f"Showing up to 100 of {len(filtered_df):,} filtered records."
    )

    # Hide the raw nested location object in the preview.
    preview_df = filtered_df.head(100).drop(
        columns=["location"],
        errors="ignore"
    )

    st.dataframe(
        preview_df,
        use_container_width=True,
        hide_index=True
    )


# ------------------------- FOOTER ----------------------------

st.divider()

st.caption(
    "URBAN PULSE | NYC 311 Citizen Complaint Intelligence "
    "& Resolution Analytics | Educational analytics project"
)

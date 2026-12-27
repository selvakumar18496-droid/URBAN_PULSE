
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATH CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_FILE = PROJECT_DIR / "data" / "raw" / "urban_pulse_raw.csv"

# Save new cleaned data separately to protect the existing dashboard
CLEANED_FILE = (
    PROJECT_DIR
    / "data"
    / "cleaned"
    / "urban_pulse_cleaned_latest.csv"
)

CLEANED_FILE.parent.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOAD RAW DATA
# --------------------------------------------------

print("=" * 55)
print("URBAN PULSE - DATA CLEANING")
print("=" * 55)

df = pd.read_csv(RAW_FILE)

print("\nOriginal dataset shape:", df.shape)
print("\nFirst 5 records:")
print(df.head())

# --------------------------------------------------
# 3. DUPLICATE VALIDATION
# --------------------------------------------------

print("\n--- DUPLICATE CHECK ---")

print("Duplicate rows:", df.duplicated().sum())

print(
    "Duplicate unique keys:",
    df["unique_key"].duplicated().sum()
)

df = df.drop_duplicates(
    subset=["unique_key"],
    keep="first"
)

print("Shape after duplicate removal:", df.shape)

# --------------------------------------------------
# 4. MISSING VALUE ANALYSIS
# --------------------------------------------------

print("\n--- MISSING VALUE ANALYSIS ---")

missing_report = pd.DataFrame({
    "Missing_Count": df.isnull().sum(),
    "Missing_Percentage": df.isnull().mean() * 100
})

print(
    missing_report.sort_values(
        by="Missing_Percentage",
        ascending=False
    )
)

# --------------------------------------------------
# 5. DATETIME CONVERSION
# --------------------------------------------------

print("\n--- DATETIME CONVERSION ---")

date_columns = [
    "created_date",
    "closed_date",
    "due_date",
    "resolution_action_updated_date"
]

for column in date_columns:

    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )

print(df[date_columns].dtypes)

# Flag missing or invalid creation dates
df["invalid_created_date"] = df["created_date"].isna()

# Flag closure dates earlier than creation dates
df["invalid_date_order"] = (
    df["closed_date"].notna()
    & df["created_date"].notna()
    & (df["closed_date"] < df["created_date"])
)

# --------------------------------------------------
# 6. TEXT CLEANING
# --------------------------------------------------

print("\n--- TEXT CLEANING ---")

text_columns = [
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "borough",
    "status",
    "community_board",
    "incident_zip"
]

for column in text_columns:

    df[column] = (
        df[column]
        .astype("string")
        .str.strip()
    )

print("Text cleaning completed!")

# --------------------------------------------------
# 7. NUMERIC CONVERSION
# --------------------------------------------------

print("\n--- NUMERIC CONVERSION ---")

numeric_columns = [
    "latitude",
    "longitude"
]

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

print(df[numeric_columns].dtypes)

# --------------------------------------------------
# 8. COORDINATE VALIDATION
# --------------------------------------------------

print("\n--- COORDINATE VALIDATION ---")

df["invalid_coordinates"] = (
    df["latitude"].notna()
    & df["longitude"].notna()
    & (
        ~df["latitude"].between(40, 42)
        | ~df["longitude"].between(-75, -72)
    )
)

print(
    "Invalid coordinate records:",
    df["invalid_coordinates"].sum()
)

# --------------------------------------------------
# 9. RESOLUTION TIME CALCULATION
# --------------------------------------------------

print("\n--- RESOLUTION TIME CALCULATION ---")

df["resolution_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

# Identify negative resolution durations
df["invalid_resolution_time"] = (
    df["resolution_hours"] < 0
)

# Identify valid resolution durations
df["valid_resolution_time"] = (
    df["resolution_hours"].notna()
    & np.isfinite(df["resolution_hours"])
    & (df["resolution_hours"] >= 0)
)

# Closure indicator based on recorded closed date
df["is_closed"] = df["closed_date"].notna()

print(
    "Valid resolution records:",
    df["valid_resolution_time"].sum()
)

print(
    "Negative resolution records:",
    df["invalid_resolution_time"].sum()
)

print(
    "Closed records:",
    df["is_closed"].sum()
)

# --------------------------------------------------
# 10. TEMPORAL FEATURE ENGINEERING
# --------------------------------------------------

print("\n--- TEMPORAL FEATURE ENGINEERING ---")

df["created_year"] = df["created_date"].dt.year

df["created_month"] = df["created_date"].dt.month

df["created_weekday"] = df["created_date"].dt.day_name()

df["created_hour"] = df["created_date"].dt.hour

print(
    df[
        [
            "created_year",
            "created_month",
            "created_weekday",
            "created_hour"
        ]
    ].head()
)

# --------------------------------------------------
# 11. DATA QUALITY SUMMARY
# --------------------------------------------------

print("\n--- FINAL DATA QUALITY SUMMARY ---")

print("Total records:", len(df))

print(
    "Missing creation dates:",
    df["invalid_created_date"].sum()
)

print(
    "Invalid date order:",
    df["invalid_date_order"].sum()
)

print(
    "Invalid coordinates:",
    df["invalid_coordinates"].sum()
)

print(
    "Invalid resolution durations:",
    df["invalid_resolution_time"].sum()
)

print(
    "Duplicate unique keys:",
    df["unique_key"].duplicated().sum()
)

# --------------------------------------------------
# 12. SAVE CLEANED DATASET
# --------------------------------------------------

df.to_csv(
    CLEANED_FILE,
    index=False
)

print("\n" + "=" * 55)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 55)

print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Cleaned file:", CLEANED_FILE)

print("\nExisting dashboard dataset was NOT overwritten.")

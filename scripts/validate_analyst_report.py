
import pandas as pd

file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

df["created_date"] = pd.to_datetime(df["created_date"], errors="coerce")

print("\n===== LATEST DATASET VALIDATION =====")

print("\nTotal records:", len(df))
print("Distinct request IDs:", df["unique_key"].nunique())
print("Duplicate IDs:", df["unique_key"].duplicated().sum())

print("\nDate range:")
print("Start:", df["created_date"].min())
print("End:", df["created_date"].max())

print("\n===== TOP 10 COMPLAINT CATEGORIES =====")
print(df["complaint_type"].value_counts().head(10))

print("\n===== AGENCY WORKLOAD =====")
print(df["agency_name"].value_counts().head(15))

print("\n===== BOROUGH REQUEST VOLUME =====")
print(df["borough"].value_counts())

print("\n===== REQUEST STATUS =====")
print(df["status"].value_counts(dropna=False))

print("\n===== MONTHLY REQUEST TREND =====")
print(df.groupby(df["created_date"].dt.to_period("M")).size())

print("\n===== WEEKDAY DEMAND =====")
print(df["created_date"].dt.day_name().value_counts())

print("\n===== HOURLY DEMAND =====")
print(df["created_date"].dt.hour.value_counts().sort_index())

print("\n===== CLOSURE RATE =====")
closed = df["status"].astype(str).str.strip().str.lower().eq("closed")
print("Closed requests:", closed.sum())
print("Closure rate:", round(closed.mean() * 100, 2), "%")

print("\n===== COORDINATE COVERAGE =====")
usable = df["latitude"].notna() & df["longitude"].notna()
print("Usable coordinates:", usable.sum())
print("Coordinate coverage:", round(usable.mean() * 100, 2), "%")

print("\n===== VALID RESOLUTION RECORDS =====")
valid = df[
    (df["valid_resolution_time"] == True) &
    df["resolution_hours"].notna()
]
print("Valid resolution records:", len(valid))

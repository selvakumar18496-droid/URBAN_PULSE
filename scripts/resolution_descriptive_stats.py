
import pandas as pd

# Load cleaned dataset
file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

# Keep only valid resolution records
valid_df = df[
    (df["valid_resolution_time"] == True) &
    (df["resolution_hours"].notna())
]

# Resolution duration statistics
resolution = valid_df["resolution_hours"]

print("\n===== URBAN PULSE: RESOLUTION TIME STATISTICS =====")

print("\nTotal valid resolution records:", len(resolution))
print("Mean:", round(resolution.mean(), 2), "hours")
print("Median:", round(resolution.median(), 2), "hours")
print("Standard Deviation:", round(resolution.std(), 2), "hours")
print("Minimum:", round(resolution.min(), 2), "hours")
print("Maximum:", round(resolution.max(), 2), "hours")
print("Q1 (25th percentile):", round(resolution.quantile(0.25), 2), "hours")
print("Q3 (75th percentile):", round(resolution.quantile(0.75), 2), "hours")

print("\n===== ADDITIONAL INFORMATION =====")
print("Invalid resolution records:", df["invalid_resolution_time"].sum())
print("Missing resolution durations:", df["resolution_hours"].isna().sum())

print("\n===== COMPLETE DESCRIPTIVE STATISTICS =====")
print(resolution.describe())


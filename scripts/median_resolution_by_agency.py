
import pandas as pd

# Load cleaned dataset
file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

# Filter valid resolution records
valid_df = df[
    (df["valid_resolution_time"] == True) &
    (df["resolution_hours"].notna())
].copy()

# Calculate agency-level statistics
agency_stats = (
    valid_df.groupby("agency_name")
    .agg(
        total_requests=("unique_key", "nunique"),
        median_resolution_hours=("resolution_hours", "median")
    )
    .reset_index()
)

# Sort by median resolution time
agency_stats = agency_stats.sort_values(
    by="median_resolution_hours",
    ascending=False
)

print("\n===== MEDIAN RESOLUTION TIME BY AGENCY =====")
print(agency_stats.to_string(index=False))

# Save results
agency_stats.to_csv(
    "data/cleaned/median_resolution_by_agency.csv",
    index=False
)

print("\nResults saved successfully!")


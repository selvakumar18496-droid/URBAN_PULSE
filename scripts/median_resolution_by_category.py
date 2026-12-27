
import pandas as pd

# Load dataset
file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

# Filter valid resolution records
valid_df = df[
    (df["valid_resolution_time"] == True) &
    (df["resolution_hours"].notna())
].copy()

# Calculate category-level statistics
category_stats = (
    valid_df.groupby("complaint_type")
    .agg(
        total_requests=("unique_key", "nunique"),
        median_resolution_hours=("resolution_hours", "median")
    )
    .reset_index()
)

# Sort by median resolution time
category_stats = category_stats.sort_values(
    by="median_resolution_hours",
    ascending=False
)

print("\n===== TOP 15 SLOWEST COMPLAINT CATEGORIES =====")
print(category_stats.head(15).to_string(index=False))

print("\n===== TOP 15 FASTEST COMPLAINT CATEGORIES =====")
print(
    category_stats.sort_values(
        by="median_resolution_hours",
        ascending=True
    ).head(15).to_string(index=False)
)

# Save results
category_stats.to_csv(
    "data/cleaned/median_resolution_by_category.csv",
    index=False
)

print("\nResults saved successfully!")


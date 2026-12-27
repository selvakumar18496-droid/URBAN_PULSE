
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned dataset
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
        valid_requests=("unique_key", "nunique"),
        median_resolution_hours=("resolution_hours", "median")
    )
    .reset_index()
)

# Calculate total request volume from the full dataset
total_volume = (
    df.groupby("complaint_type")
    .agg(total_requests=("unique_key", "nunique"))
    .reset_index()
)

# Combine both results
analysis = category_stats.merge(
    total_volume,
    on="complaint_type",
    how="left"
)

# Define high-volume and long-duration thresholds
volume_threshold = analysis["total_requests"].quantile(0.75)
duration_threshold = analysis["median_resolution_hours"].quantile(0.75)

# Identify high-volume and slow-resolution categories
priority_categories = analysis[
    (analysis["total_requests"] >= volume_threshold) &
    (analysis["median_resolution_hours"] >= duration_threshold)
].copy()

priority_categories = priority_categories.sort_values(
    by="median_resolution_hours",
    ascending=False
)

print("\n===== ANALYST TASK 15 =====")
print("High-volume threshold:", round(volume_threshold, 2))
print("Long-resolution threshold:", round(duration_threshold, 2))

print("\n===== PRIORITY COMPLAINT CATEGORIES =====")

if not priority_categories.empty:
    print(
        priority_categories[
            [
                "complaint_type",
                "total_requests",
                "valid_requests",
                "median_resolution_hours"
            ]
        ].to_string(index=False)
    )
else:
    print("No categories meet both thresholds.")

# Save results
analysis.to_csv(
    "data/cleaned/high_volume_slow_resolution_all.csv",
    index=False
)

priority_categories.to_csv(
    "data/cleaned/high_volume_slow_resolution_priority.csv",
    index=False
)

# Create scatter plot
plt.figure(figsize=(12, 7))

plt.scatter(
    analysis["total_requests"],
    analysis["median_resolution_hours"],
    alpha=0.7
)

plt.axvline(volume_threshold, linestyle="--")
plt.axhline(duration_threshold, linestyle="--")

plt.xlabel("Total Request Volume")
plt.ylabel("Median Resolution Time (Hours)")
plt.title("Complaint Volume vs Median Resolution Time")

plt.tight_layout()

plt.savefig(
    "reports/high_volume_slow_resolution.png",
    dpi=300
)

plt.show()

print("\nAnalysis files and chart saved successfully!")

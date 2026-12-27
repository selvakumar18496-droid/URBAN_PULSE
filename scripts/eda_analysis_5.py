
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# 1. LOAD DATASET
# ==========================================

file_path = r"C:\URBAN_PULSE\data\cleaned\urban_pulse_cleaned.csv"

df = pd.read_csv(file_path)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)


# ==========================================
# 2. INVESTIGATE RESOLUTION DATA QUALITY
# ==========================================

raw_resolution = df["resolution_hours"]

numeric_resolution = pd.to_numeric(
    raw_resolution,
    errors="coerce"
)

missing_resolution = raw_resolution.isna()

non_numeric_resolution = (
    raw_resolution.notna()
    & numeric_resolution.isna()
)

negative_resolution = (
    numeric_resolution.notna()
    & (numeric_resolution < 0)
)

valid_mask = (
    numeric_resolution.notna()
    & (numeric_resolution >= 0)
)

valid_df = df.loc[valid_mask].copy()
valid_df["resolution_hours"] = numeric_resolution.loc[valid_mask]

print("\n--- RESOLUTION DATA QUALITY ---")

print("Total records:", len(df))
print("Missing resolution values:", missing_resolution.sum())
print("Non-numeric resolution values:", non_numeric_resolution.sum())
print("Negative resolution values:", negative_resolution.sum())
print("Valid resolution records:", valid_mask.sum())
print("Invalid or missing records:", (~valid_mask).sum())

print(
    "Valid resolution percentage:",
    round(valid_mask.mean() * 100, 2), "%"
)


# ==========================================
# 3. MISSING RESOLUTION BY BOROUGH
# ==========================================

borough_quality = df[["borough"]].copy()

borough_quality["resolution_valid"] = valid_mask.values

borough_missing_summary = (
    borough_quality.groupby("borough")
    .agg(
        total_complaints=("resolution_valid", "count"),
        valid_resolutions=("resolution_valid", "sum")
    )
)

borough_missing_summary["missing_or_invalid"] = (
    borough_missing_summary["total_complaints"]
    - borough_missing_summary["valid_resolutions"]
)

borough_missing_summary["missing_or_invalid_pct"] = (
    borough_missing_summary["missing_or_invalid"]
    / borough_missing_summary["total_complaints"]
    * 100
)

print("\n--- RESOLUTION DATA QUALITY BY BOROUGH ---")
print(borough_missing_summary.round(2))


# ==========================================
# 4. MISSING RESOLUTION BY COMPLAINT TYPE
# ==========================================

complaint_quality = df[["complaint_type"]].copy()

complaint_quality["resolution_valid"] = valid_mask.values

complaint_quality_summary = (
    complaint_quality.groupby("complaint_type")
    .agg(
        total_complaints=("resolution_valid", "count"),
        valid_resolutions=("resolution_valid", "sum")
    )
)

complaint_quality_summary["missing_or_invalid"] = (
    complaint_quality_summary["total_complaints"]
    - complaint_quality_summary["valid_resolutions"]
)

complaint_quality_summary["missing_or_invalid_pct"] = (
    complaint_quality_summary["missing_or_invalid"]
    / complaint_quality_summary["total_complaints"]
    * 100
)

# Consider complaint types with at least 30 total records
reliable_quality = complaint_quality_summary[
    complaint_quality_summary["total_complaints"] >= 30
].copy()

worst_data_quality = reliable_quality.sort_values(
    "missing_or_invalid_pct",
    ascending=False
)

print("\n--- TOP 10 COMPLAINT TYPES WITH MOST MISSING/INVALID RESOLUTION DATA ---")
print(worst_data_quality.head(10).round(2))


# ==========================================
# 5. COMPLAINT VOLUME AND RESOLUTION SUMMARY
# ==========================================

complaint_volume = (
    df.groupby("complaint_type")
    .size()
    .rename("total_complaints")
)

complaint_resolution = (
    valid_df.groupby("complaint_type")
    .agg(
        valid_records=("resolution_hours", "count"),
        average_hours=("resolution_hours", "mean"),
        median_hours=("resolution_hours", "median")
    )
)

complaint_analysis = complaint_volume.to_frame().join(
    complaint_resolution
)

complaint_analysis["valid_resolution_pct"] = (
    complaint_analysis["valid_records"]
    / complaint_analysis["total_complaints"]
    * 100
)

print("\n--- COMPLAINT VOLUME AND RESOLUTION SUMMARY ---")
print(
    complaint_analysis.sort_values(
        "total_complaints",
        ascending=False
    ).head(15).round(2)
)


# ==========================================
# 6. DEFINE PRIORITY THRESHOLDS
# ==========================================

# Use complaint categories with at least 30 valid records
eligible = complaint_analysis[
    complaint_analysis["valid_records"] >= 30
].copy()

if eligible.empty:
    raise ValueError(
        "No complaint types have at least 30 valid resolution records."
    )

# 75th percentile thresholds
volume_threshold = complaint_analysis[
    "total_complaints"
].quantile(0.75)

time_threshold = eligible[
    "average_hours"
].quantile(0.75)

print("\n--- PRIORITY THRESHOLDS ---")
print("High-volume threshold:", round(volume_threshold, 2))
print("Long-resolution threshold:", round(time_threshold, 2))


# ==========================================
# 7. CREATE FOUR PRIORITY GROUPS
# ==========================================

eligible["priority_group"] = "Lower volume / shorter resolution"

high_volume = (
    eligible["total_complaints"] >= volume_threshold
)

long_resolution = (
    eligible["average_hours"] >= time_threshold
)

eligible.loc[
    high_volume & ~long_resolution,
    "priority_group"
] = "High volume / shorter resolution"

eligible.loc[
    ~high_volume & long_resolution,
    "priority_group"
] = "Lower volume / longer resolution"

eligible.loc[
    high_volume & long_resolution,
    "priority_group"
] = "High volume / longer resolution"

priority_candidates = eligible[
    eligible["priority_group"] == "High volume / longer resolution"
].sort_values(
    "total_complaints",
    ascending=False
)

print("\n--- COMPLAINT PRIORITY MATRIX ---")
print(
    eligible[
        [
            "total_complaints",
            "valid_records",
            "average_hours",
            "median_hours",
            "valid_resolution_pct",
            "priority_group"
        ]
    ].sort_values(
        ["priority_group", "total_complaints"],
        ascending=[True, False]
    ).round(2)
)

print("\n--- HIGH VOLUME / LONGER RESOLUTION CANDIDATES ---")
print(priority_candidates.round(2))


# ==========================================
# 8. CHART 1: DATA QUALITY BY BOROUGH
# ==========================================

plt.figure(figsize=(10, 6))

borough_missing_summary[
    "missing_or_invalid_pct"
].sort_values().plot(kind="barh")

plt.title("Missing or Invalid Resolution Data by Borough")
plt.xlabel("Missing or Invalid Resolution Data (%)")
plt.ylabel("Borough")
plt.tight_layout()
plt.show()


# ==========================================
# 9. CHART 2: DATA QUALITY BY COMPLAINT TYPE
# ==========================================

plt.figure(figsize=(11, 7))

worst_data_quality.head(10)[
    "missing_or_invalid_pct"
].sort_values().plot(kind="barh")

plt.title("Top 10 Complaint Types with Missing/Invalid Resolution Data")
plt.xlabel("Missing or Invalid Resolution Data (%)")
plt.ylabel("Complaint Type")
plt.tight_layout()
plt.show()


# ==========================================
# 10. CHART 3: PRIORITY MATRIX
# ==========================================

plt.figure(figsize=(12, 8))

for group_name, group_data in eligible.groupby("priority_group"):

    plt.scatter(
        group_data["total_complaints"],
        group_data["average_hours"],
        label=group_name,
        alpha=0.7
    )

plt.axvline(
    volume_threshold,
    linestyle="--",
    label="High-volume threshold"
)

plt.axhline(
    time_threshold,
    linestyle=":",
    label="Long-resolution threshold"
)

plt.title("Complaint Priority Matrix")
plt.xlabel("Total Complaints")
plt.ylabel("Average Resolution Time (Hours)")
plt.legend()
plt.tight_layout()
plt.show()


# ==========================================
# 11. CHART 4: HIGH-PRIORITY CANDIDATES
# ==========================================

if not priority_candidates.empty:

    plt.figure(figsize=(11, 7))

    priority_candidates.sort_values(
        "total_complaints"
    )["total_complaints"].plot(kind="barh")

    plt.title("High-Volume / Longer-Resolution Complaint Types")
    plt.xlabel("Total Complaints")
    plt.ylabel("Complaint Type")
    plt.tight_layout()
    plt.show()

else:
    print(
        "\nNo complaint types met both priority thresholds."
    )


# ==========================================
# 12. CHART 5: AVERAGE VS MEDIAN
# ==========================================

comparison = eligible.sort_values(
    "average_hours",
    ascending=False
).head(10)

comparison[["average_hours", "median_hours"]].plot(
    kind="bar",
    figsize=(12, 7)
)

plt.title("Average vs Median Resolution Time")
plt.xlabel("Complaint Type")
plt.ylabel("Resolution Time (Hours)")
plt.xticks(rotation=45, ha="right")
plt.legend(["Average", "Median"])
plt.tight_layout()
plt.show()


# ==========================================
# 13. FINAL BUSINESS INSIGHTS
# ==========================================

highest_volume_complaint = complaint_volume.idxmax()

highest_volume_borough = df["borough"].value_counts().idxmax()

print("\n==========================================")
print("       URBAN PULSE - FINAL INSIGHTS")
print("==========================================")

print(
    "Total complaints:",
    len(df)
)

print(
    "Valid resolution records:",
    valid_mask.sum()
)

print(
    "Missing or invalid resolution records:",
    (~valid_mask).sum()
)

print(
    "Highest complaint volume borough:",
    highest_volume_borough
)

print(
    "Most frequently reported complaint type:",
    highest_volume_complaint
)

print(
    "Number of high-volume / longer-resolution candidates:",
    len(priority_candidates)
)

if not priority_candidates.empty:

    print("\nMain complaint categories for further investigation:")

    print(
        priority_candidates[
            [
                "total_complaints",
                "average_hours",
                "median_hours",
                "valid_records"
            ]
        ].round(2)
    )

print("\nEDA Part 5 completed successfully!")

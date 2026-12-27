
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
# 2. DATA PREPARATION
# ==========================================

# Convert resolution_hours to numeric
df["resolution_hours"] = pd.to_numeric(
    df["resolution_hours"],
    errors="coerce"
)

# Keep only valid resolution times
valid_df = df[
    df["resolution_hours"].notna()
    & (df["resolution_hours"] >= 0)
].copy()

print("\n--- DATA VALIDATION ---")
print("Total records:", len(df))
print("Valid resolution records:", len(valid_df))
print("Excluded resolution records:", len(df) - len(valid_df))


# ==========================================
# 3. RESOLUTION PERFORMANCE BY BOROUGH
# ==========================================

borough_resolution = (
    valid_df.groupby("borough")
    .agg(
        complaint_count=("resolution_hours", "count"),
        average_hours=("resolution_hours", "mean"),
        median_hours=("resolution_hours", "median")
    )
    .sort_values("average_hours", ascending=False)
)

print("\n--- RESOLUTION PERFORMANCE BY BOROUGH ---")
print(borough_resolution.round(2))


# ==========================================
# 4. TOTAL COMPLAINT VOLUME BY BOROUGH
# ==========================================

borough_volume = (
    df.groupby("borough")
    .size()
    .sort_values(ascending=False)
)

print("\n--- TOTAL COMPLAINT VOLUME BY BOROUGH ---")
print(borough_volume)


# ==========================================
# 5. COMPLAINT TYPES WITH LONGER
#    RESOLUTION TIMES
# ==========================================

complaint_resolution = (
    valid_df.groupby("complaint_type")
    .agg(
        valid_records=("resolution_hours", "count"),
        average_hours=("resolution_hours", "mean"),
        median_hours=("resolution_hours", "median")
    )
)

# Count all complaints for each complaint type
complaint_volume = (
    df.groupby("complaint_type")
    .size()
    .rename("total_complaints")
)

# Combine complaint volume and resolution statistics
complaint_analysis = complaint_volume.to_frame().join(
    complaint_resolution
)

# Keep complaint types with at least 30 valid resolution records
reliable_complaints = complaint_analysis[
    complaint_analysis["valid_records"] >= 30
].copy()

# Sort by average resolution time
slow_complaints = reliable_complaints.sort_values(
    "average_hours",
    ascending=False
)

print("\n--- TOP 10 COMPLAINT TYPES BY AVERAGE RESOLUTION TIME ---")
print(slow_complaints.head(10).round(2))


# ==========================================
# 6. HIGH-VOLUME COMPLAINT TYPES
# ==========================================

high_volume_complaints = complaint_analysis.sort_values(
    "total_complaints",
    ascending=False
)

print("\n--- TOP 10 HIGH-VOLUME COMPLAINT TYPES ---")
print(high_volume_complaints.head(10).round(2))


# ==========================================
# 7. HIGH-VOLUME AND LONG-RESOLUTION
#    COMPLAINT TYPES
# ==========================================

# Use the median complaint volume as a simple
# exploratory threshold for high-volume categories.
volume_threshold = complaint_analysis["total_complaints"].median()

# Use the median average resolution time among
# complaint types with at least 30 valid records.
time_threshold = reliable_complaints["average_hours"].median()

priority_candidates = reliable_complaints[
    (reliable_complaints["total_complaints"] >= volume_threshold)
    & (reliable_complaints["average_hours"] >= time_threshold)
].sort_values(
    "average_hours",
    ascending=False
)

print("\n--- HIGH-VOLUME AND LONG-RESOLUTION CANDIDATES ---")
print(priority_candidates.round(2))

print("\nVolume threshold:", round(volume_threshold, 2))
print("Resolution-time threshold:", round(time_threshold, 2))


# ==========================================
# 8. CHART 1: AVERAGE RESOLUTION TIME
#    BY BOROUGH
# ==========================================

plt.figure(figsize=(10, 6))

borough_resolution["average_hours"].sort_values().plot(
    kind="barh"
)

plt.title("Average Complaint Resolution Time by Borough")
plt.xlabel("Average Resolution Time (Hours)")
plt.ylabel("Borough")
plt.tight_layout()
plt.show()


# ==========================================
# 9. CHART 2: COMPLAINT VOLUME BY BOROUGH
# ==========================================

plt.figure(figsize=(10, 6))

borough_volume.plot(kind="bar")

plt.title("Total Complaints by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Complaints")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# ==========================================
# 10. CHART 3: TOP 10 SLOWER
#     COMPLAINT TYPES
# ==========================================

plt.figure(figsize=(11, 7))

slow_complaints.head(10)["average_hours"].sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Complaint Types by Average Resolution Time")
plt.xlabel("Average Resolution Time (Hours)")
plt.ylabel("Complaint Type")
plt.tight_layout()
plt.show()


# ==========================================
# 11. CHART 4: TOP 10 HIGH-VOLUME
#     COMPLAINT TYPES
# ==========================================

plt.figure(figsize=(11, 7))

high_volume_complaints.head(10)["total_complaints"].sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Complaint Types by Volume")
plt.xlabel("Number of Complaints")
plt.ylabel("Complaint Type")
plt.tight_layout()
plt.show()


# ==========================================
# 12. CHART 5: HIGH-VOLUME VS
#     RESOLUTION TIME
# ==========================================

plt.figure(figsize=(11, 7))

plt.scatter(
    reliable_complaints["total_complaints"],
    reliable_complaints["average_hours"],
    alpha=0.6
)

plt.title("Complaint Volume vs Average Resolution Time")
plt.xlabel("Total Number of Complaints")
plt.ylabel("Average Resolution Time (Hours)")
plt.tight_layout()
plt.show()


# ==========================================
# 13. FINAL BUSINESS INSIGHTS
# ==========================================

highest_volume_borough = borough_volume.idxmax()

slowest_borough = borough_resolution["average_hours"].idxmax()

slowest_complaint = slow_complaints["average_hours"].idxmax()

highest_volume_complaint = high_volume_complaints[
    "total_complaints"
].idxmax()

print("\n==========================================")
print("       URBAN PULSE - BUSINESS INSIGHTS")
print("==========================================")

print(
    "Highest complaint volume borough:",
    highest_volume_borough
)

print(
    "Slowest average resolution borough:",
    slowest_borough
)

print(
    "Complaint type with highest average resolution time:",
    slowest_complaint
)

print(
    "Most frequently reported complaint type:",
    highest_volume_complaint
)

print("\nAdvanced EDA completed successfully!")

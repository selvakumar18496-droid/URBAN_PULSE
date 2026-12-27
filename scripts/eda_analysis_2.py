
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------
# Load Dataset
# --------------------------------

df = pd.read_csv(
    r"C:\URBAN_PULSE\data\cleaned\urban_pulse_cleaned.csv"
)

df["created_date"] = pd.to_datetime(df["created_date"])

# --------------------------------
# 1. Dataset Date Range Analysis
# --------------------------------

print("\n--- DATASET DATE RANGE ---")

print("Earliest complaint:", df["created_date"].min())
print("Latest complaint:", df["created_date"].max())

# --------------------------------
# 2. Monthly Complaint Trends
# --------------------------------

df["month"] = df["created_date"].dt.to_period("M").astype(str)

monthly_complaints = (
    df["month"].value_counts().sort_index()
)

print("\nMonthly Complaints:")
print(monthly_complaints)

plt.figure(figsize=(12, 6))
monthly_complaints.plot(kind="line", marker="o")

plt.title("Monthly Complaint Trends")
plt.xlabel("Month")
plt.ylabel("Number of Complaints")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# --------------------------------
# 3. Complaints by Borough
# --------------------------------

plt.figure(figsize=(10, 6))

sns.countplot(
    data=df,
    x="borough",
    order=df["borough"].value_counts().index
)

plt.title("Complaints by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Complaints")
plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

# --------------------------------
# 4. Valid Resolution Analysis
# --------------------------------

valid_resolution = df[
    df["resolution_hours"].notna()
    & (df["resolution_hours"] >= 0)
]

resolution_summary = (
    valid_resolution
    .groupby("complaint_type")
    .agg(
        average_hours=("resolution_hours", "mean"),
        complaint_count=("resolution_hours", "count")
    )
    .sort_values(
        by="average_hours",
        ascending=False
    )
)

print("\nTop 10 Complaint Types by Average Resolution Time:")
print(resolution_summary.head(10).round(2))

# --------------------------------
# 5. Reliable Resolution Analysis
# --------------------------------

reliable_summary = (
    resolution_summary[
        resolution_summary["complaint_count"] >= 30
    ]
    .sort_values(
        by="average_hours",
        ascending=False
    )
    .head(10)
)

print("\nTop 10 Complaint Types (Minimum 30 Records):")
print(reliable_summary.round(2))

# --------------------------------
# 6. Resolution Time Visualization
# --------------------------------

plt.figure(figsize=(12, 6))

sns.barplot(
    data=reliable_summary.reset_index(),
    x="average_hours",
    y="complaint_type"
)

plt.title(
    "Top 10 Complaint Types by Average Resolution Time"
)
plt.xlabel("Average Resolution Time (Hours)")
plt.ylabel("Complaint Type")

plt.tight_layout()
plt.show()

# --------------------------------
# Analysis Completed
# --------------------------------

print("\nEDA Analysis Completed Successfully!")


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------
# Load Dataset
# --------------------------------

df = pd.read_csv(
    r"C:\URBAN_PULSE\data\cleaned\urban_pulse_cleaned.csv"
)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# --------------------------------
# 1. Complaint Count by Borough
# --------------------------------

print("\n--- COMPLAINTS BY BOROUGH ---")

borough_complaints = (
    df["borough"]
    .value_counts()
)

print(borough_complaints)

plt.figure(figsize=(10, 6))

sns.barplot(
    x=borough_complaints.index,
    y=borough_complaints.values
)

plt.title("Total Complaints by Borough")
plt.xlabel("Borough")
plt.ylabel("Number of Complaints")
plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

# --------------------------------
# 2. Top 5 Complaint Types in Each Borough
# --------------------------------

print("\n--- TOP 5 COMPLAINT TYPES BY BOROUGH ---")

top_complaints = (
    df.groupby(["borough", "complaint_type"])
    .size()
    .reset_index(name="complaint_count")
)

top_5_by_borough = (
    top_complaints
    .sort_values(
        ["borough", "complaint_count"],
        ascending=[True, False]
    )
    .groupby("borough")
    .head(5)
)

print(top_5_by_borough.to_string(index=False))

# --------------------------------
# 3. Complaint Type vs Borough
# --------------------------------

top_10_types = df["complaint_type"].value_counts().head(10).index

borough_complaint_pivot = pd.crosstab(
    df["complaint_type"],
    df["borough"]
)

borough_complaint_pivot = borough_complaint_pivot.loc[
    borough_complaint_pivot.index.isin(top_10_types)
]

print("\n--- TOP 10 COMPLAINT TYPES BY BOROUGH ---")
print(borough_complaint_pivot)

plt.figure(figsize=(12, 8))

sns.heatmap(
    borough_complaint_pivot,
    annot=True,
    fmt="d",
    cmap="YlOrRd"
)

plt.title("Complaint Types Across NYC Boroughs")
plt.xlabel("Borough")
plt.ylabel("Complaint Type")
plt.tight_layout()
plt.show()


# --------------------------------
# 4. Borough-wise Complaint Percentage
# --------------------------------

borough_percentage = (
    borough_complaint_pivot
    .div(borough_complaint_pivot.sum(axis=0), axis=1)
    * 100
)

print("\n--- BOROUGH-WISE COMPLAINT PERCENTAGES ---")

print(borough_percentage.round(2))

plt.figure(figsize=(12, 8))

sns.heatmap(
    borough_percentage,
    annot=True,
    fmt=".1f",
    cmap="Blues"
)

plt.title("Complaint Type Percentage by Borough")
plt.xlabel("Borough")
plt.ylabel("Complaint Type")

plt.tight_layout()
plt.show()


# --------------------------------
# 5. Geographic Data Cleaning
# --------------------------------

geo_df = df.dropna(
    subset=["latitude", "longitude"]
).copy()

geo_df = geo_df[
    geo_df["latitude"].between(40.4, 41.0)
    & geo_df["longitude"].between(-74.3, -73.6)
]

print("\n--- GEOGRAPHIC DATA VALIDATION ---")

print("Total records:", len(df))
print("Records with valid geographic coordinates:", len(geo_df))
print("Records excluded:", len(df) - len(geo_df))

# --------------------------------
# 6. Geographic Complaint Distribution
# --------------------------------

plt.figure(figsize=(10, 8))

sns.scatterplot(
    data=geo_df,
    x="longitude",
    y="latitude",
    hue="borough",
    alpha=0.4,
    s=12
)

plt.title("Geographic Distribution of NYC Complaints")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.legend(title="Borough")
plt.tight_layout()
plt.show()

# --------------------------------
# 7. Complaint Hotspot Analysis
# --------------------------------

plt.figure(figsize=(10, 8))

plt.hexbin(
    geo_df["longitude"],
    geo_df["latitude"],
    gridsize=40,
    cmap="Reds",
    mincnt=1
)

plt.colorbar(label="Number of Complaints")

plt.title("NYC Complaint Hotspots")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.tight_layout()
plt.show()

# --------------------------------
# 8. Final Summary
# --------------------------------

print("\n--- GEOGRAPHIC ANALYSIS SUMMARY ---")

print("Highest complaint borough:", borough_complaints.idxmax())
print("Highest complaint count:", borough_complaints.max())

print("\nGeographic analysis completed successfully!")

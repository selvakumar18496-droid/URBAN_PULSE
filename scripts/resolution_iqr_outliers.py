
import pandas as pd

# Load cleaned dataset
file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

# Select valid resolution records
valid_df = df[
    (df["valid_resolution_time"] == True) &
    (df["resolution_hours"].notna())
].copy()

# Calculate quartiles and IQR
Q1 = valid_df["resolution_hours"].quantile(0.25)
Q3 = valid_df["resolution_hours"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - (1.5 * IQR)
upper_bound = Q3 + (1.5 * IQR)

# Identify outliers
outliers = valid_df[
    (valid_df["resolution_hours"] < lower_bound) |
    (valid_df["resolution_hours"] > upper_bound)
]

print("\n===== IQR OUTLIER INVESTIGATION =====")
print("Q1:", round(Q1, 2), "hours")
print("Q3:", round(Q3, 2), "hours")
print("IQR:", round(IQR, 2), "hours")
print("Lower Bound:", round(lower_bound, 2), "hours")
print("Upper Bound:", round(upper_bound, 2), "hours")

print("\nTotal valid records:", len(valid_df))
print("Total outliers:", len(outliers))
print("Outlier percentage:", round(len(outliers) / len(valid_df) * 100, 2), "%")

print("\n===== TOP 15 LONGEST RESOLUTION DURATIONS =====")
print(
    outliers.nlargest(15, "resolution_hours")[
        ["unique_key", "complaint_type", "agency_name", "resolution_hours"]
    ].to_string(index=False)
)

# Save outlier records
outliers.to_csv(
    "data/cleaned/resolution_iqr_outliers.csv",
    index=False
)

print("\nOutlier records saved successfully!")


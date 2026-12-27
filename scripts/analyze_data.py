import pandas as pd
import numpy as np

df = pd.read_csv(
    "data/cleaned/urban_pulse_cleaned.csv",
    parse_dates=[
        "created_date",
        "closed_date",
        "due_date",
        "resolution_action_updated_date"
    ]
)

print("Dataset loaded successfully!")
print("Shape:", df.shape)

print("\n--- DATA QUALITY VALIDATION ---")

# Check total records
print("Total records:", len(df))

# Check duplicate IDs
print(
    "Duplicate IDs:",
    df["unique_key"].duplicated().sum()
)

# Check missing values
print(
    "Total missing values:",
    df.isnull().sum().sum()
)

# Check negative resolution hours
print(
    "Negative resolution hours:",
    (df["resolution_hours"] < 0).sum()
)

# Check invalid coordinates
print(
    "Invalid latitude:",
    (~df["latitude"].between(40, 42) & df["latitude"].notna()).sum()
)

print(
    "Invalid longitude:",
    (~df["longitude"].between(-75, -72) & df["longitude"].notna()).sum()
)

# Select valid resolution durations
resolution = df.loc[
    np.isfinite(df["resolution_hours"])
    & (df["resolution_hours"] >= 0),
    "resolution_hours"
]

print("Valid resolution records:", len(resolution))
print("Excluded resolution records:", len(df) - len(resolution))

print("\n--- CENTRAL TENDENCY ---")

print("Mean:", resolution.mean())

print("Median:", resolution.median())

print("Mode:", resolution.mode().head())

print("\n--- SPREAD ANALYSIS ---")

print("Minimum:", resolution.min())

print("Maximum:", resolution.max())

print("Range:", resolution.max() - resolution.min())

print("Q1:", resolution.quantile(0.25))

print("Q2:", resolution.quantile(0.50))

print("Q3:", resolution.quantile(0.75))

print("Variance:", resolution.var())

print("Standard Deviation:", resolution.std())

print("\n--- SKEWNESS ANALYSIS ---")

print("Skewness:", resolution.skew())

Q1 = resolution.quantile(0.25)

Q3 = resolution.quantile(0.75)

IQR = Q3 - Q1

lower_limit = Q1 - 1.5 * IQR

upper_limit = Q3 + 1.5 * IQR

outliers = resolution[
    (resolution < lower_limit) |
    (resolution > upper_limit)
]

print("\n--- OUTLIER ANALYSIS ---")

print("IQR:", IQR)

print("Lower limit:", lower_limit)

print("Upper limit:", upper_limit)

print("Total outliers:", len(outliers))

import matplotlib.pyplot as plt
import seaborn as sns

#Histogram
plt.figure(figsize=(10, 5))

sns.histplot(
    resolution,
    bins=50,
    kde=True
)

plt.title("NYC 311 Resolution Time Distribution")

plt.xlabel("Resolution Hours")

plt.ylabel("Number of Complaints")

plt.show()

#Boxplot
plt.figure(figsize=(10, 5))

sns.boxplot(x=resolution)

plt.title("Resolution Time Outlier Detection")

plt.xlabel("Resolution Hours")

plt.show()

negative_records = df[df['resolution_hours'] < 0]

print(negative_records[
    ['created_date', 'closed_date', 'resolution_hours']
])
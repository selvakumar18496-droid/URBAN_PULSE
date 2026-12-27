
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned dataset
file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"
df = pd.read_csv(file_path)

# Select valid resolution records
valid_df = df[
    (df["valid_resolution_time"] == True) &
    (df["resolution_hours"].notna())
].copy()

resolution = valid_df["resolution_hours"]

# Calculate distribution statistics
print("\n===== RESOLUTION TIME DISTRIBUTION =====")
print("Mean:", round(resolution.mean(), 2))
print("Median:", round(resolution.median(), 2))
print("Skewness:", round(resolution.skew(), 2))
print("Kurtosis:", round(resolution.kurt(), 2))

if resolution.skew() > 0:
    print("Distribution: Right-skewed")
elif resolution.skew() < 0:
    print("Distribution: Left-skewed")
else:
    print("Distribution: Approximately symmetric")

# Create histogram
plt.figure(figsize=(10, 6))
plt.hist(resolution, bins=50, edgecolor="black")
plt.title("Distribution of Resolution Durations")
plt.xlabel("Resolution Duration (Hours)")
plt.ylabel("Number of Requests")
plt.tight_layout()

plt.savefig(
    "reports/resolution_time_distribution.png",
    dpi=300
)

plt.show()

# Create boxplot
plt.figure(figsize=(10, 4))
plt.boxplot(resolution, orientation="horizontal")
plt.title("Boxplot of Resolution Durations")
plt.xlabel("Resolution Duration (Hours)")
plt.tight_layout()

plt.savefig(
    "reports/resolution_time_boxplot.png",
    dpi=300
)

plt.show()

print("\nDistribution charts saved in reports folder.")

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load cleaned dataset
df = pd.read_csv(r"C:\URBAN_PULSE\data\cleaned\urban_pulse_cleaned.csv")

# 1. Top 10 complaint types
top_complaints = df['complaint_type'].value_counts().head(10)

print("\nTop 10 Complaint Types:")
print(top_complaints)

# 2. Complaints by borough
borough_counts = df['borough'].value_counts()

print("\nComplaints by Borough:")
print(borough_counts)

# 3. Top 10 complaint chart
plt.figure(figsize=(12, 6))

sns.barplot(
    x=top_complaints.values,
    y=top_complaints.index
)

plt.title("Top 10 NYC Complaint Types")
plt.xlabel("Number of Complaints")
plt.ylabel("Complaint Type")

plt.tight_layout()
plt.show()
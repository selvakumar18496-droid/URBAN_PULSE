import pandas as pd

df = pd.read_csv("data/raw/urban_pulse_raw.csv")

print("First 5 records:")
print(df.head())

print("\nDataset Information:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())
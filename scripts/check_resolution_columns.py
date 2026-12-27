
import pandas as pd

file_path = "data/cleaned/urban_pulse_cleaned_latest.csv"

df = pd.read_csv(file_path)

print("Columns related to resolution or duration:")

for column in df.columns:
    if "resolution" in column.lower() or "duration" in column.lower():
        print(column)

print("\nDataset shape:", df.shape)

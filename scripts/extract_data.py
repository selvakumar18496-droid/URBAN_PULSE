
import requests
import pandas as pd
import time
import os
from pathlib import Path

# --------------------------------------------------
# 1. NYC 311 API CONFIGURATION
# --------------------------------------------------

API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

SELECTED_FIELDS = [
    "unique_key",
    "created_date",
    "closed_date",
    "due_date",
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "incident_zip",
    "incident_address",
    "address_type",
    "facility_type",
    "status",
    "resolution_description",
    "resolution_action_updated_date",
    "community_board",
    "borough",
    "latitude",
    "longitude",
    "location",
    "open_data_channel_type",
    "park_facility_name",
    "park_borough",
    "vehicle_type",
    "cross_street_1",
    "cross_street_2"
]

# --------------------------------------------------
# 2. EXTRACTION SETTINGS
# --------------------------------------------------

PAGE_SIZE = 5000
TOTAL_RECORDS = 100000
MAX_RETRIES = 3

# Project folder
PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_FOLDER = PROJECT_DIR / "data" / "raw"
RAW_FOLDER.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RAW_FOLDER / "urban_pulse_raw.csv"

# --------------------------------------------------
# 3. API SESSION
# --------------------------------------------------

session = requests.Session()

session.headers.update({
    "User-Agent": "URBAN_PULSE_Analytics_Project"
})

all_data = []

print("=" * 55)
print("URBAN PULSE - NYC 311 DATA EXTRACTION")
print("=" * 55)

# --------------------------------------------------
# 4. PAGINATED DATA EXTRACTION
# --------------------------------------------------

for offset in range(0, TOTAL_RECORDS, PAGE_SIZE):

    params = {
        "$select": ",".join(SELECTED_FIELDS),
        "$limit": PAGE_SIZE,
        "$offset": offset,
        "$order": "created_date DESC, unique_key DESC"
    }

    batch = []

    print(f"\nRequesting records from offset: {offset}")

    # Retry handling
    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = session.get(
                API_URL,
                params=params,
                timeout=60
            )

            response.raise_for_status()

            batch = response.json()

            if not isinstance(batch, list):
                raise ValueError("Unexpected API response format.")

            break

        except (
            requests.exceptions.RequestException,
            ValueError
        ) as error:

            print(f"Attempt {attempt} failed: {error}")

            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"Unable to download batch at offset {offset}"
                ) from error

            wait_time = 2 ** attempt

            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    # Stop if API returns no records
    if not batch:
        print("No more records available.")
        break

    all_data.extend(batch)

    print(
        f"Batch downloaded: {len(batch):,} | "
        f"Total downloaded: {len(all_data):,}"
    )

    # Small delay between API requests
    time.sleep(0.5)

# --------------------------------------------------
# 5. CONVERT TO DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(
    all_data,
    columns=SELECTED_FIELDS
)

print("\n" + "=" * 55)
print("EXTRACTION VALIDATION")
print("=" * 55)

print("Expected records:", f"{TOTAL_RECORDS:,}")
print("Actual records:", f"{len(df):,}")
print("Total columns:", len(df.columns))

# Validate record count
if len(df) != TOTAL_RECORDS:

    raise ValueError(
        f"Record count mismatch! "
        f"Expected {TOTAL_RECORDS}, got {len(df)}."
    )

# Validate unique complaint IDs
if df["unique_key"].isna().any():

    raise ValueError("Missing complaint IDs detected.")

duplicate_ids = df["unique_key"].duplicated().sum()

print("Duplicate IDs:", duplicate_ids)

if duplicate_ids > 0:

    raise ValueError(
        f"Found {duplicate_ids} duplicate complaint IDs."
    )

# --------------------------------------------------
# 6. SAVE RAW DATA SNAPSHOT
# --------------------------------------------------

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nRaw data saved successfully!")
print("File location:", OUTPUT_FILE)

# --------------------------------------------------
# 7. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 55)
print("DATA EXTRACTION COMPLETED SUCCESSFULLY")
print("=" * 55)

print("Total records:", f"{len(df):,}")
print("Total columns:", len(df.columns))
print("Duplicate IDs:", duplicate_ids)
print("Output file:", OUTPUT_FILE)

print("\nSample records:")
print(df.head())

# Close API session
session.close()

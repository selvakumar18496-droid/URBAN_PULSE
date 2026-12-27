
import os
import time
import pandas as pd
import numpy as np
import mysql.connector

from pathlib import Path
from datetime import datetime

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

CSV_FILE = (
    PROJECT_DIR
    / "data"
    / "cleaned"
    / "urban_pulse_cleaned_latest.csv"
)

DATABASE = "urban_pulse"

STAGING_TABLE = "urban_pulse_data_staging"
TARGET_TABLE = "urban_pulse_data_latest"

BATCH_SIZE = 1000
MAX_RETRIES = 3

# --------------------------------------------------
# 2. DATABASE CREDENTIALS
# --------------------------------------------------

DB_PASSWORD = os.getenv("URBANPULSE_DB_PASSWORD")

if not DB_PASSWORD:
    raise EnvironmentError(
        "URBANPULSE_DB_PASSWORD environment variable is not set."
    )

if not CSV_FILE.exists():
    raise FileNotFoundError(
        f"Cleaned CSV file not found: {CSV_FILE}"
    )

# --------------------------------------------------
# 3. LOAD CLEANED DATA
# --------------------------------------------------

print("=" * 55)
print("URBAN PULSE - MYSQL DATA IMPORT")
print("=" * 55)

df = pd.read_csv(CSV_FILE, low_memory=False)

print("CSV records:", len(df))
print("CSV columns:", len(df.columns))

if df.empty:
    raise ValueError("The cleaned CSV contains no records.")

if df["unique_key"].isna().any():
    raise ValueError("Missing unique_key values detected.")

if df["unique_key"].duplicated().any():
    raise ValueError("Duplicate unique_key values detected.")

# --------------------------------------------------
# 4. DEFINE MYSQL COLUMN TYPES
# --------------------------------------------------

date_columns = [
    "created_date",
    "closed_date",
    "due_date",
    "resolution_action_updated_date"
]

numeric_columns = [
    "latitude",
    "longitude",
    "resolution_hours"
]

integer_columns = [
    "created_year",
    "created_month",
    "created_hour"
]

boolean_columns = [
    "is_closed",
    "invalid_created_date",
    "invalid_date_order",
    "invalid_coordinates",
    "invalid_resolution_time",
    "valid_resolution_time"
]

column_types = {}

for column in df.columns:

    if column == "unique_key":
        column_types[column] = "BIGINT"

    elif column in date_columns:
        column_types[column] = "DATETIME"

    elif column in numeric_columns:
        column_types[column] = "DOUBLE"

    elif column in integer_columns:
        column_types[column] = "INT"

    elif column in boolean_columns:
        column_types[column] = "TINYINT(1)"

    elif column == "created_weekday":
        column_types[column] = "VARCHAR(20)"

    else:
        column_types[column] = "TEXT"

# --------------------------------------------------
# 5. PREPARE DATA TYPES
# --------------------------------------------------

for column in date_columns:

    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )

for column in numeric_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Convert pandas missing values to Python None
df = df.astype(object).where(pd.notna(df), None)

def convert_value(value):

    if value is None:
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if isinstance(value, np.generic):
        return value.item()

    return value

columns = list(df.columns)

column_names = ", ".join(
    f"`{column}`" for column in columns
)

placeholders = ", ".join(
    ["%s"] * len(columns)
)

insert_query = f"""
INSERT INTO `{STAGING_TABLE}` ({column_names})
VALUES ({placeholders})
"""

# --------------------------------------------------
# 6. MYSQL CONNECTION
# --------------------------------------------------

def create_connection():

    return mysql.connector.connect(
        host="localhost",
        user="urbanpulse_user",
        password=DB_PASSWORD,
        database=DATABASE,
        connection_timeout=30
    )

connection = create_connection()
cursor = connection.cursor()

try:

    # --------------------------------------------------
    # 7. CREATE STAGING TABLE
    # --------------------------------------------------

    print("\nCreating staging table...")

    cursor.execute(
        f"DROP TABLE IF EXISTS `{STAGING_TABLE}`"
    )

    definitions = []

    for column in columns:

        definitions.append(
            f"`{column}` {column_types[column]} NULL"
        )

    create_table_query = f"""
    CREATE TABLE `{STAGING_TABLE}` (
        {", ".join(definitions)}
    )
    """

    cursor.execute(create_table_query)

    print("Staging table created successfully.")

    # --------------------------------------------------
    # 8. BATCH INSERT WITH RETRY HANDLING
    # --------------------------------------------------

    total_records = len(df)

    print("\nStarting batch insertion...")

    for start in range(0, total_records, BATCH_SIZE):

        batch = df.iloc[
            start:start + BATCH_SIZE
        ]

        values = [
            tuple(convert_value(value) for value in row)
            for row in batch.itertuples(
                index=False,
                name=None
            )
        ]

        inserted = False

        for attempt in range(1, MAX_RETRIES + 1):

            try:

                if not connection.is_connected():
                    connection.reconnect(
                        attempts=3,
                        delay=2
                    )

                cursor.executemany(
                    insert_query,
                    values
                )

                connection.commit()

                inserted = True
                break

            except mysql.connector.Error as error:

                connection.rollback()

                print(
                    f"Batch failed. Attempt {attempt}: {error}"
                )

                if attempt == MAX_RETRIES:
                    raise

                time.sleep(2 * attempt)

        if not inserted:
            raise RuntimeError(
                f"Unable to insert batch starting at {start}."
            )

        print(
            f"Inserted {min(start + BATCH_SIZE, total_records):,}"
            f" / {total_records:,} records"
        )

    # --------------------------------------------------
    # 9. STAGING VALIDATION
    # --------------------------------------------------

    print("\nValidating staging table...")

    cursor.execute(
        f"SELECT COUNT(*) FROM `{STAGING_TABLE}`"
    )

    staged_count = cursor.fetchone()[0]

    cursor.execute(
        f"""
        SELECT COUNT(DISTINCT unique_key)
        FROM `{STAGING_TABLE}`
        """
    )

    unique_count = cursor.fetchone()[0]

    print("Expected records:", total_records)
    print("Staged records:", staged_count)
    print("Unique complaint IDs:", unique_count)

    if staged_count != total_records:
        raise ValueError(
            "Staging record count validation failed."
        )

    if unique_count != total_records:
        raise ValueError(
            "Staging duplicate ID validation failed."
        )

    # --------------------------------------------------
    # 10. SAFE PUBLISHING
    # --------------------------------------------------

    print("\nPublishing validated dataset...")

    cursor.execute(
        "SHOW TABLES LIKE %s",
        (TARGET_TABLE,)
    )

    target_exists = cursor.fetchone() is not None

    if target_exists:

        backup_suffix = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        backup_table = (
            f"urban_pulse_data_backup_{backup_suffix}"
        )

        cursor.execute(
            f"""
            RENAME TABLE
            `{TARGET_TABLE}` TO `{backup_table}`,
            `{STAGING_TABLE}` TO `{TARGET_TABLE}`
            """
        )

        print("Previous latest table preserved as:", backup_table)

    else:

        cursor.execute(
            f"""
            RENAME TABLE
            `{STAGING_TABLE}` TO `{TARGET_TABLE}`
            """
        )

    print("New dataset published successfully.")

    # --------------------------------------------------
    # 11. FINAL VALIDATION
    # --------------------------------------------------

    cursor.execute(
        f"SELECT COUNT(*) FROM `{TARGET_TABLE}`"
    )

    final_count = cursor.fetchone()[0]

    print("\n" + "=" * 55)
    print("MYSQL IMPORT COMPLETED SUCCESSFULLY")
    print("=" * 55)

    print("Final records:", final_count)
    print("Final columns:", len(columns))
    print("Published table:", TARGET_TABLE)

    if final_count != total_records:
        raise ValueError(
            "Final table record count does not match CSV."
        )

finally:

    cursor.close()
    connection.close()

print("\nDatabase connection closed.")


import os
import mysql.connector

password = os.getenv("URBANPULSE_DB_PASSWORD")

if not password:
    raise ValueError("MySQL password environment variable is not set!")

connection = mysql.connector.connect(
    host="localhost",
    user="urbanpulse_user",
    password=password,
    database="urban_pulse"
)

cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM urban_pulse_data")

print("MySQL connection successful!")
print("Total records:", cursor.fetchone()[0])

cursor.close()
connection.close()

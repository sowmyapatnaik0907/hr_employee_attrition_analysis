
import pandas as pd
import sqlite3
from pathlib import Path

# Find the project folders
python_folder = Path(__file__).resolve().parent
project_folder = python_folder.parent

# Find the cleaned CSV file
csv_candidates = [
    python_folder / "hr_attrition_cleaned.csv",
    project_folder / "hr_attrition_cleaned.csv"
]

csv_path = next(
    (p for p in csv_candidates if p.exists()),
    None
)

if csv_path is None:
    raise FileNotFoundError(
        "Cannot find hr_attrition_cleaned.csv. "
        "Place it inside the HR attrition folder."
    )

# Create/use the SQLite database inside Python folder
db_path = python_folder / "hr_attrition.db"

# Read CSV
df = pd.read_csv(csv_path)

# Load data into SQLite
conn = sqlite3.connect(db_path)

df.to_sql(
    "employee_attrition",
    conn,
    if_exists="replace",
    index=False
)

# Verify inserted records
count = pd.read_sql_query(
    "SELECT COUNT(*) AS total FROM employee_attrition",
    conn
)

conn.close()

print("Data loaded successfully!")
print("Database:", db_path)
print("Total employee records:", count.iloc[0, 0])
print("Table name: employee_attrition")

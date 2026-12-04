
import sqlite3
import pandas as pd

# Connect to SQLite database
connection = sqlite3.connect("hr_attrition.db")

print("=" * 65)
print("HR ATTRITION - DRIVER RANKING ANALYSIS")
print("=" * 65)

# Overall attrition rate
overall_query = """
SELECT
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )
FROM employee_attrition;
"""

overall_rate = pd.read_sql_query(
    overall_query, connection
).iloc[0, 0]

print("\nOverall Attrition Rate:", overall_rate, "%")


# Analyse different employee factors
factors = {
    "Overtime": "OverTime",
    "Job Satisfaction": "JobSatisfaction",
    "Department": "Department",
    "Job Role": "JobRole",
    "Business Travel": "BusinessTravel",
    "Marital Status": "MaritalStatus",
    "Gender": "Gender",
    "Work Life Balance": "WorkLifeBalance"
}

all_results = []

for factor_name, column in factors.items():

    query = f"""
    SELECT
        '{factor_name}' AS Factor,
        CAST({column} AS TEXT) AS Category,

        COUNT(*) AS Total_Employees,

        SUM(
            CASE WHEN Attrition = 'Yes'
            THEN 1 ELSE 0 END
        ) AS Employees_Left,

        ROUND(
            SUM(
                CASE WHEN Attrition = 'Yes'
                THEN 1 ELSE 0 END
            ) * 100.0 / COUNT(*), 2
        ) AS Attrition_Rate

    FROM employee_attrition

    GROUP BY {column}

    HAVING COUNT(*) >= 20
    """

    result = pd.read_sql_query(query, connection)

    all_results.append(result)


# Combine all factor results
driver_results = pd.concat(
    all_results,
    ignore_index=True
)

# Compare each category against overall attrition
driver_results["Difference_From_Overall"] = (
    driver_results["Attrition_Rate"] - overall_rate
).round(2)

# Sort by highest attrition rate
driver_results = driver_results.sort_values(
    by="Attrition_Rate",
    ascending=False
)

# Display results
print("\nTOP 15 HIGH ATTRITION EMPLOYEE GROUPS")

print(
    driver_results.head(15).to_string(index=False)
)

# Save results
driver_results.to_csv(
    "outputs/attrition_driver_ranking.csv",
    index=False
)

print("\nAnalysis saved successfully!")
print("File: outputs/attrition_driver_ranking.csv")

connection.close()

print("\nDRIVER RANKING COMPLETED!")

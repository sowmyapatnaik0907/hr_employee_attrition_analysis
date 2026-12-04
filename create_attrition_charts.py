
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os

# Connect to SQLite database
connection = sqlite3.connect("hr_attrition.db")

# Create output folder if it doesn't exist
os.makedirs("outputs", exist_ok=True)


def create_chart(query, title, filename):

    df = pd.read_sql_query(query, connection)

    # Calculate attrition percentage
    df["Attrition_Rate"] = (
        df["Employees_Left"] / df["Total_Employees"]
    ) * 100

    plt.figure(figsize=(10, 6))

    bars = plt.bar(
        df["Category"].astype(str),
        df["Attrition_Rate"]
    )

    plt.title(title, fontsize=14)
    plt.xlabel("Category")
    plt.ylabel("Attrition Rate (%)")
    plt.xticks(rotation=30, ha="right")

    # Display percentage and employee count
    for bar, rate, count in zip(
        bars,
        df["Attrition_Rate"],
        df["Total_Employees"]
    ):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{rate:.1f}%\n(n={count})",
            ha="center",
            va="bottom"
        )

    plt.tight_layout()
    plt.savefig(f"outputs/{filename}", dpi=300)
    plt.close()

    print(f"Created: outputs/{filename}")


# 1. Attrition by Overtime
create_chart("""
SELECT
    OverTime AS Category,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left
FROM employee_attrition
GROUP BY OverTime
""", "Attrition by Overtime", "overtime_attrition.png")


# 2. Attrition by Department
create_chart("""
SELECT
    Department AS Category,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left
FROM employee_attrition
GROUP BY Department
""", "Attrition by Department", "department_attrition.png")


# 3. Attrition by Job Role
create_chart("""
SELECT
    JobRole AS Category,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left
FROM employee_attrition
GROUP BY JobRole
""", "Attrition by Job Role", "jobrole_attrition.png")


# 4. Attrition by Job Satisfaction
create_chart("""
SELECT
    JobSatisfaction AS Category,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left
FROM employee_attrition
GROUP BY JobSatisfaction
ORDER BY JobSatisfaction
""", "Attrition by Job Satisfaction", "satisfaction_attrition.png")


# 5. Attrition by Years at Company
create_chart("""
SELECT
    CASE
        WHEN YearsAtCompany <= 1 THEN '0-1 years'
        WHEN YearsAtCompany <= 5 THEN '2-5 years'
        WHEN YearsAtCompany <= 10 THEN '6-10 years'
        ELSE 'Above 10 years'
    END AS Category,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left
FROM employee_attrition
GROUP BY Category
ORDER BY
    CASE Category
        WHEN '0-1 years' THEN 1
        WHEN '2-5 years' THEN 2
        WHEN '6-10 years' THEN 3
        ELSE 4
    END
""", "Attrition by Years at Company", "tenure_attrition.png")


connection.close()

print("\nAll 5 attrition charts created successfully!")

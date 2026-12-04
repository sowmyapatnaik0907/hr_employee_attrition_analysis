
import sqlite3
import pandas as pd

# Connect to SQLite database
connection = sqlite3.connect("hr_attrition.db")

print("=" * 60)
print("HR ATTRITION - MAIN BUSINESS INSIGHTS")
print("=" * 60)


# 1. OVERTIME ANALYSIS
query = """
SELECT
    OverTime,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left,
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS Attrition_Rate
FROM employee_attrition
GROUP BY OverTime
ORDER BY Attrition_Rate DESC;
"""

overtime = pd.read_sql_query(query, connection)

print("\n1. OVERTIME ANALYSIS")
print(overtime.to_string(index=False))


# 2. JOB SATISFACTION ANALYSIS
query = """
SELECT
    JobSatisfaction,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left,
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS Attrition_Rate
FROM employee_attrition
GROUP BY JobSatisfaction
ORDER BY Attrition_Rate DESC;
"""

satisfaction = pd.read_sql_query(query, connection)

print("\n2. JOB SATISFACTION ANALYSIS")
print(satisfaction.to_string(index=False))


# 3. MONTHLY INCOME ANALYSIS
query = """
SELECT
    Attrition,
    ROUND(AVG(MonthlyIncome), 2) AS Average_Income
FROM employee_attrition
GROUP BY Attrition;
"""

income = pd.read_sql_query(query, connection)

print("\n3. MONTHLY INCOME ANALYSIS")
print(income.to_string(index=False))


# 4. DEPARTMENT ANALYSIS
query = """
SELECT
    Department,
    COUNT(*) AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left,
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS Attrition_Rate
FROM employee_attrition
GROUP BY Department
ORDER BY Attrition_Rate DESC;
"""

department = pd.read_sql_query(query, connection)

print("\n4. DEPARTMENT ANALYSIS")
print(department.to_string(index=False))


# 5. YEARS AT COMPANY ANALYSIS
query = """
SELECT
    CASE
        WHEN YearsAtCompany <= 2 THEN '0-2 Years'
        WHEN YearsAtCompany <= 5 THEN '3-5 Years'
        WHEN YearsAtCompany <= 10 THEN '6-10 Years'
        ELSE 'Above 10 Years'
    END AS Experience_Group,

    COUNT(*) AS Total_Employees,

    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        AS Employees_Left,

    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS Attrition_Rate

FROM employee_attrition
GROUP BY Experience_Group
ORDER BY Attrition_Rate DESC;
"""

experience = pd.read_sql_query(query, connection)

print("\n5. EXPERIENCE ANALYSIS")
print(experience.to_string(index=False))


connection.close()

print("\nINSIGHTS ANALYSIS COMPLETED!")

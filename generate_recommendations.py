
import sqlite3
import pandas as pd
import os

# Connect to database
connection = sqlite3.connect("hr_attrition.db")

os.makedirs("outputs", exist_ok=True)

recommendations = []

# Get overall attrition rate
overall = pd.read_sql_query("""
SELECT
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
""", connection)

overall_rate = (
    overall.loc[0, "Left_Count"] /
    overall.loc[0, "Total"]
) * 100


# 1. OVERTIME RECOMMENDATION
overtime = pd.read_sql_query("""
SELECT
    OverTime,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY OverTime
""", connection)

overtime["Rate"] = overtime["Left_Count"] / overtime["Total"] * 100

yes = overtime[overtime["OverTime"] == "Yes"]
no = overtime[overtime["OverTime"] == "No"]

if not yes.empty and not no.empty:
    if yes.iloc[0]["Rate"] > no.iloc[0]["Rate"]:
        recommendations.append(
            "WORKLOAD MANAGEMENT: Employees working overtime "
            "have higher attrition. Review overtime schedules, "
            "work distribution and employee workload."
        )


# 2. DEPARTMENT RECOMMENDATION
department = pd.read_sql_query("""
SELECT
    Department,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY Department
HAVING COUNT(*) >= 20
""", connection)

department["Rate"] = department["Left_Count"] / department["Total"] * 100

high_department = department.loc[department["Rate"].idxmax()]

if high_department["Rate"] > overall_rate:
    recommendations.append(
        f"DEPARTMENT RETENTION: Investigate the "
        f"{high_department['Department']} department, which has "
        f"{high_department['Rate']:.2f}% attrition. "
        "Review management practices, workload and employee feedback."
    )


# 3. JOB SATISFACTION RECOMMENDATION
satisfaction = pd.read_sql_query("""
SELECT
    JobSatisfaction,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY JobSatisfaction
""", connection)

satisfaction["Rate"] = satisfaction["Left_Count"] / satisfaction["Total"] * 100

low_satisfaction = satisfaction[
    satisfaction["JobSatisfaction"] == 1
]

high_satisfaction = satisfaction[
    satisfaction["JobSatisfaction"] == 4
]

if not low_satisfaction.empty and not high_satisfaction.empty:
    if low_satisfaction.iloc[0]["Rate"] > high_satisfaction.iloc[0]["Rate"]:
        recommendations.append(
            "EMPLOYEE ENGAGEMENT: Employees with low job satisfaction "
            "show higher attrition. Conduct regular feedback surveys "
            "and improve employee engagement programmes."
        )


# 4. NEW EMPLOYEE RETENTION
tenure = pd.read_sql_query("""
SELECT
    CASE
        WHEN YearsAtCompany <= 1 THEN '0-1 Years'
        WHEN YearsAtCompany <= 5 THEN '2-5 Years'
        WHEN YearsAtCompany <= 10 THEN '6-10 Years'
        ELSE 'Above 10 Years'
    END AS Experience_Group,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY Experience_Group
""", connection)

tenure["Rate"] = tenure["Left_Count"] / tenure["Total"] * 100

new_employees = tenure[
    tenure["Experience_Group"] == "0-1 Years"
]

if not new_employees.empty:
    if new_employees.iloc[0]["Rate"] > overall_rate:
        recommendations.append(
            "NEW EMPLOYEE RETENTION: Employees with 0-1 years "
            "of service have above-average attrition. Introduce "
            "mentoring, structured onboarding and regular check-ins."
        )


# 5. GENERAL RECOMMENDATION
recommendations.append(
    "CONTINUOUS MONITORING: Track employee attrition monthly, "
    "conduct exit interviews and regularly evaluate retention "
    "programmes."
)


# Display recommendations
print("=" * 65)
print("HR MANAGEMENT - RECOMMENDATIONS")
print("=" * 65)

for number, recommendation in enumerate(recommendations, start=1):
    print(f"\n{number}. {recommendation}")


# Save recommendations
with open("outputs/hr_recommendations.txt", "w") as file:

    file.write("HR EMPLOYEE ATTRITION - MANAGEMENT RECOMMENDATIONS\n\n")

    for number, recommendation in enumerate(recommendations, start=1):
        file.write(f"{number}. {recommendation}\n\n")

connection.close()

print("\nRecommendations saved successfully!")
print("File: outputs/hr_recommendations.txt")


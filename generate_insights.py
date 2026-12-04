
import sqlite3
import pandas as pd
import os

# Connect to SQLite database
connection = sqlite3.connect("hr_attrition.db")

os.makedirs("outputs", exist_ok=True)

print("=" * 60)
print("HR EMPLOYEE ATTRITION - KEY BUSINESS INSIGHTS")
print("=" * 60)

insights = []

# 1. Overall attrition
overall = pd.read_sql_query("""
SELECT
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
""", connection)

total = overall.loc[0, "Total"]
left = overall.loc[0, "Left_Count"]
overall_rate = left / total * 100

insights.append(
    f"Overall attrition rate is {overall_rate:.2f}%, "
    f"with {left} employees leaving out of {total}."
)


# 2. Overtime insight
overtime = pd.read_sql_query("""
SELECT
    OverTime AS Category,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY OverTime
""", connection)

overtime["Rate"] = overtime["Left_Count"] / overtime["Total"] * 100

high_overtime = overtime.loc[overtime["Rate"].idxmax()]
low_overtime = overtime.loc[overtime["Rate"].idxmin()]

insights.append(
    f"Employees with overtime category '{high_overtime['Category']}' "
    f"have the highest overtime-group attrition rate "
    f"({high_overtime['Rate']:.2f}%)."
)


# 3. Department insight
department = pd.read_sql_query("""
SELECT
    Department AS Category,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY Department
""", connection)

department["Rate"] = department["Left_Count"] / department["Total"] * 100

top_department = department.loc[department["Rate"].idxmax()]

insights.append(
    f"{top_department['Category']} has the highest department-level "
    f"attrition rate ({top_department['Rate']:.2f}%), "
    f"based on {top_department['Total']} employees."
)


# 4. Job role insight
jobrole = pd.read_sql_query("""
SELECT
    JobRole AS Category,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY JobRole
HAVING COUNT(*) >= 20
""", connection)

jobrole["Rate"] = jobrole["Left_Count"] / jobrole["Total"] * 100

top_job = jobrole.loc[jobrole["Rate"].idxmax()]

insights.append(
    f"{top_job['Category']} has the highest attrition rate among "
    f"job roles with at least 20 employees ({top_job['Rate']:.2f}%)."
)


# 5. Job satisfaction insight
satisfaction = pd.read_sql_query("""
SELECT
    JobSatisfaction AS Category,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY JobSatisfaction
""", connection)

satisfaction["Rate"] = satisfaction["Left_Count"] / satisfaction["Total"] * 100

top_satisfaction = satisfaction.loc[satisfaction["Rate"].idxmax()]

insights.append(
    f"Job satisfaction level {top_satisfaction['Category']} "
    f"has the highest attrition rate ({top_satisfaction['Rate']:.2f}%)."
)


# 6. Tenure insight
tenure = pd.read_sql_query("""
SELECT
    CASE
        WHEN YearsAtCompany <= 1 THEN '0-1 Years'
        WHEN YearsAtCompany <= 5 THEN '2-5 Years'
        WHEN YearsAtCompany <= 10 THEN '6-10 Years'
        ELSE 'Above 10 Years'
    END AS Category,
    COUNT(*) AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS Left_Count
FROM employee_attrition
GROUP BY Category
""", connection)

tenure["Rate"] = tenure["Left_Count"] / tenure["Total"] * 100

top_tenure = tenure.loc[tenure["Rate"].idxmax()]

insights.append(
    f"The '{top_tenure['Category']}' tenure group has the highest "
    f"attrition rate ({top_tenure['Rate']:.2f}%)."
)


# Display insights
print("\nKEY BUSINESS INSIGHTS\n")

for number, insight in enumerate(insights, start=1):
    print(f"{number}. {insight}\n")


# Save insights to text file
with open("outputs/key_business_insights.txt", "w") as file:
    file.write("HR EMPLOYEE ATTRITION - KEY BUSINESS INSIGHTS\n\n")

    for number, insight in enumerate(insights, start=1):
        file.write(f"{number}. {insight}\n\n")

connection.close()

print("Insights saved to outputs/key_business_insights.txt")
print("\nINSIGHT GENERATION COMPLETED!")


import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="HR Employee Attrition Analytics",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# PROFESSIONAL DARK THEME CSS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
}

h1, h2, h3, h4 {
    color: #f8fafc !important;
}

div[data-testid="stMetric"] {
    background-color: #1b2230 !important;
    border: 1px solid #303b4d !important;
    padding: 20px 22px !important;
    border-radius: 12px !important;
    min-height: 105px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #cbd5e1 !important;
    font-size: 14px !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] > div {
    color: #ffffff !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricDelta"],
div[data-testid="stMetricDelta"] svg {
    color: #93c5fd !important;
    fill: #93c5fd !important;
}

.stMarkdown, .stText, p, label {
    color: #e5e7eb;
}

section[data-testid="stSidebar"] {
    background-color: #151a23;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATABASE CONNECTION - SQLITE
# --------------------------------------------------

@st.cache_data
def load_data():

    script_folder = Path(__file__).resolve().parent

    possible_paths = [
        script_folder / "hr_attrition.db",
        script_folder.parent / "hr_attrition.db",
        script_folder.parent.parent / "hr_attrition.db"
    ]

    db_path = next(
        (path for path in possible_paths if path.is_file()),
        None
    )

    if db_path is None:
        raise FileNotFoundError(
            "hr_attrition.db was not found. "
            "Place it in the Python folder or its parent folder."
        )

    conn = sqlite3.connect(str(db_path))

    try:
        tables = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type='table'",
            conn
        )

        if "employee_attrition" not in tables["name"].tolist():
            available = tables["name"].tolist()

            raise ValueError(
                "Table 'employee_attrition' was not found. "
                f"Available tables: {available}"
            )

        df = pd.read_sql_query(
            "SELECT * FROM employee_attrition",
            conn
        )

    finally:
        conn.close()

    return df


try:
    df = load_data()

except Exception as error:
    st.error(f"Database loading failed: {error}")

    st.info(
        "Check that hr_attrition.db exists and contains "
        "the employee_attrition table."
    )

    st.stop()


# --------------------------------------------------
# CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "Attrition",
    "Department",
    "Gender",
    "OverTime",
    "JobRole",
    "JobSatisfaction",
    "YearsAtCompany",
    "MonthlyIncome"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing database columns: {missing_columns}")
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

df["Attrition"] = df["Attrition"].astype(str).str.strip()

df["Department"] = df["Department"].fillna("Unknown")
df["Gender"] = df["Gender"].fillna("Unknown")
df["OverTime"] = df["OverTime"].fillna("Unknown")
df["JobRole"] = df["JobRole"].fillna("Unknown")

df["Attrition_Flag"] = (
    df["Attrition"].str.lower() == "yes"
).astype(int)

df["YearsAtCompany"] = pd.to_numeric(
    df["YearsAtCompany"], errors="coerce"
)

df["MonthlyIncome"] = pd.to_numeric(
    df["MonthlyIncome"], errors="coerce"
)

df["JobSatisfaction"] = pd.to_numeric(
    df["JobSatisfaction"], errors="coerce"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("HR EMPLOYEE ATTRITION ANALYTICS")

st.markdown(
    "### Understanding Employee Turnover | HR Insights | Retention Strategy"
)

st.markdown(
    "An interactive business intelligence dashboard "
    "to analyze employee attrition patterns and support "
    "data-driven HR decisions."
)

st.divider()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

department_options = sorted(
    df["Department"].dropna().unique().tolist()
)

gender_options = sorted(
    df["Gender"].dropna().unique().tolist()
)

overtime_options = sorted(
    df["OverTime"].dropna().unique().tolist()
)

jobrole_options = sorted(
    df["JobRole"].dropna().unique().tolist()
)

selected_department = st.sidebar.multiselect(
    "Department",
    department_options,
    default=department_options
)

selected_gender = st.sidebar.multiselect(
    "Gender",
    gender_options,
    default=gender_options
)

selected_overtime = st.sidebar.multiselect(
    "Overtime",
    overtime_options,
    default=overtime_options
)

selected_jobrole = st.sidebar.multiselect(
    "Job Role",
    jobrole_options,
    default=jobrole_options
)

filtered_df = df[
    df["Department"].isin(selected_department)
    & df["Gender"].isin(selected_gender)
    & df["OverTime"].isin(selected_overtime)
    & df["JobRole"].isin(selected_jobrole)
].copy()

if filtered_df.empty:
    st.warning("No employee records match the selected filters.")
    st.stop()


# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_employees = len(filtered_df)

employees_left = int(
    filtered_df["Attrition_Flag"].sum()
)

active_employees = total_employees - employees_left

attrition_rate = (
    employees_left / total_employees * 100
    if total_employees else 0
)

retention_rate = 100 - attrition_rate


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Workforce Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Employees",
    f"{total_employees:,}"
)

col2.metric(
    "Employees Left",
    f"{employees_left:,}"
)

col3.metric(
    "Active Employees",
    f"{active_employees:,}"
)

col4.metric(
    "Attrition Rate",
    f"{attrition_rate:.2f}%"
)

col5, col6 = st.columns(2)

col5.metric(
    "Retention Rate",
    f"{retention_rate:.2f}%"
)

col6.metric(
    "Employee Records",
    f"{len(filtered_df):,}"
)

st.divider()


# --------------------------------------------------
# CHART FUNCTION
# --------------------------------------------------

def attrition_by_category(data, category):

    result = (
        data.groupby(category, dropna=False)
        .agg(
            Total_Employees=("Attrition_Flag", "count"),
            Employees_Left=("Attrition_Flag", "sum")
        )
        .reset_index()
    )

    result["Attrition_Rate"] = (
        result["Employees_Left"]
        / result["Total_Employees"] * 100
    )

    return result


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "Overview",
    "Attrition Drivers",
    "HR Insights & Recommendations",
    "Employee Data"
])


# ==================================================
# TAB 1 - OVERVIEW
# ==================================================

with tab1:

    st.subheader("Employee Attrition Overview")

    chart1, chart2 = st.columns(2)

    with chart1:

        attrition_distribution = (
            filtered_df["Attrition"]
            .value_counts()
            .reset_index()
        )

        attrition_distribution.columns = [
            "Attrition Status", "Employees"
        ]

        fig = px.pie(
            attrition_distribution,
            names="Attrition Status",
            values="Employees",
            hole=0.55,
            title="Employee Attrition Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    with chart2:

        dept_data = attrition_by_category(
            filtered_df, "Department"
        )

        fig = px.bar(
            dept_data,
            x="Department",
            y="Attrition_Rate",
            color="Department",
            text_auto=".2f",
            title="Attrition Rate by Department",
            labels={
                "Attrition_Rate": "Attrition Rate (%)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    chart3, chart4 = st.columns(2)

    with chart3:

        overtime_data = attrition_by_category(
            filtered_df, "OverTime"
        )

        fig = px.bar(
            overtime_data,
            x="OverTime",
            y="Attrition_Rate",
            color="OverTime",
            text_auto=".2f",
            title="Attrition Rate by Overtime",
            labels={
                "Attrition_Rate": "Attrition Rate (%)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with chart4:

        gender_data = attrition_by_category(
            filtered_df, "Gender"
        )

        fig = px.bar(
            gender_data,
            x="Gender",
            y="Employees_Left",
            color="Gender",
            text_auto=True,
            title="Employees Leaving by Gender"
        )

        st.plotly_chart(fig, use_container_width=True)


# ==================================================
# TAB 2 - ATTRITION DRIVERS
# ==================================================

with tab2:

    st.subheader("Key Factors Influencing Attrition")

    job_data = attrition_by_category(
        filtered_df, "JobRole"
    ).sort_values(
        "Attrition_Rate", ascending=False
    )

    fig = px.bar(
        job_data,
        x="JobRole",
        y="Attrition_Rate",
        color="Attrition_Rate",
        text_auto=".2f",
        title="Attrition Rate by Job Role",
        labels={
            "Attrition_Rate": "Attrition Rate (%)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    satisfaction_data = attrition_by_category(
        filtered_df, "JobSatisfaction"
    )

    fig = px.bar(
        satisfaction_data,
        x="JobSatisfaction",
        y="Attrition_Rate",
        color="Attrition_Rate",
        text_auto=".2f",
        title="Attrition Rate by Job Satisfaction",
        labels={
            "JobSatisfaction": "Job Satisfaction Level",
            "Attrition_Rate": "Attrition Rate (%)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    tenure_df = filtered_df.dropna(
        subset=["YearsAtCompany"]
    ).copy()

    tenure_df["Tenure_Group"] = pd.cut(
        tenure_df["YearsAtCompany"],
        bins=[-1, 1, 5, 10, float("inf")],
        labels=[
            "0-1 Years",
            "2-5 Years",
            "6-10 Years",
            "Above 10 Years"
        ]
    )

    tenure_data = attrition_by_category(
        tenure_df, "Tenure_Group"
    )

    fig = px.bar(
        tenure_data,
        x="Tenure_Group",
        y="Attrition_Rate",
        color="Tenure_Group",
        text_auto=".2f",
        title="Attrition Rate by Years at Company",
        labels={
            "Tenure_Group": "Years at Company",
            "Attrition_Rate": "Attrition Rate (%)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    income_data = (
        filtered_df.groupby("Attrition")["MonthlyIncome"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        income_data,
        x="Attrition",
        y="MonthlyIncome",
        color="Attrition",
        text_auto=".2f",
        title="Average Monthly Income by Attrition Status"
    )

    st.plotly_chart(fig, use_container_width=True)


# ==================================================
# TAB 3 - HR INSIGHTS AND RECOMMENDATIONS
# ==================================================

with tab3:

    st.subheader("Key Business Insights")

    st.markdown(
        f"**Overall attrition rate in the selected data:** "
        f"{attrition_rate:.2f}%"
    )

    if not filtered_df.empty:

        overtime_rate = attrition_by_category(
            filtered_df, "OverTime"
        )

        if "Yes" in overtime_rate["OverTime"].astype(str).values:

            overtime_row = overtime_rate[
                overtime_rate["OverTime"].astype(str) == "Yes"
            ]

            overtime_attrition = float(
                overtime_row["Attrition_Rate"].iloc[0]
            )

            st.write(
                f"• Employees working overtime have an "
                f"attrition rate of {overtime_attrition:.2f}%."
            )

        department_data = attrition_by_category(
            filtered_df, "Department"
        )

        if not department_data.empty:

            highest_department = department_data.sort_values(
                "Attrition_Rate", ascending=False
            ).iloc[0]

            st.write(
                f"• {highest_department['Department']} has "
                f"the highest department attrition rate "
                f"({highest_department['Attrition_Rate']:.2f}%)."
            )

        job_data = attrition_by_category(
            filtered_df, "JobRole"
        )

        if not job_data.empty:

            highest_job = job_data.sort_values(
                "Attrition_Rate", ascending=False
            ).iloc[0]

            st.write(
                f"• {highest_job['JobRole']} has the highest "
                f"job-role attrition rate "
                f"({highest_job['Attrition_Rate']:.2f}%)."
            )

        satisfaction_data = attrition_by_category(
            filtered_df, "JobSatisfaction"
        )

        if not satisfaction_data.empty:

            lowest_satisfaction = satisfaction_data.sort_values(
                "JobSatisfaction"
            ).iloc[0]

            st.write(
                f"• Job satisfaction level "
                f"{lowest_satisfaction['JobSatisfaction']} "
                f"has an attrition rate of "
                f"{lowest_satisfaction['Attrition_Rate']:.2f}%."
            )

    st.divider()

    st.subheader("HR Recommendations")

    st.markdown("""
    **1. Workload Management**

    Monitor overtime and workload distribution.
    Introduce flexible schedules where possible.

    **2. Department-Level Retention**

    Identify departments with higher attrition rates
    and develop targeted employee retention plans.

    **3. Employee Engagement**

    Conduct employee feedback surveys and improve
    job satisfaction through regular engagement.

    **4. Career Development**

    Provide training, mentoring and internal
    promotion opportunities.

    **5. Employee Onboarding**

    Strengthen onboarding and mentoring programs
    to support new employees.

    **6. Continuous Monitoring**

    Monitor attrition rates, satisfaction levels,
    overtime and retention trends regularly.
    """)

    st.info(
        "These are descriptive findings and HR suggestions. "
        "They identify associations, not proven causes of attrition."
    )


# ==================================================
# TAB 4 - EMPLOYEE DATA
# ==================================================

with tab4:

    st.subheader("Filtered Employee Records")

    st.write(
        f"Showing {len(filtered_df):,} employee records."
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Employee Data",
        data=csv_data,
        file_name="filtered_employee_attrition.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "HR Employee Attrition Analytics | "
    "Python | SQLite | Pandas | Plotly | Streamlit"
)

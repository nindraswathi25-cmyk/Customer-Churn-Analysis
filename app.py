
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Churn Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# =====================================
# 2. DARK THEME STYLING
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #0E1117;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #262936;
}

.block-container {
    padding-top: 1.5rem;
}

h1, h2, h3 {
    color: #E2E8F0;
}

[data-testid="stMetric"] {
    background-color: #1C2230;
    border: 1px solid #30394B;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# 3. LOAD AND PREPARE DATA
# =====================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "Telco-Customer-Churn.csv"

HISTORY_PATH = BASE_DIR / "data" / "prediction_history.csv"


@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "Churn",
        "tenure",
        "MonthlyCharges",
        "TotalCharges",
        "Contract",
        "PaymentMethod",
        "InternetService",
        "PaperlessBilling",
        "TechSupport",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "SeniorCitizen",
        "Dependents",
        "Partner",
        "gender"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    numerical_columns = [
        "tenure",
        "MonthlyCharges",
        "TotalCharges"
    ]

    for col in numerical_columns:
        data[col] = pd.to_numeric(
            data[col].astype(str).str.strip(),
            errors="coerce"
        )

    data[numerical_columns] = (
        data[numerical_columns].fillna(0)
    )

    data["Churn"] = (
        data["Churn"].astype(str).str.strip()
    )

    data["ChurnValue"] = (
        data["Churn"] == "Yes"
    ).astype(int)

    data["TenureGroup"] = pd.cut(
        data["tenure"],
        bins=[-1, 12, 24, 48, 72],
        labels=[
            "0-12 Months",
            "13-24 Months",
            "25-48 Months",
            "49-72 Months"
        ]
    )

    data["ChargesGroup"] = pd.cut(
        data["MonthlyCharges"],
        bins=[-0.01, 40, 70, 100, float("inf")],
        labels=[
            "Low",
            "Medium",
            "High",
            "Very High"
        ]
    )

    data["SeniorCitizenGroup"] = (
        pd.to_numeric(
            data["SeniorCitizen"],
            errors="coerce"
        )
        .map({
            0: "Non-Senior",
            1: "Senior Citizen"
        })
        .fillna("Unknown")
    )

    return data


try:
    df = load_data()

except (FileNotFoundError, ValueError) as error:
    st.error(str(error))
    st.stop()


# =====================================
# 4. SIDEBAR NAVIGATION
# =====================================

st.sidebar.title("📊 Churn Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📁 Data",
        "🔮 Predict",
        "🕒 History",
        "📊 Dashboard"
    ],
    index=4
)

st.sidebar.divider()


# =====================================
# 5. DASHBOARD DATA SOURCE
# =====================================

st.sidebar.subheader("Choose Data Source")

data_source = st.sidebar.radio(
    "Data Source",
    [
        "Inbuilt Data",
        "Prediction History"
    ]
)


def prepare_dashboard_data(data):

    data = data.copy()

    numeric_columns = [
        "tenure",
        "MonthlyCharges",
        "TotalCharges"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        ).fillna(0)

    data["Churn"] = (
        data["Churn"].astype(str).str.strip()
    )

    data["ChurnValue"] = (
        data["Churn"] == "Yes"
    ).astype(int)

    categorical_columns = [
        "Contract",
        "PaymentMethod",
        "InternetService",
        "PaperlessBilling",
        "TechSupport",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "Dependents",
        "Partner",
        "gender"
    ]

    for col in categorical_columns:
        if col not in data.columns:
            data[col] = "Unknown"

        data[col] = data[col].fillna("Unknown").astype(str)

    if "SeniorCitizen" not in data.columns:
        data["SeniorCitizen"] = 0

    data["SeniorCitizen"] = pd.to_numeric(
        data["SeniorCitizen"],
        errors="coerce"
    ).fillna(0)

    data["TenureGroup"] = pd.cut(
        data["tenure"],
        bins=[-1, 12, 24, 48, 72],
        labels=[
            "0-12 Months",
            "13-24 Months",
            "25-48 Months",
            "49-72 Months"
        ]
    )

    data["ChargesGroup"] = pd.cut(
        data["MonthlyCharges"],
        bins=[-0.01, 40, 70, 100, float("inf")],
        labels=[
            "Low",
            "Medium",
            "High",
            "Very High"
        ]
    )

    data["SeniorCitizenGroup"] = (
        data["SeniorCitizen"].map({
            0: "Non-Senior",
            1: "Senior Citizen"
        })
    )

    return data


if data_source == "Inbuilt Data":

    dashboard_df = prepare_dashboard_data(df)

else:

    if HISTORY_PATH.exists():

        history_df = pd.read_csv(HISTORY_PATH)

        required_history_columns = [
            "Churn",
            "tenure",
            "MonthlyCharges",
            "TotalCharges"
        ]

        if all(
            col in history_df.columns
            for col in required_history_columns
        ):

            dashboard_df = prepare_dashboard_data(
                history_df
            )

        else:

            st.sidebar.warning(
                "Prediction history columns are incomplete."
            )

            dashboard_df = prepare_dashboard_data(df)

    else:

        st.sidebar.info(
            "Prediction history is not available yet. "
            "Showing inbuilt data instead."
        )

        dashboard_df = prepare_dashboard_data(df)


# =====================================
# 6. SIDEBAR FILTERS
# =====================================

st.sidebar.subheader("Filter Options")

if not dashboard_df.empty:

    tenure_min = int(dashboard_df["tenure"].min())
    tenure_max = int(dashboard_df["tenure"].max())

    total_min = float(dashboard_df["TotalCharges"].min())
    total_max = float(dashboard_df["TotalCharges"].max())

    monthly_min = float(dashboard_df["MonthlyCharges"].min())
    monthly_max = float(dashboard_df["MonthlyCharges"].max())

    tenure_range = st.sidebar.slider(
        "Tenure (Months)",
        min_value=tenure_min,
        max_value=tenure_max,
        value=(tenure_min, tenure_max)
    )

    total_range = st.sidebar.slider(
        "Total Charges",
        min_value=total_min,
        max_value=total_max,
        value=(total_min, total_max)
    )

    monthly_range = st.sidebar.slider(
        "Monthly Charges",
        min_value=monthly_min,
        max_value=monthly_max,
        value=(monthly_min, monthly_max)
    )

    filtered_df = dashboard_df[
        dashboard_df["tenure"].between(*tenure_range)
        & dashboard_df["TotalCharges"].between(*total_range)
        & dashboard_df["MonthlyCharges"].between(*monthly_range)
    ].copy()

else:
    filtered_df = dashboard_df.copy()


# =====================================
# 7. REUSABLE CHART FUNCTION
# =====================================

def churn_by_category(data, feature, title):

    chart_data = (
        data.groupby(feature, observed=True)
        .agg(
            churn_rate=("ChurnValue", "mean"),
            customers=("ChurnValue", "count")
        )
        .reset_index()
    )

    chart_data["churn_rate"] *= 100

    fig = px.bar(
        chart_data,
        x=feature,
        y="churn_rate",
        text="churn_rate",
        hover_data=["customers"],
        labels={
            feature: feature,
            "churn_rate": "Churn Rate (%)",
            "customers": "Customers"
        },
        color_discrete_sequence=["#8AB4F8"]
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        yaxis_title="Churn Rate (%)",
        yaxis_range=[0, 100],
        margin=dict(l=15, r=15, t=55, b=15)
    )

    return fig


def show_churn_chart(data, feature, title):

    if feature in data.columns:

        fig = churn_by_category(
            data,
            feature,
            title
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =====================================
# 8. HOME PAGE
# =====================================

if page == "🏠 Home":

    st.title("🏠 Customer Churn Analytics")

    st.write(
        "Welcome to the Customer Churn Analytics Application."
    )

    st.info(
        "Select Dashboard from the sidebar to explore customer analytics."
    )

    st.subheader("Project Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Customers",
        f"{len(df):,}"
    )

    col2.metric(
        "Churned Customers",
        f"{(df['Churn'] == 'Yes').sum():,}"
    )

    col3.metric(
        "Retained Customers",
        f"{(df['Churn'] == 'No').sum():,}"
    )


# =====================================
# 9. DATA PAGE
# =====================================

elif page == "📁 Data":

    st.title("📁 Customer Dataset")

    st.write(
        f"Total Records: {len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True
    )


# =====================================
# 10. PREDICTION PAGE
# =====================================

elif page == "🔮 Predict":

    st.title("🔮 Customer Churn Prediction")

    st.info(
        "The trained machine learning model will be connected here in the next phase."
    )


# =====================================
# 11. HISTORY PAGE
# =====================================

elif page == "🕒 History":

    st.title("🕒 Prediction History")

    if HISTORY_PATH.exists():

        history_df = pd.read_csv(HISTORY_PATH)

        st.dataframe(
            history_df,
            use_container_width=True
        )

    else:

        st.info(
            "No prediction history available yet."
        )


# =====================================
# 12. DASHBOARD PAGE
# =====================================

elif page == "📊 Dashboard":

    if filtered_df.empty:

        st.warning(
            "No customers found for the selected filters."
        )

        st.stop()

    # =================================
    # DASHBOARD HEADER
    # =================================

    st.title("💡 Churn Indicator Dashboard")

    st.caption(
        "Customer Churn Analysis | Interactive Analytics Dashboard"
    )

    st.divider()

    # =================================
    # KPI METRICS
    # =================================

    total_customers = len(filtered_df)

    churned = (
        filtered_df["Churn"] == "Yes"
    ).sum()

    retained = (
        filtered_df["Churn"] == "No"
    ).sum()

    churn_rate = (
        (churned / total_customers) * 100
        if total_customers > 0 else 0
    )

    total_monthly = filtered_df["MonthlyCharges"].sum()

    total_charges = filtered_df["TotalCharges"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

    col2.metric(
        "Churned Customers",
        f"{churned:,}"
    )

    col3.metric(
        "Retained Customers",
        f"{retained:,}"
    )

    col4.metric(
        "Churn Rate",
        f"{churn_rate:.2f}%"
    )

    st.divider()

    # =================================
    # REVENUE SUMMARY
    # =================================

    st.subheader("💰 Revenue Summary")

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Monthly Charges",
        f"${total_monthly:,.2f}"
    )

    col2.metric(
        "Total Charges",
        f"${total_charges:,.2f}"
    )

    st.divider()

    # =================================
    # CHURN DISTRIBUTION
    # =================================

    st.subheader("Customer Churn Distribution")

    churn_counts = (
        filtered_df["Churn"]
        .value_counts()
        .reset_index()
    )

    churn_counts.columns = [
        "Churn",
        "Customers"
    ]

    fig_pie = px.pie(
        churn_counts,
        names="Churn",
        values="Customers",
        hole=0.5,
        color="Churn",
        color_discrete_map={
            "Yes": "#FF6B6B",
            "No": "#4CAF50"
        }
    )

    fig_pie.update_traces(
        textinfo="label+percent",
        textposition="inside"
    )

    fig_pie.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        font=dict(color="white")
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True
    )

    st.divider()

    # =================================
    # TENURE AND GAUGE CHARTS
    # =================================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Churn Rate by Tenure")

        tenure_data = (
            filtered_df.groupby("tenure", as_index=False)
            .agg(
                churn_rate=("ChurnValue", "mean")
            )
        )

        tenure_data["churn_rate"] *= 100

        fig_tenure = px.line(
            tenure_data,
            x="tenure",
            y="churn_rate",
            markers=True,
            labels={
                "tenure": "Tenure (Months)",
                "churn_rate": "Churn Rate (%)"
            }
        )

        fig_tenure.update_traces(
            line=dict(
                color="#8AB4F8",
                width=2
            )
        )

        fig_tenure.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117",
            yaxis_range=[0, 100]
        )

        st.plotly_chart(
            fig_tenure,
            use_container_width=True
        )

    with col2:

        st.subheader("Overall Churn Rate")

        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=churn_rate,
                number={
                    "suffix": "%",
                    "font": {
                        "size": 38,
                        "color": "white"
                    }
                },
                gauge={
                    "axis": {
                        "range": [0, 100],
                        "tickcolor": "white"
                    },
                    "bar": {
                        "color": "#304FFE"
                    },
                    "bgcolor": "#0E1117",
                    "steps": [
                        {
                            "range": [0, 60],
                            "color": "#64748B"
                        },
                        {
                            "range": [60, 100],
                            "color": "#EF4444"
                        }
                    ],
                    "threshold": {
                        "line": {
                            "color": "white",
                            "width": 4
                        },
                        "thickness": 0.8,
                        "value": churn_rate
                    }
                }
            )
        )

        fig_gauge.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E1117",
            height=300
        )

        st.plotly_chart(
            fig_gauge,
            use_container_width=True
        )

    st.divider()

    # =================================
    # CONTRACT AND INTERNET SERVICE
    # =================================

    st.subheader("📡 Service and Contract Analysis")

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "Contract",
            "Churn Rate by Contract"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "InternetService",
            "Churn Rate by Internet Service"
        )

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "PaymentMethod",
            "Churn Rate by Payment Method"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "TenureGroup",
            "Churn Rate by Tenure Group"
        )

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "ChargesGroup",
            "Churn Rate by Monthly Charges"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "PaperlessBilling",
            "Churn Rate by Paperless Billing"
        )

    st.divider()

    # =================================
    # CUSTOMER SERVICE ANALYSIS
    # =================================

    st.subheader("🛠️ Customer Service Analysis")

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "TechSupport",
            "Churn Rate by Tech Support"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "OnlineSecurity",
            "Churn Rate by Online Security"
        )

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "OnlineBackup",
            "Churn Rate by Online Backup"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "DeviceProtection",
            "Churn Rate by Device Protection"
        )

    st.divider()

    # =================================
    # CUSTOMER DEMOGRAPHIC ANALYSIS
    # =================================

    st.subheader("👥 Customer Demographic Analysis")

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "SeniorCitizenGroup",
            "Churn Rate by Senior Citizen"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "Dependents",
            "Churn Rate by Dependents"
        )

    col1, col2 = st.columns(2)

    with col1:
        show_churn_chart(
            filtered_df,
            "Partner",
            "Churn Rate by Partner"
        )

    with col2:
        show_churn_chart(
            filtered_df,
            "gender",
            "Churn Rate by Gender"
        )

    st.divider()

    # =================================
    # DYNAMIC BUSINESS INSIGHTS
    # =================================

    st.subheader("💡 Business Insights")

    st.write(
        f"**Total Customers:** {total_customers:,}"
    )

    st.write(
        f"**Churned Customers:** {churned:,}"
    )

    st.write(
        f"**Retained Customers:** {retained:,}"
    )

    st.write(
        f"**Current Churn Rate:** {churn_rate:.2f}%"
    )

    contract_insights = (
        filtered_df.groupby("Contract", observed=True)
        ["ChurnValue"].mean() * 100
    )

    if not contract_insights.empty:

        highest_contract = contract_insights.idxmax()

        st.write(
            f"**Highest Churn Contract:** {highest_contract} "
            f"({contract_insights.max():.2f}%)"
        )

    internet_insights = (
        filtered_df.groupby("InternetService", observed=True)
        ["ChurnValue"].mean() * 100
    )

    if not internet_insights.empty:

        highest_internet = internet_insights.idxmax()

        st.write(
            f"**Highest Churn Internet Service:** "
            f"{highest_internet} "
            f"({internet_insights.max():.2f}%)"
        )

    if churn_rate >= 30:

        st.warning(
            "Customer churn is relatively high. "
            "Review retention strategies."
        )

    else:

        st.success(
            "Customer churn is below 30% in the selected data."
        )

    st.caption(
        "Customer Churn Dashboard | "
        "Built using Python, Pandas, Plotly and Streamlit"
    )


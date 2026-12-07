
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from io import BytesIO
import joblib
from datetime import datetime

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Churn Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# =========================================================
# 2. DARK THEME
# =========================================================
st.markdown("""
<style>
.stApp { background-color: #0E1117; color: #FFFFFF; }
[data-testid="stSidebar"] { background-color: #262936; }
.block-container { padding-top: 1.5rem; }
h1, h2, h3 { color: #E2E8F0; }
[data-testid="stMetric"] {
    background-color: #1C2230;
    border: 1px solid #30394B;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] { color: #CBD5E1; }
[data-testid="stMetricValue"] { color: #FFFFFF; }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. FILE PATHS AND DATA LOADING
# =========================================================
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "churn_model.joblib"
DATA_PATH = BASE_DIR / "data" / "Telco-Customer-Churn.csv"
HISTORY_PATH = BASE_DIR / "data" / "prediction_history.csv"


@st.cache_data
def read_csv_bytes(file_bytes):
    """Read an uploaded CSV from bytes."""
    return pd.read_csv(BytesIO(file_bytes))


@st.cache_data
def load_inbuilt_data():
    """Load the project's original Telco dataset."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}. "
            "Make sure the data folder contains Telco-Customer-Churn.csv."
        )
    return pd.read_csv(DATA_PATH)

@st.cache_resource
def load_model_bundle():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def prepare_data(data):
    """
    Prepare any CSV without requiring Telco-specific columns.
    Numeric-looking columns are converted to numeric values.
    """
    data = data.copy()
    data.columns = data.columns.astype(str).str.strip()

    # Remove completely empty rows and columns.
    data = data.dropna(how="all").dropna(axis=1, how="all")

    # Convert numeric-looking object columns when most values are numeric.
    for column in data.select_dtypes(include=["object"]).columns:
        cleaned = data[column].astype(str).str.strip()
        converted = pd.to_numeric(cleaned, errors="coerce")
        non_empty_count = cleaned.replace("", pd.NA).notna().sum()

        if non_empty_count > 0:
            numeric_ratio = converted.notna().sum() / non_empty_count
            if numeric_ratio >= 0.80:
                data[column] = converted

    # Clean text values.
    for column in data.select_dtypes(include=["object"]).columns:
        data[column] = data[column].astype(str).str.strip()
        data[column] = data[column].replace(
            {"": "Unknown", "nan": "Unknown", "None": "Unknown"}
        )

    # Standard Telco churn target, when it exists.
    if "Churn" in data.columns:
        data["Churn"] = data["Churn"].astype(str).str.strip()
        data["ChurnValue"] = (
            data["Churn"].str.lower().map({"yes": 1, "no": 0})
        )

    return data


# =========================================================
# 4. SIDEBAR NAVIGATION
# =========================================================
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

# =========================================================
# 5. DATA SOURCE SELECTION
# =========================================================
st.sidebar.subheader("Choose Data Source")

data_source = st.sidebar.radio(
    "Data Source",
    ["Inbuilt Data", "Upload Your CSV", "Prediction History"]
)

source_df = pd.DataFrame()
source_name = data_source

if data_source == "Inbuilt Data":
    try:
        source_df = load_inbuilt_data()
    except (FileNotFoundError, pd.errors.ParserError) as error:
        st.error(str(error))
        st.stop()

elif data_source == "Upload Your CSV":
    uploaded_file = st.sidebar.file_uploader(
        "Upload a CSV file",
        type=["csv"],
        help="Choose a CSV file to explore its metrics and charts."
    )

    if uploaded_file is not None:
        try:
            source_df = read_csv_bytes(uploaded_file.getvalue())
            source_name = uploaded_file.name
            st.sidebar.success(f"Loaded: {uploaded_file.name}")
        except Exception as error:
            st.sidebar.error(f"Could not read this CSV: {error}")
            st.stop()
    else:
        st.info("Upload a CSV file from the sidebar to explore your own dataset.")
        st.stop()

elif data_source == "Prediction History":
    if HISTORY_PATH.exists():
        try:
            source_df = pd.read_csv(HISTORY_PATH)
        except Exception as error:
            st.error(f"Could not read prediction history: {error}")
            st.stop()
    else:
        st.info("Prediction history is not available yet.")
        st.stop()

if source_df.empty:
    st.warning("The selected dataset is empty.")
    st.stop()

dashboard_df = prepare_data(source_df)

# =========================================================
# 6. SIDEBAR FILTERS - DYNAMIC NUMERIC COLUMNS
# =========================================================
st.sidebar.subheader("Filter Options")

numeric_columns = dashboard_df.select_dtypes(include="number").columns.tolist()

filter_columns = st.sidebar.multiselect(
    "Choose numeric columns to filter",
    options=numeric_columns,
    default=numeric_columns[:3]
)

filtered_df = dashboard_df.copy()

for column in filter_columns:
    series = pd.to_numeric(filtered_df[column], errors="coerce").dropna()

    if series.empty:
        continue

    minimum = float(series.min())
    maximum = float(series.max())

    if minimum < maximum:
        selected_range = st.sidebar.slider(
            f"{column} range",
            min_value=minimum,
            max_value=maximum,
            value=(minimum, maximum),
            key=f"filter_{column}"
        )

        filtered_df = filtered_df[
            pd.to_numeric(filtered_df[column], errors="coerce").between(
                selected_range[0], selected_range[1]
            )
        ]
    else:
        st.sidebar.caption(f"{column}: all values are {minimum:g}")


# =========================================================
# 7. REUSABLE CHART HELPERS
# =========================================================
def apply_dark_layout(fig, height=360):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        height=height,
        margin=dict(l=15, r=15, t=55, b=15)
    )
    return fig


def churn_by_category(data, feature, title):
    """Calculate and plot churn rate by a category."""
    if "ChurnValue" not in data.columns or feature not in data.columns:
        return None

    chart_data = data.dropna(subset=["ChurnValue"]).groupby(
        feature, observed=True
    ).agg(
        churn_rate=("ChurnValue", "mean"),
        customers=("ChurnValue", "count")
    ).reset_index()

    if chart_data.empty:
        return None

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
        textposition="outside",
        cliponaxis=False
    )

    fig.update_yaxes(range=[0, 110], title="Churn Rate (%)")
    fig.update_layout(title=title)

    return apply_dark_layout(fig)


def show_churn_chart(data, feature, title):
    fig = churn_by_category(data, feature, title)

    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)


def show_numeric_distribution(data, column):
    values = pd.to_numeric(data[column], errors="coerce").dropna()

    if values.empty:
        return

    fig = px.histogram(
        data,
        x=column,
        nbins=30,
        title=f"Distribution of {column}",
        color_discrete_sequence=["#8AB4F8"]
    )

    st.plotly_chart(
        apply_dark_layout(fig),
        use_container_width=True
    )


def show_category_distribution(data, column):
    counts = data[column].astype(str).value_counts().head(15).reset_index()
    counts.columns = [column, "Records"]

    fig = px.bar(
        counts,
        x=column,
        y="Records",
        title=f"Records by {column} (Top 15)",
        color_discrete_sequence=["#8AB4F8"]
    )

    st.plotly_chart(
        apply_dark_layout(fig),
        use_container_width=True
    )


# =========================================================
# 8. HOME PAGE
# =========================================================
if page == "🏠 Home":

    st.title("🏠 Customer Churn Analytics")
    st.write("Welcome to the Customer Churn Analytics Application.")

    st.info(
        "Choose a data source in the sidebar, "
        "then open Dashboard to explore it."
    )

    st.subheader("Current Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", f"{len(dashboard_df):,}")
    col2.metric("Total Columns", f"{dashboard_df.shape[1]:,}")
    col3.metric(
        "Missing Values",
        f"{dashboard_df.isna().sum().sum():,}"
    )

    st.caption(f"Current source: {source_name}")


# =========================================================
# 9. DATA PAGE
# =========================================================
elif page == "📁 Data":

    st.title("📁 Customer Dataset")
    st.caption(f"Data source: {source_name}")

    st.write(f"**Total Records:** {len(filtered_df):,}")
    st.write(f"**Total Columns:** {filtered_df.shape[1]:,}")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    csv_download = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download displayed data as CSV",
        data=csv_download,
        file_name="filtered_customer_data.csv",
        mime="text/csv"
    )



# =========================================================
# 10. PREDICTION PAGE
# =========================================================
elif page == "🔮 Predict":

    st.title("🔮 Customer Churn Prediction")

    st.write(
        "Enter customer details below to predict "
        "whether the customer is likely to leave."
    )

    # -----------------------------------------------------
    # LOAD TRAINED MODEL
    # -----------------------------------------------------

    try:
        model_bundle = load_model_bundle()

        model = model_bundle["model"]
        threshold = model_bundle["threshold"]
        feature_columns = model_bundle["feature_columns"]

    except Exception as error:
        st.error(f"Could not load trained model: {error}")
        st.stop()

    # -----------------------------------------------------
    # LOAD REFERENCE DATA FOR INPUT OPTIONS
    # -----------------------------------------------------

    reference_df = load_inbuilt_data().copy()

    reference_df["TotalCharges"] = pd.to_numeric(
        reference_df["TotalCharges"],
        errors="coerce"
    )

    missing_features = [
    column for column in feature_columns
    if column not in reference_df.columns
    ]

    if missing_features:
        st.error(f"Missing input features: {missing_features}")
        st.stop()

    reference_df = reference_df.dropna(
    subset=feature_columns
    )

    if missing_features:
        st.error(f"Missing input features: {missing_features}")
        st.stop()

    st.success("Trained Random Forest model loaded successfully!")

    st.info(
        f"Selected classification threshold: {threshold}"
    )

    # -----------------------------------------------------
    # CUSTOMER INPUT FORM
    # -----------------------------------------------------

    st.subheader("👤 Customer Information")

    customer_input = {}

    with st.form("customer_prediction_form"):

        input_columns = st.columns(2)

        for index, column in enumerate(feature_columns):

            with input_columns[index % 2]:

                if pd.api.types.is_numeric_dtype(
                    reference_df[column]
                ):

                    minimum = float(reference_df[column].min())
                    maximum = float(reference_df[column].max())
                    median = float(reference_df[column].median())

                    is_integer = (
                        reference_df[column].dropna()
                        .mod(1).eq(0).all()
                    )

                    if is_integer:

                        customer_input[column] = st.number_input(
                            column,
                            min_value=int(minimum),
                            max_value=int(maximum),
                            value=int(round(median)),
                            step=1,
                            key=f"predict_{column}"
                        )

                    else:

                        customer_input[column] = st.number_input(
                            column,
                            min_value=minimum,
                            max_value=maximum,
                            value=median,
                            step=0.01,
                            format="%.2f",
                            key=f"predict_{column}"
                        )

                else:

                    options = (
                        reference_df[column]
                        .dropna()
                        .unique()
                        .tolist()
                    )

                    mode_values = reference_df[column].mode()

                    default_value = (
                        mode_values.iloc[0]
                        if not mode_values.empty
                        else options[0]
                    )

                    default_index = options.index(default_value)

                    customer_input[column] = st.selectbox(
                        column,
                        options=options,
                        index=default_index,
                        key=f"predict_{column}"
                    )

        st.divider()

        submitted = st.form_submit_button(
            "🔮 Predict Customer Churn",
            use_container_width=True
        )

    # -----------------------------------------------------
    # MAKE PREDICTION
    # -----------------------------------------------------

    if submitted:

        input_df = pd.DataFrame(
            [customer_input],
            columns=feature_columns
        )

        try:

            churn_probability = model.predict_proba(
                input_df
            )[0][1]

            prediction = int(
                churn_probability >= threshold
            )

            # -------------------------------------------------
            # DISPLAY RESULTS
            # -------------------------------------------------

            st.divider()
            st.subheader("📊 Prediction Results")

            result_col1, result_col2 = st.columns(2)

            result_col1.metric(
                "Churn Probability",
                f"{churn_probability * 100:.2f}%"
            )

            result_col2.metric(
                "Selected Threshold",
                f"{threshold:.2f}"
            )

            st.progress(float(churn_probability))

            if prediction == 1:

                st.error(
                    "⚠️ High Churn Risk: Customer is predicted to churn."
                )

                st.write(
                    "Business Recommendation: Consider customer "
                    "retention strategies and personalized offers."
                )

            else:

                st.success(
                    "✅ Low Churn Risk: Customer is predicted to stay."
                )

                st.write(
                    "Business Recommendation: Continue providing "
                    "good customer service and engagement."
                )

            # -------------------------------------------------
            # SAVE PREDICTION HISTORY
            # -------------------------------------------------

            history_record = customer_input.copy()

            history_record.update({
                "Prediction_Date": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "Churn_Probability": round(
                    float(churn_probability), 4
                ),
                "Threshold": threshold,
                "Prediction": (
                    "Yes" if prediction == 1 else "No"
                )
            })

            new_history = pd.DataFrame(
                [history_record]
            )

            HISTORY_PATH.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            if HISTORY_PATH.exists():

                old_history = pd.read_csv(HISTORY_PATH)

                new_history = pd.concat(
                    [old_history, new_history],
                    ignore_index=True
                )

            new_history.to_csv(
                HISTORY_PATH,
                index=False
            )

            st.success(
                "Prediction saved successfully in History!"
            )

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )


# =========================================================
# 11. HISTORY PAGE
# =========================================================
elif page == "🕒 History":

    st.title("🕒 Prediction History")

    if HISTORY_PATH.exists():
        MODEL_PATH = BASE_DIR / "churn_model.joblib"

        try:
            history_df = pd.read_csv(HISTORY_PATH)

            st.write(f"**Total History Records:** {len(history_df):,}")

            st.dataframe(
                history_df,
                use_container_width=True
            )

        except Exception as error:
            st.error(f"Could not read prediction history: {error}")

    else:
        st.info("No prediction history available yet.")


# =========================================================
# 12. DYNAMIC DASHBOARD
# =========================================================
elif page == "📊 Dashboard":

    if filtered_df.empty:
        st.warning("No records found for the selected filters.")
        st.stop()

    st.title("💡 Churn Indicator Dashboard")

    st.caption(
        f"Interactive analytics dashboard | Data source: {source_name}"
    )

    st.divider()

    total_records = len(filtered_df)
    total_columns = filtered_df.shape[1]
    missing_values = int(filtered_df.isna().sum().sum())

    # -----------------------------------------------------
    # KPI METRICS
    # -----------------------------------------------------
    st.subheader("📌 Dataset Overview")

    if "ChurnValue" in filtered_df.columns:

        valid_churn = filtered_df["ChurnValue"].dropna()

        churned = int((valid_churn == 1).sum())
        retained = int((valid_churn == 0).sum())

        churn_rate = (
            (churned / len(valid_churn)) * 100
            if len(valid_churn)
            else 0
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Customers", f"{total_records:,}")
        c2.metric("Churned Customers", f"{churned:,}")
        c3.metric("Retained Customers", f"{retained:,}")
        c4.metric("Churn Rate", f"{churn_rate:.2f}%")

        st.divider()

        # Customer churn distribution
        st.subheader("Customer Churn Distribution")

        churn_counts = (
            filtered_df["Churn"].astype(str).value_counts()
            .rename_axis("Churn")
            .reset_index(name="Customers")
        )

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

        st.plotly_chart(
            apply_dark_layout(fig_pie),
            use_container_width=True
        )

        # Tenure analysis, when available
        if "tenure" in filtered_df.columns:

            st.subheader("Churn Rate by Tenure")

            tenure_data = filtered_df.dropna(
                subset=["ChurnValue"]
            ).groupby(
                "tenure",
                as_index=False
            ).agg(
                churn_rate=("ChurnValue", "mean")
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
                line=dict(color="#8AB4F8", width=2)
            )

            fig_tenure.update_yaxes(range=[0, 100])

            st.plotly_chart(
                apply_dark_layout(fig_tenure),
                use_container_width=True
            )

        # Revenue summary only if matching fields exist
        revenue_columns = [
            column
            for column in ["MonthlyCharges", "TotalCharges"]
            if column in filtered_df.columns
            and pd.api.types.is_numeric_dtype(filtered_df[column])
        ]

        if revenue_columns:

            st.subheader("💰 Numeric Summary")

            metric_columns = st.columns(len(revenue_columns))

            for index, column in enumerate(revenue_columns):

                metric_columns[index].metric(
                    f"Total {column}",
                    f"{filtered_df[column].sum():,.2f}"
                )

        # Dynamic category churn charts
        categorical_columns = filtered_df.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist()

        categorical_columns = [
            column
            for column in categorical_columns
            if column not in ["Churn"]
            and filtered_df[column].nunique(dropna=True) <= 30
        ]

        if categorical_columns:

            st.divider()
            st.subheader("📊 Churn Analysis by Available Categories")

            for start in range(0, len(categorical_columns), 2):

                columns = st.columns(2)

                for offset, column in enumerate(
                    categorical_columns[start:start + 2]
                ):

                    with columns[offset]:

                        show_churn_chart(
                            filtered_df,
                            column,
                            f"Churn Rate by {column}"
                        )

    else:

        # General-purpose dashboard for CSVs without a Churn target.
        c1, c2, c3 = st.columns(3)

        c1.metric("Total Records", f"{total_records:,}")
        c2.metric("Total Columns", f"{total_columns:,}")
        c3.metric("Missing Values", f"{missing_values:,}")

        st.info(
            "No 'Churn' column was detected. Showing general dataset "
            "metrics and distributions instead of churn-specific analysis."
        )

        if numeric_columns:

            st.divider()
            st.subheader("📈 Numeric Column Distributions")

            selected_numeric = st.multiselect(
                "Choose numeric columns to visualize",
                options=filtered_df.select_dtypes(
                    include="number"
                ).columns.tolist(),
                default=filtered_df.select_dtypes(
                    include="number"
                ).columns.tolist()[:4]
            )

            for start in range(0, len(selected_numeric), 2):

                columns = st.columns(2)

                for offset, column in enumerate(
                    selected_numeric[start:start + 2]
                ):

                    with columns[offset]:
                        show_numeric_distribution(filtered_df, column)

        categorical_columns = filtered_df.select_dtypes(
            include=["object", "category", "bool"]
        ).columns.tolist()

        categorical_columns = [
            column
            for column in categorical_columns
            if filtered_df[column].nunique(dropna=True) <= 50
        ]

        if categorical_columns:

            st.divider()
            st.subheader("📊 Categorical Column Distributions")

            selected_categories = st.multiselect(
                "Choose categorical columns to visualize",
                options=categorical_columns,
                default=categorical_columns[:4]
            )

            for start in range(0, len(selected_categories), 2):

                columns = st.columns(2)

                for offset, column in enumerate(
                    selected_categories[start:start + 2]
                ):

                    with columns[offset]:
                        show_category_distribution(filtered_df, column)

    # -----------------------------------------------------
    # BUSINESS INSIGHTS
    # -----------------------------------------------------
    st.divider()
    st.subheader("💡 Dataset Insights")

    st.write(f"**Records in current view:** {total_records:,}")
    st.write(f"**Columns available:** {total_columns:,}")
    st.write(f"**Missing values in current view:** {missing_values:,}")

    if "ChurnValue" in filtered_df.columns:

        valid_churn = filtered_df["ChurnValue"].dropna()

        if not valid_churn.empty:

            insight_rate = valid_churn.mean() * 100

            st.write(f"**Current churn rate:** {insight_rate:.2f}%")

            if insight_rate >= 30:

                st.warning(
                    "Churn is 30% or higher in the selected data. "
                    "Review customer retention opportunities."
                )

            else:

                st.success(
                    "Churn is below 30% in the selected data."
                )

    st.caption(
        "Customer Churn Dashboard | Built using Python, Pandas, "
        "Plotly and Streamlit"
    )
    

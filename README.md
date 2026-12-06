# 📊 Customer Churn Analysis Dashboard

An interactive and dynamic data analytics dashboard built using **Python, Pandas, Plotly, and Streamlit** to explore customer churn patterns, analyse custom datasets, and generate meaningful business insights.

## 📌 Project Overview

Customer churn is an important challenge for businesses because losing customers can impact revenue and long-term growth.

This project provides an interactive dashboard to analyse customer data, understand churn behaviour, identify patterns among different customer segments, and explore factors associated with customer retention.

The dashboard supports both the original Telco Customer Churn dataset and custom CSV uploads, making it useful for exploring different datasets through dynamic analytics.

## 🎯 Project Objectives

- Analyse overall customer churn distribution.
- Identify churn patterns across different contract types.
- Understand the relationship between customer charges and churn.
- Analyse customer behaviour based on payment methods.
- Explore how internet services and additional services relate to churn.
- Understand customer demographics and tenure patterns.
- Support custom CSV uploads for flexible data analysis.
- Present meaningful business insights through an interactive dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis and application development |
| Pandas | Data cleaning and manipulation |
| Plotly | Interactive data visualizations |
| Streamlit | Interactive dashboard development |

## ✨ Dashboard Features

### 1. Multiple Data Sources
- **Inbuilt Data:** Analyse the original Telco Customer Churn dataset.
- **Upload Your CSV:** Upload and explore custom CSV datasets.
- **Prediction History:** View prediction history when available.

### 2. Dynamic Data Analysis
- Automatically identifies numeric and categorical columns.
- Displays dataset overview and key metrics.
- Generates numeric column distributions.
- Generates categorical column distributions.
- Adapts visualizations to the uploaded dataset.

### 3. Churn Analytics
When the dataset contains a supported `Churn` column:
- Customer churn distribution.
- Total customers, churned customers, and retained customers.
- Overall churn rate.
- Churn rate by tenure.
- Churn analysis across available categorical columns.
- Revenue-related numeric summaries when supported columns exist.

### 4. General Analytics
When a custom CSV does not contain a `Churn` column:
- Displays total records and columns.
- Shows missing value counts.
- Generates numeric distributions.
- Generates categorical distributions.
- Provides general dataset insights instead of churn-specific metrics.

### 5. Additional Features
- **Home:** Project overview and dataset summary.
- **Data:** Explore and download filtered datasets.
- **Predict:** Prediction page placeholder for future ML integration.
- **History:** View prediction history when available.
- **Dashboard:** Interactive analytics and visualizations.
- **Interactive Filters:** Filter datasets using available numeric columns.
- **Business Insights:** Understand important patterns in the selected dataset.

## 📈 Key Business Findings

Based on the Telco Customer Churn dataset, the analysis highlights:

- Overall customer churn rate is approximately **26.54%**.
- Month-to-month contract customers show a higher churn rate.
- Electronic check users have a higher churn tendency.
- Fiber optic customers show comparatively higher churn.
- Customers without online security tend to have higher churn.
- Customers with shorter tenure are more likely to leave.

*Note: These findings refer to the original Telco dataset. Results may vary depending on the selected dataset and dashboard filters.*

## 💡 Business Recommendations

Based on the observed patterns, businesses can consider:

1. Improve customer onboarding and engagement.
2. Encourage suitable long-term contract plans.
3. Strengthen technical support and online security services.
4. Review pricing and customer satisfaction.
5. Develop targeted customer retention strategies.
6. Monitor customers with shorter tenure for early signs of churn.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nindraswathi25-cmyk/Customer-Churn-Analysis.git
```

### 2. Navigate to the project folder

```bash
cd Customer-Churn-Analysis
```

### 3. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Run the Streamlit application

```bash
py -m streamlit run app.py
```

The dashboard will open in your default web browser.

## 📁 Project Structure

```text
Customer-Churn-Analysis/
│
├── data/
│   └── Telco-Customer-Churn.csv
│
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

## 🚀 Future Improvements

- Integrate a Machine Learning model for customer churn prediction.
- Enable customer-level churn predictions.
- Save prediction results in prediction history.
- Improve customer-level retention recommendations.
- Deploy the dashboard for public access.

## 👩‍💻 Author

**Swathi**

Aspiring Data Analyst | Python | SQL | Pandas | Machine Learning

**GitHub:** https://github.com/nindraswathi25-cmyk

---

⭐ If you find this project interesting, feel free to explore the repository!
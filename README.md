# 📊 Customer Churn Analysis Dashboard

An interactive data analytics dashboard built using **Python, Pandas, Plotly, and Streamlit** to explore customer churn patterns and generate meaningful business insights.

## 📌 Project Overview

Customer churn is an important challenge for businesses because losing customers can impact revenue and long-term growth.

This project analyses customer data to understand churn behaviour, identify patterns among different customer segments, and explore factors associated with customer retention.

The interactive Streamlit dashboard presents key metrics, visualizations, and business insights to support data-driven decision-making.

## 🎯 Project Objectives

- Analyse overall customer churn distribution.
- Identify churn patterns across different contract types.
- Understand the relationship between monthly charges and churn.
- Analyse customer behaviour based on payment methods.
- Explore how internet services and additional services relate to churn.
- Understand customer demographics and tenure patterns.
- Present actionable business insights through an interactive dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis and application development |
| Pandas | Data cleaning and manipulation |
| Plotly | Interactive data visualizations |
| Streamlit | Interactive dashboard development |

## ✨ Dashboard Features

- **Home:** Project overview and navigation.
- **Data:** Explore the customer dataset.
- **Predict:** Prediction page placeholder for future ML integration.
- **History:** View prediction history when available.
- **Dashboard:** Interactive customer churn analysis.
- **KPI Metrics:** Customer count, churn rate, and revenue-related metrics.
- **Interactive Filters:** Explore data using sidebar filters.
- **Visualizations:** Analyse churn across contracts, payment methods, internet services, tenure, and customer demographics.
- **Business Insights:** Understand important churn patterns and retention opportunities.

## 📈 Key Business Findings

The analysis highlights several customer churn patterns:

- Overall customer churn rate is approximately **26.54%**.
- Month-to-month contract customers show a higher churn rate.
- Electronic check users have a higher churn tendency.
- Fiber optic customers show comparatively higher churn.
- Customers without online security tend to have higher churn.
- Customers with shorter tenure are more likely to leave.

*Note: These findings should be interpreted alongside the dashboard filters and the dataset used.*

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
- Save prediction results in prediction history.
- Improve customer-level churn insights.
- Deploy the dashboard for public access.

## 👩‍💻 Author

**Swathi**

Aspiring Data Analyst | Python | SQL | Pandas | Machine Learning

**GitHub:** https://github.com/nindraswathi25-cmyk

---

⭐ If you find this project interesting, feel free to explore the repository!

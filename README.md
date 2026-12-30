# Cost and Profit Analytics

An end-to-end financial analytics project that transforms raw transaction data into actionable business insights using Python, SQL, Excel, Streamlit and Power BI.

**Core question:** Which products and regions generate the most profit, where are costs affecting margins, and is operating expenditure within budget?

> **Dataset notice:** This project uses synthetic business data generated with Python (seed 42). It does not represent a real company. The dataset contains deliberately introduced data-quality issues for cleaning and analysis.

## Project Overview

The project analyzes 36 months of business transactions (January 2023 – December 2025), covering four products and four regions.

It includes:
- Data generation and data-quality checks.
- Data cleaning and product-wise IQR outlier detection.
- Financial KPI calculations and profitability analysis.
- SQL-based business analysis.
- Interactive Streamlit dashboard.
- Excel financial dashboard.
- Interactive Power BI dashboard.
- Revenue forecasting backtesting.

## Key Results

| Metric | Result |
|---|---:|
| Raw records | 580 |
| Clean records | 576 |
| Total Revenue | ₹9.84 Cr |
| Gross Profit | ₹4.02 Cr |
| Operating Profit | ₹2.56 Cr |
| Gross Margin | 40.9% |
| Operating Margin | 26.0% |

### Business Insights

- **Product profitability:** Basic Sensor contributes approximately 35% of revenue but has a relatively low gross margin of 20.9%, making its pricing and input costs worth reviewing.
- **Regional performance:** East has the lowest operating margin at approximately 20.0%.
- **Year-on-year performance:** Revenue increased by approximately 6.1% in 2025 compared with 2024, while operating margin declined from approximately 27.0% to 24.8%.
- **Budget monitoring:** Operating expenses were approximately 4.4% above budget.

These findings are based on synthetic data and illustrate how financial analytics can support business decisions.

## Technology Stack

| Area | Tools |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Plotly |
| Interactive Dashboard | Streamlit |
| Database | SQLite |
| Querying | SQL |
| Spreadsheet Reporting | Microsoft Excel, OpenPyXL |
| Business Intelligence | Microsoft Power BI, DAX |
| Testing | Pytest |

## Project Structure

```text
cost-profit-analyzer/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   ├── generate_data.py
│   ├── data_cleaning.py
│   ├── financial_metrics.py
│   ├── analysis.py
│   ├── insights.py
│   └── build_excel.py
│
├── dashboard/
│   └── app.py
│
├── excel/
│   └── financial_analysis.xlsx
│
├── sql/
│   └── business_analysis.sql
│
├── powerbi/
│   └── dashboard_assets/
│       └── guide.md
│
├── screenshots/
│   ├── financial_overview.png
│   └── profitability_analysis.png
│
├── tests/
│   └── test_core.py
│
├── requirements.txt
├── README.md
└── Financial_Performance_and_Profitability_Analysis.pbix
```

## Dashboard Features

### 1. Streamlit Dashboard

The Streamlit dashboard includes five sections:

1. **Trends:** Monthly revenue, gross profit, operating profit, margins and forecast backtesting.
2. **Products & Regions:** Comparative profitability analysis and revenue contribution.
3. **Costs:** Cost composition and operating expenditure against budget.
4. **Insights:** Automatically generated business observations and suggested actions.
5. **Data Quality:** Cleaning and validation summary.

Interactive filters are available for year, region, category and product. The dashboard also supports downloading a monthly report as CSV.

### 2. Power BI Dashboard

The project also includes a two-page interactive Power BI report.

**Page 1 – Financial Overview**
- Revenue KPI
- Cost of Goods Sold (COGS) KPI
- Gross Profit KPI
- Operating Profit KPI
- Revenue vs COGS comparison
- Gross Profit trend
- Interactive date slicer

**Page 2 – Profitability Analysis**
- Gross Margin percentage KPI
- Operating Margin percentage KPI
- Monthly Gross Margin trend
- Monthly Operating Margin trend
- Monthly Operating Profit
- Monthly Operating Expense Variance

The report uses DAX measures for financial calculations and an interactive date slicer to explore financial performance across different periods.

Power BI screenshots are available in the `screenshots/` folder.

## Data Cleaning

The cleaning pipeline:
- Standardizes text fields and region names.
- Handles invalid dates and missing or non-numeric values.
- Removes invalid negative values and duplicate records.
- Flags unit-sales outliers using the 1.5 × IQR rule, calculated separately for each product.
- Preserves flagged outliers rather than automatically removing them.
- Generates a quality report and SQLite database.

The raw dataset remains unchanged.

## Financial Metrics

The following metrics are calculated:

- Revenue = Units × Unit Price
- COGS = Units × Unit Cost
- Gross Profit = Revenue − COGS
- Operating Profit = Gross Profit − Marketing Spend − Other Operating Expenses
- Gross Margin = Gross Profit / Revenue
- Operating Margin = Operating Profit / Revenue
- Operating Expense Variance = Actual Operating Expenses − Budgeted Operating Expenses

## SQL Analysis

The SQL file (`sql/business_analysis.sql`) includes five business-oriented queries:

1. Monthly revenue and gross-profit trends using CTEs and `LAG()`.
2. Product profitability ranking using joins and `RANK()`.
3. Regional performance classification using `CASE`.
4. Cost composition and contribution analysis.
5. Operating expense variance by region and year.

## Forecast Evaluation

Three simple forecasting baselines are evaluated:
- Naive forecast.
- Seasonal naive forecast.
- Linear trend forecast.

A rolling one-step-ahead backtest evaluates the last 12 months using Mean Absolute Percentage Error (MAPE).

The linear trend model does not outperform the naive baseline on this dataset, so no forecast is presented as a reliable prediction.

## Excel Dashboard

The generated workbook (`excel/financial_analysis.xlsx`) contains six worksheets:

- Summary
- Raw
- Clean
- Products
- Regions
- Monthly

The Summary sheet includes five financial KPI cards and four charts.

## Installation and Usage

The setup below was verified from a fresh GitHub clone using Python 3.12.3 on Windows.

### 1. Clone the repository

```bash
git clone https://github.com/Ash05-A/cost-profit-Analyzer.git
cd cost-profit-analyzer
```

### 2. Create and activate a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Generate the dataset

```bash
python src/generate_data.py
```

### 5. Clean and prepare the data

```bash
python src/data_cleaning.py
```

### 6. Generate the Excel dashboard

```bash
python src/build_excel.py
```

### 7. Run the Streamlit dashboard

```bash
streamlit run dashboard/app.py
```

### 8. Run tests

```powershell
python -m pytest -q
```

## Testing

Run the test suite from the repository root:

```powershell
python -m pytest -q
```

**Verified result:** all five automated tests pass (`5 passed`). Use `python -m pytest` rather than the standalone `pytest` launcher to ensure the active Python environment is used.

## Future Improvements

- Deploy the Streamlit dashboard for public access.
- Introduce more advanced forecasting models and compare them against statistical baselines.
- Add automated data-quality monitoring.
- Improve reporting automation and dashboard integration.

---

**Disclaimer:** This is an educational analytics project using synthetic data. Financial observations and suggested actions are illustrative and should not be interpreted as actual business recommendations.
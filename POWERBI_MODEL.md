# 📊 Power BI Data Modeling & DAX Documentation (Day 5)

This document provides a comprehensive walkthrough of the **Day 5 Power BI Data Modeling & DAX** pipeline built for the End-to-End E-Commerce Sales & Customer Retention Analysis project.

The working Power BI report file is stored at [`powerbi/olist_executive_dashboard.pbix`](file:///c:/Users/Test/Desktop/sql/powerbi/olist_executive_dashboard.pbix).

---

## 📑 Table of Contents
1. [Step 1: Python Time-Series Preparation (`step5_monthly_trends.py`)](#step-1-python-time-series-preparation)
2. [Step 2: Power BI Data Model Configuration](#step-2-power-bi-data-model-configuration)
3. [Step 3: Core DAX Business Measures](#step-3-core-dax-business-measures)
4. [Visual Proof & Verification Screenshots](#visual-proof--verification-screenshots)

---

## Step 1: Python Time-Series Preparation

To support monthly trend analysis, revenue tracking, and seasonal sales visuals in Power BI, `python-eda/step5_monthly_trends.py` was developed to transform raw order timestamps into standardized monthly intervals.

### Python Code (`python-eda/step5_monthly_trends.py`)
```python
import pandas as pd

# 1. Load orders and order_items
orders: pd.DataFrame = pd.read_csv("olist_orders_dataset.csv")
order_items: pd.DataFrame = pd.read_csv("olist_order_items_dataset.csv")

# 2. Filter to delivered orders and parse purchase date
delivered: pd.DataFrame = orders[orders["order_status"] == "delivered"].copy()
delivered["order_purchase_timestamp"] = pd.to_datetime(delivered["order_purchase_timestamp"])
delivered["order_delivered_customer_date"] = pd.to_datetime(delivered["order_delivered_customer_date"])

# Calculate delivery days and extract Year-Month (YYYY-MM-01 for clean Power BI Date typing)
delivered["delivery_days"] = (
    delivered["order_delivered_customer_date"] - delivered["order_purchase_timestamp"]
).dt.days
delivered["month_start"] = delivered["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()

# 3. Merge with order_items and aggregate by month
merged: pd.DataFrame = pd.merge(delivered, order_items, on="order_id", how="inner")

monthly_summary: pd.DataFrame = (
    merged.groupby("month_start", as_index=False)
    .agg(
        total_revenue=("price", "sum"),
        total_freight=("freight_value", "sum"),
        total_orders=("order_id", "nunique"),
        avg_delivery_days=("delivery_days", "mean")
    )
    .sort_values(by="month_start")
)

monthly_summary["total_revenue"] = monthly_summary["total_revenue"].round(2)
monthly_summary["total_freight"] = monthly_summary["total_freight"].round(2)
monthly_summary["avg_delivery_days"] = monthly_summary["avg_delivery_days"].round(1)

print("Monthly Revenue Summary (first 10 months):")
print(monthly_summary.head(10).to_string(index=False))

# 4. Export for Power BI
monthly_summary.to_csv("clean_monthly_sales.csv", index=False)
print("\nSaved clean_monthly_sales.csv successfully!")
```

### Generated Output Artifact: `clean_monthly_sales.csv`
- Truncates timestamps to the first day of each month (`YYYY-MM-01`), enabling Power BI's continuous timeline scales and automatic Date Hierarchy generation.
- Spans 23 monthly periods from September 2016 through October 2018.
- Covers total merchandise revenue, freight revenue, distinct orders delivered, and average transit days per month.

---

## Step 2: Power BI Data Model Configuration

Three clean, pre-aggregated analytical tables were imported into **Power BI Desktop** ([`powerbi/olist_executive_dashboard.pbix`](file:///c:/Users/Test/Desktop/sql/powerbi/olist_executive_dashboard.pbix)):

| Table Name | Source File | Records | Primary Granularity | Purpose |
|:---|:---|:---:|:---|:---|
| **`clean_monthly_sales`** | `clean_monthly_sales.csv` | 23 rows | Monthly (`month_start`) | Monthly revenue, order volume, freight costs, and transit trend visuals. |
| **`clean_state_summary`** | `clean_state_summary.csv` | 27 rows | Geographic State (`customer_state`) | Regional revenue distribution, state-level orders, and delivery lead time benchmarking. |
| **`clean_top_products`** | `clean_top_products.csv` | 20 rows | Product SKU (`product_id`) | Top revenue-generating products, order frequencies, and average unit price comparisons. |

### Data Type Verification:
- **`month_start`**: Explicitly typed as `Date` (calendar icon confirmed in Power BI), activating built-in time intelligence, drill-downs (Year, Quarter, Month, Day), and continuous line chart axes.
- **`total_revenue` & `total_freight`**: Formatted as Currency / Decimal numbers.
- **`total_orders`**: Formatted as Whole Numbers.

---

## Step 3: Core DAX Business Measures

Four dynamic business measures were written in Power BI using Data Analysis Expressions (DAX) to drive executive cards and charts.

### 1. Total Realized Revenue
Calculates total gross merchandise volume across delivered sales:
```dax
Total Revenue = SUM(clean_monthly_sales[total_revenue])
```

### 2. Total Order Volume
Calculates the aggregate count of fulfilled orders:
```dax
Total Orders = SUM(clean_monthly_sales[total_orders])
```

### 3. Average Order Value (AOV)
Calculates revenue per transaction, safely handling potential division-by-zero errors using `DIVIDE()`:
```dax
Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)
```

### 4. Average Delivery Days
Computes average logistics transit lead time across Brazilian states:
```dax
Avg Delivery Days = AVERAGE(clean_state_summary[avg_delivery_days])
```

### 💡 Why DAX Measures Instead of Calculated Columns?
- **Dynamic Context Transition:** DAX measures are computed on-the-fly based on active report filters, slicers (e.g., date ranges, states), and drill-downs, whereas calculated columns remain static.
- **Memory Optimization:** Measures consume no persistent RAM in the VertiPaq engine, keeping `.pbix` file sizes minimal and report performance fast.

---

## Visual Proof & Verification Screenshots

### Data Model & Table Verification
Power BI Data pane showing all three imported summary tables and verified `month_start` Date Hierarchy:

![Data Model](powerbi/screenshots/model_view.png)

---

### Core DAX Measures Implementation
Power BI Fields pane displaying the 4 created DAX measures (`Average Order Value`, `Avg Delivery Days`, `Total Orders`, and `Total Revenue`) housed in `clean_monthly_sales`:

![DAX Measures](powerbi/screenshots/dax_measures.png)

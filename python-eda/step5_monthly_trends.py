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
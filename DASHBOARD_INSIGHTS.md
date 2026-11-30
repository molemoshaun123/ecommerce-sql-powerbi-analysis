# 📊 Executive Dashboard & Commercial Insights (Days 6 & 7)

This document presents the visual executive dashboard, key commercial findings, and strategic business recommendations from the **Olist Brazilian E-Commerce** analysis across **96,478 delivered orders** (`R$ 13.22M` realized merchandise revenue).

All visuals are generated automatically from clean datasets using [`python-eda/step6_dashboard_visuals.py`](file:///c:/Users/Test/Desktop/sql/python-eda/step6_dashboard_visuals.py).

---

## 🖼️ Executive Dashboard Preview

![Olist Executive Dashboard](dashboard/olist_executive_dashboard.png)

### Individual Visual Components

#### 1. Executive KPI Summary
![KPI Summary Banner](dashboard/kpi_summary_banner.png)

#### 2. Monthly Realized Revenue Trend
![Monthly Revenue Trend](dashboard/monthly_revenue_trend.png)

#### 3. Top 10 States by Revenue & Average Delivery Days
![Top States Revenue & Delivery](dashboard/top_states_revenue_delivery.png)

#### 4. Top 10 Revenue-Generating Products
![Top Products Table](dashboard/top_products_table.png)

---

## 🔍 Key Commercial Findings

1. **Geographic Concentration:**
   - **São Paulo (`SP`)** alone generates **38.3%** of all merchandise revenue (**R$ 5.07M** across 40,501 orders).
   - Combined, the top 3 southeastern states (**`SP`, `RJ`, and `MG`**) account for **over 63%** of total national sales, showing heavy regional reliance.

2. **Delivery Speed vs. Distance Bottleneck:**
   - Fulfillment speed varies dramatically by region: orders in **`SP`** arrive in **8.3 days** on average, whereas northern and northeastern states like **Bahia (`BA`)** average **18.8 days**—more than twice as long.
   - Despite these regional transit bottlenecks, overall deliveries across Brazil still arrive **11.88 days ahead** of conservative customer-facing delivery estimates.

3. **Seasonality & Peak Demand:**
   - Monthly revenue climbed steadily throughout 2017 and surged in **November 2017** (**R$ 987.77K** across **7,289 orders**) driven by Black Friday demand.
   - Following Q4 2017, baseline demand permanently stepped up, stabilizing between **R$ 820K and R$ 990K per month** throughout 2018.

4. **Dual Product Strategy:**
   - Top revenue drivers split into two clear commercial segments:
     - **High-Ticket / Low-Volume Items:** e.g., SKU `d6160fb7...` generated **R$ 45,949.35** across just **33 orders** at an average price of **R$ 1,392.40**.
     - **High-Volume / Everyday Items:** e.g., SKU `99a4788c...` generated **R$ 42,049.66** across **477 orders** at an average price of **R$ 88.15**.

---

## 💡 Actionable Business Recommendations

1. **Expand Regional Fulfillment & Carrier Partnerships (`RJ`, `MG`, `BA`):**
   - Open regional fulfillment hubs or onboard local courier partners dedicated to high-volume markets (`RJ`, `MG`) and slow-transit regions (`BA`). Cutting transit times below **12 days** will improve customer satisfaction and boost repeat purchase rates.

2. **Pre-Position Top-20 SKU Inventory Ahead of Q4:**
   - Stage stock for the top 20 revenue-generating SKUs in regional warehouses ahead of October–November to absorb Black Friday demand surges (**+53% MoM spikes**) without causing stockouts or shipping delays.

3. **Tighten Checkout Delivery Estimates to Boost Conversion:**
   - Replace overly conservative delivery promises (which currently carry an **11.88-day buffer**) with realistic SLA windows anchored to the actual **10.0-day median transit time**. Showing faster, accurate delivery dates at checkout directly increases cart conversion.

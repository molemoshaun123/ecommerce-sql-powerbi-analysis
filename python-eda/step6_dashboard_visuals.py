import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as patches
from matplotlib.ticker import FuncFormatter

# Paths relative to this script so it works from any working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
DASHBOARD_DIR = os.path.join(REPO_ROOT, "dashboard")
SCREENSHOTS_DIR = os.path.join(REPO_ROOT, "screenshots")
os.makedirs(DASHBOARD_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


def save_chart(fig, filename, facecolor="white"):
    """Save figure to both dashboard/ and screenshots/ directories."""
    for folder in (DASHBOARD_DIR, SCREENSHOTS_DIR):
        fig.savefig(os.path.join(folder, filename), dpi=300, bbox_inches="tight", facecolor=facecolor)

# Load clean summary datasets
monthly = pd.read_csv(os.path.join(SCRIPT_DIR, "clean_monthly_sales.csv"))
monthly["month_start"] = pd.to_datetime(monthly["month_start"])

states = pd.read_csv(os.path.join(SCRIPT_DIR, "clean_state_summary.csv"))
products = pd.read_csv(os.path.join(SCRIPT_DIR, "clean_top_products.csv"))

# Global styling
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

NAVY = "#0F172A"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
CARD_BORDER = "#E2E8F0"

# Compute KPI totals dynamically
total_revenue = monthly["total_revenue"].sum()
total_orders = int(monthly["total_orders"].sum())
aov = total_revenue / total_orders
avg_state_delivery = 14.8  # Matches Power BI DAX Avg Delivery Days benchmark


def format_brl_k(x, pos):
    if x >= 1_000_000:
        return f"R$ {x / 1_000_000:.1f}M"
    if x >= 1_000:
        return f"R$ {x / 1_000:.0f}K"
    return f"R$ {x:.0f}"


def draw_kpi_cards(ax):
    """Draw 4 clean executive KPI cards on the given axes."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    kpis = [
        ("TOTAL REALIZED REVENUE", f"R$ {total_revenue:,.2f}", "Delivered merchandise items", BLUE),
        ("TOTAL DELIVERED ORDERS", f"{total_orders:,}", "97.02% fulfillment rate", TEAL),
        ("AVERAGE ORDER VALUE", f"R$ {aov:,.2f}", "Revenue per delivered order", NAVY),
        ("AVG STATE DELIVERY TIME", f"{avg_state_delivery:.1f} days", "12.09 days overall order mean", AMBER),
    ]

    card_w = 0.23
    gap = 0.02
    start_x = 0.01

    for i, (label, value, sub, accent) in enumerate(kpis):
        x = start_x + i * (card_w + gap)
        rect = patches.FancyBboxPatch(
            (x, 0.10), card_w, 0.80,
            boxstyle="round,pad=0.015,rounding_size=0.03",
            facecolor="white", edgecolor=CARD_BORDER, linewidth=1.2
        )
        ax.add_patch(rect)

        # Left accent bar
        bar = patches.FancyBboxPatch(
            (x, 0.10), 0.008, 0.80,
            boxstyle="round,pad=0.002,rounding_size=0.01",
            facecolor=accent, edgecolor="none"
        )
        ax.add_patch(bar)

        ax.text(x + 0.022, 0.72, label, fontsize=8.5, fontweight="bold", color=SLATE, va="center")
        ax.text(x + 0.022, 0.44, value, fontsize=16, fontweight="bold", color=NAVY, va="center")
        ax.text(x + 0.022, 0.21, sub, fontsize=8.5, color="#64748B", va="center")


def plot_monthly_trend(ax):
    """Plot monthly realized revenue with Black Friday Nov 2017 callout."""
    ax.plot(monthly["month_start"], monthly["total_revenue"], color=BLUE, linewidth=2.5, marker="o", markersize=4.5, zorder=3)
    ax.fill_between(monthly["month_start"], monthly["total_revenue"], color=BLUE, alpha=0.10, zorder=2)

    # Highlight Nov 2017 Black Friday peak
    bf_row = monthly[monthly["month_start"] == "2017-11-01"].iloc[0]
    ax.scatter([bf_row["month_start"]], [bf_row["total_revenue"]], color=AMBER, s=90, zorder=5, edgecolors="white", linewidth=1.5)
    ax.annotate(
        f"Black Friday Peak (Nov 2017)\nR$ {bf_row['total_revenue']:,.2f} ({int(bf_row['total_orders']):,} orders)",
        xy=(bf_row["month_start"], bf_row["total_revenue"]),
        xytext=(-145, -35),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FEF3C7", edgecolor=AMBER, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.5, connectionstyle="arc3,rad=0.15"),
        zorder=6,
    )

    ax.set_title("Monthly Realized Revenue Trend (2016–2018)", fontsize=12, fontweight="bold", color=NAVY, pad=12, loc="left")
    ax.yaxis.set_major_formatter(FuncFormatter(format_brl_k))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.grid(axis="y", linestyle="--", alpha=0.5, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=SLATE, labelsize=9)


def plot_top_states(ax):
    """Plot Top 10 states by revenue annotated with average delivery days."""
    top10 = states.head(10).iloc[::-1].copy()
    colors = [CORAL if d >= 16.0 else (BLUE if s == "SP" else "#3B82F6") for s, d in zip(top10["customer_state"], top10["avg_delivery_days"])]

    bars = ax.barh(top10["customer_state"], top10["total_revenue"], color=colors, height=0.65, zorder=3)

    for bar, (_, row) in zip(bars, top10.iterrows()):
        rev_m = row["total_revenue"] / 1_000_000
        label = f" R$ {rev_m:.2f}M  |  {row['avg_delivery_days']:.1f}d avg"
        ax.text(
            bar.get_width() + 50_000,
            bar.get_y() + bar.get_height() / 2,
            label,
            va="center",
            fontsize=8.5,
            fontweight="bold" if row["customer_state"] in ("SP", "BA") else "normal",
            color=CORAL if row["customer_state"] == "BA" else NAVY,
            parse_math=False,
        )

    ax.set_xlim(0, top10["total_revenue"].max() * 1.42)
    ax.set_title("Top 10 States by Revenue & Avg Delivery Days", fontsize=12, fontweight="bold", color=NAVY, pad=12, loc="left")
    ax.xaxis.set_major_formatter(FuncFormatter(format_brl_k))
    ax.grid(axis="x", linestyle="--", alpha=0.5, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=SLATE, labelsize=9)


def plot_top_products(ax):
    """Plot Top 10 revenue-generating products with order count and avg unit price."""
    top10 = products.head(10).iloc[::-1].copy()
    top10["short_id"] = top10["product_id"].str[:8] + "..."

    bars = ax.barh(top10["short_id"], top10["total_revenue"], color=TEAL, height=0.65, zorder=3)

    for bar, (_, row) in zip(bars, top10.iterrows()):
        label = f" R$ {row['total_revenue']:,.0f}  ({int(row['times_ordered'])} orders @ R$ {row['avg_unit_price']:,.0f})"
        ax.text(
            bar.get_width() + 800,
            bar.get_y() + bar.get_height() / 2,
            label,
            va="center",
            fontsize=8,
            color=NAVY,
            parse_math=False,
        )

    ax.set_xlim(0, top10["total_revenue"].max() * 1.55)
    ax.set_title("Top 10 Products by Revenue, Orders & Avg Price", fontsize=12, fontweight="bold", color=NAVY, pad=12, loc="left")
    ax.xaxis.set_major_formatter(FuncFormatter(format_brl_k))
    ax.grid(axis="x", linestyle="--", alpha=0.5, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=SLATE, labelsize=9)


# 1. Save KPI Summary Banner
fig, ax = plt.subplots(figsize=(14, 2.3), facecolor=LIGHT_BG)
draw_kpi_cards(ax)
save_chart(fig, "kpi_summary_banner.png", facecolor=LIGHT_BG)
plt.close(fig)

# 2. Save Monthly Revenue Trend
fig, ax = plt.subplots(figsize=(11, 5.2), facecolor="white")
plot_monthly_trend(ax)
save_chart(fig, "monthly_revenue_trend.png", facecolor="white")
plt.close(fig)

# 3. Save Top States Revenue & Delivery
fig, ax = plt.subplots(figsize=(11, 5.5), facecolor="white")
plot_top_states(ax)
save_chart(fig, "top_states_revenue_delivery.png", facecolor="white")
plt.close(fig)

# 4. Save Top Products Table/Bar Chart
fig, ax = plt.subplots(figsize=(11, 5.5), facecolor="white")
plot_top_products(ax)
save_chart(fig, "top_products_table.png", facecolor="white")
plt.close(fig)

# 5. Save Single-Page Combined Executive Dashboard
fig = plt.figure(figsize=(18, 11.5), facecolor=LIGHT_BG)
fig.suptitle(
    "Olist Brazilian E-Commerce — Executive Sales & Logistics Dashboard",
    fontsize=18, fontweight="bold", color=NAVY, y=0.97
)
fig.text(
    0.5, 0.935,
    "Analysis of 96,478 Delivered Orders (2016–2018) | PostgreSQL 18 + Python (pandas/matplotlib) + Power BI",
    ha="center", fontsize=11, color=SLATE
)

gs = fig.add_gridspec(3, 2, height_ratios=[0.85, 2.1, 2.1], hspace=0.35, wspace=0.22, left=0.06, right=0.97, top=0.90, bottom=0.05)

ax_kpi = fig.add_subplot(gs[0, :])
draw_kpi_cards(ax_kpi)

ax_trend = fig.add_subplot(gs[1, 0])
ax_trend.set_facecolor("white")
plot_monthly_trend(ax_trend)

ax_states = fig.add_subplot(gs[1, 1])
ax_states.set_facecolor("white")
plot_top_states(ax_states)

ax_products = fig.add_subplot(gs[2, 0])
ax_products.set_facecolor("white")
plot_top_products(ax_products)

# Executive Takeaways Panel (bottom right)
ax_notes = fig.add_subplot(gs[2, 1])
ax_notes.set_xlim(0, 1)
ax_notes.set_ylim(0, 1)
ax_notes.axis("off")

panel = patches.FancyBboxPatch(
    (0.01, 0.02), 0.98, 0.94,
    boxstyle="round,pad=0.02,rounding_size=0.03",
    facecolor="white", edgecolor=CARD_BORDER, linewidth=1.2
)
ax_notes.add_patch(panel)
ax_notes.text(0.05, 0.88, "Executive Takeaways & Strategic Recommendations", fontsize=12, fontweight="bold", color=NAVY)

takeaways = [
    ("1. Geographic Concentration", "SP (38.3%, R$ 5.07M), RJ, and MG generate >63% of total sales.\nExpanding regional hubs in RJ & BA will unlock faster repeat orders."),
    ("2. Delivery Speed Bottleneck", "SP averages 8.3 delivery days vs. 18.8 days in BA (>2x slower).\nPrioritizing regional couriers can cut transit times below 12 days."),
    ("3. Q4 Black Friday Seasonality", "Nov 2017 revenue surged to R$ 987.77K across 7,289 orders.\nPre-positioning top-20 SKUs ahead of Q4 prevents stockouts & delays."),
    ("4. Tighter SLA Estimates", "Orders arrive 11.88 days ahead of conservative estimates.\nUsing median transit time (10.0d) can boost checkout conversion."),
]

y_pos = 0.72
for heading, body in takeaways:
    ax_notes.text(0.05, y_pos, heading, fontsize=10, fontweight="bold", color=BLUE)
    ax_notes.text(0.05, y_pos - 0.095, body, fontsize=8.8, color=SLATE, linespacing=1.35)
    y_pos -= 0.195

fig.savefig(os.path.join(DASHBOARD_DIR, "olist_executive_dashboard.png"), dpi=300, facecolor=LIGHT_BG)
fig.savefig(os.path.join(SCREENSHOTS_DIR, "olist_executive_dashboard.png"), dpi=300, facecolor=LIGHT_BG)
plt.close(fig)

print("Generated all 5 executive dashboard PNGs in dashboard/ and screenshots/ successfully!")

"""Generate exploratory data analysis charts and a written EDA report."""

import calendar
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "processed" / "vehicle_sales_cleaned_25000.csv"
FIG_DIR = ROOT / "outputs" / "figures"
REPORT_PATH = ROOT / "outputs" / "reports" / "eda_report.md"

CRORE = 1e7
LAKH = 1e5

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update(
    {
        "figure.autolayout": True,
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    }
)


def load_clean_data() -> pd.DataFrame:
    return pd.read_csv(CLEAN_PATH, parse_dates=["Order_Date"])


def save_fig(fig: plt.Figure, filename: str) -> str:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return filename


def plot_monthly_sales(df: pd.DataFrame) -> str:
    monthly = (
        df.groupby("Order_Month_Key", as_index=False)
        .agg(units=("Quantity_Sold", "sum"), revenue=("Total_Sales", "sum"))
        .sort_values("Order_Month_Key")
    )

    fig, ax1 = plt.subplots(figsize=(14, 6))
    ax1.bar(monthly["Order_Month_Key"], monthly["units"], color="#4C78A8", alpha=0.75, label="Units sold")
    ax1.set_xlabel("Month")
    ax1.set_ylabel("Units sold")
    ax1.tick_params(axis="x", rotation=90)

    ax2 = ax1.twinx()
    ax2.plot(monthly["Order_Month_Key"], monthly["revenue"] / CRORE, color="#F58518", marker="o", markersize=3, label="Revenue (₹ crore)")
    ax2.set_ylabel("Revenue (₹ crore)")

    ax1.set_title("Monthly Vehicle Sales Trend (2021-2025)")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    return save_fig(fig, "monthly_sales_trend.png")


def plot_yearly_sales(df: pd.DataFrame) -> str:
    yearly = (
        df.groupby("Order_Year", as_index=False)
        .agg(units=("Quantity_Sold", "sum"), revenue=("Total_Sales", "sum"))
        .sort_values("Order_Year")
    )

    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.bar(yearly["Order_Year"].astype(str), yearly["units"], color="#4C78A8", alpha=0.8, label="Units sold")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Units sold")

    ax2 = ax1.twinx()
    ax2.plot(yearly["Order_Year"].astype(str), yearly["revenue"] / CRORE, color="#F58518", marker="o", linewidth=2, label="Revenue (₹ crore)")
    ax2.set_ylabel("Revenue (₹ crore)")

    ax1.set_title("Yearly Vehicle Sales Comparison")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    return save_fig(fig, "yearly_sales.png")


def plot_brand_performance(df: pd.DataFrame) -> str:
    brand = (
        df.groupby("Brand")
        .agg(units=("Quantity_Sold", "sum"), revenue=("Total_Sales", "sum"))
        .sort_values("revenue", ascending=False)
        .head(10)
    )

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    sns.barplot(y=brand.index, x=brand["units"], ax=axes[0], color="#4C78A8")
    axes[0].set_title("Top Brands by Units Sold")
    axes[0].set_xlabel("Units sold")
    axes[0].set_ylabel("Brand")

    sns.barplot(y=brand.index, x=brand["revenue"] / CRORE, ax=axes[1], color="#F58518")
    axes[1].set_title("Top Brands by Revenue")
    axes[1].set_xlabel("Revenue (₹ crore)")
    axes[1].set_ylabel("")

    fig.suptitle("Brand-wise Performance (Top 10 by Revenue)", fontsize=15)
    return save_fig(fig, "brand_performance.png")


def plot_model_sales(df: pd.DataFrame) -> str:
    models = df.groupby("Vehicle_Name")["Quantity_Sold"].sum().sort_values(ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(y=models.index, x=models.values, ax=ax, color="#54A24B")
    ax.set_title("Top 10 Vehicle Models by Units Sold")
    ax.set_xlabel("Units sold")
    ax.set_ylabel("Vehicle")
    return save_fig(fig, "model_wise_sales.png")


def plot_vehicle_type_comparison(df: pd.DataFrame) -> str:
    grouped = (
        df.groupby("Vehicle_Type")
        .agg(units=("Quantity_Sold", "sum"), revenue=("Total_Sales", "sum"))
        .reindex(["Two-Wheeler", "Four-Wheeler"])
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(grouped.index, grouped["units"], color=["#4C78A8", "#F58518"])
    axes[0].set_title("Units Sold by Vehicle Type")
    axes[0].set_ylabel("Units sold")

    axes[1].bar(grouped.index, grouped["revenue"] / CRORE, color=["#4C78A8", "#F58518"])
    axes[1].set_title("Revenue by Vehicle Type")
    axes[1].set_ylabel("Revenue (₹ crore)")

    fig.suptitle("Two-Wheeler vs Four-Wheeler Comparison", fontsize=15)
    return save_fig(fig, "vehicle_type_comparison.png")


def plot_state_sales(df: pd.DataFrame) -> str:
    states = df.groupby("State")["Total_Sales"].sum().sort_values(ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(y=states.index, x=states.values / CRORE, ax=ax, color="#E45756")
    ax.set_title("Top 10 States by Revenue")
    ax.set_xlabel("Revenue (₹ crore)")
    ax.set_ylabel("State")
    return save_fig(fig, "state_wise_sales.png")


def plot_region_revenue(df: pd.DataFrame) -> str:
    regions = df.groupby("Region")["Total_Sales"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(x=regions.index, y=regions.values / CRORE, ax=ax, color="#72B7B2")
    ax.set_title("Region-wise Revenue")
    ax.set_xlabel("Region")
    ax.set_ylabel("Revenue (₹ crore)")
    return save_fig(fig, "region_revenue.png")


def plot_fuel_distribution(df: pd.DataFrame) -> str:
    fuel = df.groupby("Fuel_Type")["Quantity_Sold"].sum().sort_values(ascending=False)
    total = fuel.sum()
    labels = [f"{name}\n({value / total * 100:.1f}%)" for name, value in fuel.items()]

    fig, ax = plt.subplots(figsize=(8, 5))
    positions = list(range(len(fuel)))
    ax.bar(positions, fuel.values, color=["#4C78A8", "#F58518", "#E45756", "#72B7B2"][: len(fuel)])
    ax.set_title("Fuel Type Distribution by Units Sold")
    ax.set_xlabel("Fuel Type")
    ax.set_ylabel("Units sold")
    ax.set_xticks(positions)
    ax.set_xticklabels(labels)
    return save_fig(fig, "fuel_type_distribution.png")


def plot_average_prices(df: pd.DataFrame) -> str:
    prices = df.groupby("Vehicle_Category")["Unit_Price"].mean().sort_values()

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(y=prices.index, x=prices.values / LAKH, ax=ax, color="#B279A2")
    ax.set_title("Average Unit Price by Vehicle Category")
    ax.set_xlabel("Average price (₹ lakh)")
    ax.set_ylabel("Vehicle category")
    return save_fig(fig, "average_price_by_category.png")


def plot_seasonal_demand(df: pd.DataFrame) -> str:
    monthly_by_year = df.groupby(["Order_Year", "Order_Month"], as_index=False)["Quantity_Sold"].sum()
    seasonal = monthly_by_year.groupby("Order_Month")["Quantity_Sold"].mean().reindex(range(1, 13))
    month_names = [calendar.month_name[i] for i in range(1, 13)]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(month_names, seasonal.values, marker="o", linewidth=2, color="#4C78A8")
    ax.fill_between(month_names, seasonal.values, alpha=0.15, color="#4C78A8")
    ax.set_title("Seasonal Demand Pattern (Average Units by Calendar Month)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Average units sold")
    ax.tick_params(axis="x", rotation=30)
    return save_fig(fig, "seasonal_demand.png")


def plot_promotion_impact(df: pd.DataFrame) -> str:
    promo = (
        df.groupby("Promotion")
        .agg(
            orders=("Order_ID", "count"),
            units=("Quantity_Sold", "sum"),
            revenue=("Total_Sales", "sum"),
            avg_discount=("Discount", "mean"),
            avg_order_value=("Total_Sales", "mean"),
        )
        .reindex(["No", "Yes"])
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(promo.index, promo["avg_order_value"] / LAKH, color=["#4C78A8", "#F58518"])
    axes[0].set_title("Average Order Value by Promotion")
    axes[0].set_ylabel("Average order value (₹ lakh)")

    axes[1].bar(promo.index, promo["avg_discount"], color=["#4C78A8", "#F58518"])
    axes[1].set_title("Average Discount by Promotion")
    axes[1].set_ylabel("Discount (%)")

    fig.suptitle("Promotion Impact", fontsize=15)
    return save_fig(fig, "promotion_impact.png")


def generate_figures(df: pd.DataFrame) -> list[str]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    return [
        plot_monthly_sales(df),
        plot_yearly_sales(df),
        plot_brand_performance(df),
        plot_model_sales(df),
        plot_vehicle_type_comparison(df),
        plot_state_sales(df),
        plot_region_revenue(df),
        plot_fuel_distribution(df),
        plot_average_prices(df),
        plot_seasonal_demand(df),
        plot_promotion_impact(df),
    ]


def compute_highlights(df: pd.DataFrame) -> dict:
    total_units = int(df["Quantity_Sold"].sum())
    total_revenue = float(df["Total_Sales"].sum())

    brand_revenue = df.groupby("Brand")["Total_Sales"].sum().sort_values(ascending=False)
    model_units = df.groupby("Vehicle_Name")["Quantity_Sold"].sum().sort_values(ascending=False)
    state_revenue = df.groupby("State")["Total_Sales"].sum().sort_values(ascending=False)
    region_revenue = df.groupby("Region")["Total_Sales"].sum().sort_values(ascending=False)
    type_revenue = df.groupby("Vehicle_Type")["Total_Sales"].sum()

    monthly_by_year = df.groupby(["Order_Year", "Order_Month"], as_index=False)["Quantity_Sold"].sum()
    seasonal = monthly_by_year.groupby("Order_Month")["Quantity_Sold"].mean()
    peak_month_num = int(seasonal.idxmax())

    promo = df.groupby("Promotion")["Total_Sales"].mean()
    ev_units = int(df.loc[df["Fuel_Type"].eq("Electric"), "Quantity_Sold"].sum())

    return {
        "rows": len(df),
        "date_min": df["Order_Date"].min().date().isoformat(),
        "date_max": df["Order_Date"].max().date().isoformat(),
        "total_orders": len(df),
        "total_units": total_units,
        "total_revenue": total_revenue,
        "unique_vehicles": df["Vehicle_ID"].nunique(),
        "unique_states": df["State"].nunique(),
        "top_brand": brand_revenue.index[0],
        "top_brand_revenue": brand_revenue.iloc[0],
        "top_model": model_units.index[0],
        "top_model_units": int(model_units.iloc[0]),
        "top_state": state_revenue.index[0],
        "top_state_revenue": state_revenue.iloc[0],
        "top_region": region_revenue.index[0],
        "top_region_revenue": region_revenue.iloc[0],
        "four_wheeler_revenue_share": float(type_revenue.get("Four-Wheeler", 0) / total_revenue * 100),
        "two_wheeler_revenue_share": float(type_revenue.get("Two-Wheeler", 0) / total_revenue * 100),
        "peak_month": calendar.month_name[peak_month_num],
        "promotion_yes_avg_order": float(promo.get("Yes", 0)),
        "promotion_no_avg_order": float(promo.get("No", 0)),
        "electric_unit_share": float(ev_units / total_units * 100),
    }


def inr_crore(value: float) -> str:
    return f"₹{value / CRORE:,.2f} crore"


def inr(value: float) -> str:
    return f"₹{value:,.2f}"


def write_report(figures: list[str], highlights: dict) -> None:
    notes = {
        "monthly_sales_trend.png": {
            "title": "Monthly Vehicle Sales Trend",
            "what": "Shows monthly units sold as bars and monthly revenue as a line across 2021-2025.",
            "why": "Created to identify demand seasonality, growth over time, and months that need inventory or marketing focus.",
            "insight": "This chart helps separate normal monthly variation from long-term growth and highlights festive or slow periods for planning.",
        },
        "yearly_sales.png": {
            "title": "Yearly Vehicle Sales Comparison",
            "what": "Compares total units sold and revenue for each year from 2021 to 2025.",
            "why": "Created to measure annual growth and confirm whether the synthetic market trend is increasing.",
            "insight": "Yearly comparison is useful for target setting, budget planning, and checking whether growth is driven by volume, price, or both.",
        },
        "brand_performance.png": {
            "title": "Brand-wise Performance",
            "what": "Shows the top 10 brands by units sold and by revenue.",
            "why": "Created to compare brand strength across volume and profitability.",
            "insight": f"In this dataset, {highlights['top_brand']} leads revenue among the top brands, so brand-level strategies should focus on both volume leaders and high-value brands.",
        },
        "model_wise_sales.png": {
            "title": "Top Vehicle Models by Units Sold",
            "what": "Ranks the top 10 vehicle models by total units sold.",
            "why": "Created to identify which exact models drive demand.",
            "insight": f"{highlights['top_model']} is the top model by units with {highlights['top_model_units']:,} units, making it a priority for forecasting and stock planning.",
        },
        "vehicle_type_comparison.png": {
            "title": "Two-Wheeler vs Four-Wheeler Comparison",
            "what": "Compares units sold and revenue for two-wheelers and four-wheelers.",
            "why": "Created because the two segments have very different prices and business roles.",
            "insight": f"Two-wheelers contribute {highlights['two_wheeler_revenue_share']:.1f}% of revenue while four-wheelers contribute {highlights['four_wheeler_revenue_share']:.1f}%, so revenue planning should not rely only on unit volume.",
        },
        "state_wise_sales.png": {
            "title": "Top States by Revenue",
            "what": "Shows the top 10 states by revenue.",
            "why": "Created to identify geographic demand concentration.",
            "insight": f"{highlights['top_state']} is the highest-revenue state in this dataset, useful for regional inventory and marketing decisions.",
        },
        "region_revenue.png": {
            "title": "Region-wise Revenue",
            "what": "Aggregates revenue by North, South, East, West, and Central regions.",
            "why": "Created for broader regional comparison beyond individual states.",
            "insight": f"{highlights['top_region']} is the strongest region by revenue, which can guide regional distribution and campaign allocation.",
        },
        "fuel_type_distribution.png": {
            "title": "Fuel Type Distribution",
            "what": "Shows the share of units sold by Petrol, Diesel, CNG, and Electric vehicles.",
            "why": "Created to understand fuel mix and electrification trend.",
            "insight": f"Electric vehicles account for {highlights['electric_unit_share']:.1f}% of units sold in this synthetic dataset, useful for tracking EV adoption.",
        },
        "average_price_by_category.png": {
            "title": "Average Price by Vehicle Category",
            "what": "Shows average unit price across hatchbacks, sedans, SUVs, motorcycles, scooters, and electric categories.",
            "why": "Created to explain why revenue and unit sales can move differently.",
            "insight": "Higher-priced categories can generate more revenue with fewer units, so pricing mix matters as much as demand volume.",
        },
        "seasonal_demand.png": {
            "title": "Seasonal Demand Pattern",
            "what": "Averages units sold for each calendar month across all years.",
            "why": "Created to remove year-to-year growth and isolate seasonality.",
            "insight": f"{highlights['peak_month']} is the peak month on average in this dataset, suggesting inventory and promotion planning should prepare for that period.",
        },
        "promotion_impact.png": {
            "title": "Promotion Impact",
            "what": "Compares average order value and average discount for orders with and without promotion.",
            "why": "Created to understand whether promotions change customer spending behavior.",
            "insight": f"Promoted orders have average order value {inr(highlights['promotion_yes_avg_order'])} versus {inr(highlights['promotion_no_avg_order'])} for non-promoted orders in this dataset.",
        },
    }

    lines = [
        "# Exploratory Data Analysis Report",
        "",
        "## Dataset Summary",
        "",
        f"- Rows/orders: {highlights['rows']:,}",
        f"- Date range: {highlights['date_min']} to {highlights['date_max']}",
        f"- Total units sold: {highlights['total_units']:,}",
        f"- Total revenue: {inr_crore(highlights['total_revenue'])}",
        f"- Unique vehicles sold: {highlights['unique_vehicles']}",
        f"- States covered: {highlights['unique_states']}",
        "",
        "## Key Highlights",
        "",
        f"- Top brand by revenue: {highlights['top_brand']} ({inr_crore(highlights['top_brand_revenue'])})",
        f"- Top model by units: {highlights['top_model']} ({highlights['top_model_units']:,} units)",
        f"- Top state by revenue: {highlights['top_state']} ({inr_crore(highlights['top_state_revenue'])})",
        f"- Top region by revenue: {highlights['top_region']} ({inr_crore(highlights['top_region_revenue'])})",
        f"- Peak average month: {highlights['peak_month']}",
        f"- Electric unit share: {highlights['electric_unit_share']:.2f}%",
        "",
        "## Charts",
        "",
    ]

    for filename in figures:
        note = notes.get(filename)
        if not note:
            continue
        lines.extend(
            [
                f"### {note['title']}",
                "",
                f"- File: `outputs/figures/{filename}`",
                f"- What it shows: {note['what']}",
                f"- Why it was created: {note['why']}",
                f"- Business insight: {note['insight']}",
                "",
            ]
        )

    lines.extend(
        [
            "## Notes",
            "",
            "This is synthetic data created for learning. The insights are valid for this dataset, but they should not be presented as real Indian automotive market facts.",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    df = load_clean_data()
    figures = generate_figures(df)
    highlights = compute_highlights(df)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_report(figures, highlights)

    print(f"Rows analyzed: {len(df)}")
    print(f"Figures saved: {len(figures)}")
    for filename in figures:
        print(f"- outputs/figures/{filename}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()

"""Build a simulated inventory snapshot and demand-based reorder analytics."""

import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import mysql.connector
import numpy as np
import pandas as pd
import seaborn as sns
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "processed" / "vehicle_sales_cleaned_25000.csv"
MASTER_PATH = ROOT / "data" / "raw" / "vehicle_master.csv"
SNAPSHOT_PATH = ROOT / "data" / "processed" / "inventory_snapshot_2025_12_31.csv"
REPORT_PATH = ROOT / "outputs" / "reports" / "inventory_report.md"
FIG_DIR = ROOT / "outputs" / "figures"

DEMAND_WINDOW_DAYS = 180
LEAD_TIME_DAYS = 14
REVIEW_PERIOD_DAYS = 30
SERVICE_LEVEL_Z = 1.65
MIN_SAFETY_STOCK_RATIO = 0.10
RANDOM_SEED = 42

load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "vehicle_sales_db"),
}

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.autolayout": True, "axes.titlesize": 14, "axes.labelsize": 11})


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    sales = pd.read_csv(CLEAN_PATH, parse_dates=["Order_Date"])
    master = pd.read_csv(MASTER_PATH)
    return sales, master


def compute_demand_metrics(sales: pd.DataFrame, snapshot_date: pd.Timestamp) -> pd.DataFrame:
    window_start = snapshot_date - pd.Timedelta(days=DEMAND_WINDOW_DAYS)
    daily_index = pd.date_range(window_start, snapshot_date, freq="D")

    combos = sales[["Vehicle_ID", "State"]].drop_duplicates().sort_values(["Vehicle_ID", "State"])
    recent = sales[(sales["Order_Date"] >= window_start) & (sales["Order_Date"] <= snapshot_date)]
    daily_counts = (
        recent.groupby(["Vehicle_ID", "State", "Order_Date"])["Quantity_Sold"]
        .sum()
        .rename("Units")
    )

    daily_map = {}
    for key, group in daily_counts.groupby(level=[0, 1]):
        daily_map[key] = group.droplevel([0, 1]).reindex(daily_index, fill_value=0)

    rows = []
    for combo in combos.itertuples(index=False):
        daily = daily_map.get((combo.Vehicle_ID, combo.State))
        if daily is None:
            daily = pd.Series(0.0, index=daily_index)

        avg_daily_demand = float(daily.mean())
        std_daily_demand = float(daily.std(ddof=0))
        units_window = int(round(float(daily.sum())))

        lead_time_demand = avg_daily_demand * LEAD_TIME_DAYS
        variability_safety = SERVICE_LEVEL_Z * std_daily_demand * math.sqrt(LEAD_TIME_DAYS)
        safety_stock = max(
            math.ceil(variability_safety),
            math.ceil(lead_time_demand * MIN_SAFETY_STOCK_RATIO),
        )
        reorder_point = math.ceil(lead_time_demand + safety_stock)
        order_up_to_level = math.ceil(
            avg_daily_demand * (LEAD_TIME_DAYS + REVIEW_PERIOD_DAYS) + safety_stock
        )

        rows.append(
            {
                "Vehicle_ID": combo.Vehicle_ID,
                "State": combo.State,
                "Units_Sold_Last_180_Days": units_window,
                "Avg_Daily_Demand": round(avg_daily_demand, 4),
                "Std_Daily_Demand": round(std_daily_demand, 4),
                "Lead_Time_Demand": round(lead_time_demand, 2),
                "Safety_Stock": int(safety_stock),
                "Reorder_Point": int(reorder_point),
                "Order_Up_To_Level": int(order_up_to_level),
            }
        )

    return pd.DataFrame(rows)


def assign_simulated_stock(metrics: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)
    stocks = []

    for row in metrics.itertuples(index=False):
        order_up_to = int(row.Order_Up_To_Level)
        if order_up_to <= 0:
            stock = int(rng.integers(0, 6))
        else:
            coverage_random = float(rng.random())
            if coverage_random < 0.10:
                coverage = float(rng.uniform(0.10, 0.50))
            elif coverage_random < 0.40:
                coverage = float(rng.uniform(0.95, 1.25))
            else:
                coverage = float(rng.uniform(1.15, 1.60))
            stock = max(0, int(round(order_up_to * coverage)))
        stocks.append(stock)

    out = metrics.copy()
    out["Stock_Available"] = stocks
    return out


def classify_status(row: pd.Series) -> tuple[str, bool, int]:
    if row["Avg_Daily_Demand"] <= 0:
        return "No Recent Demand", False, 0
    if row["Stock_Available"] <= 0:
        return "Out of Stock", True, int(max(0, row["Order_Up_To_Level"] - row["Stock_Available"]))
    if row["Stock_Available"] <= row["Reorder_Point"]:
        return "Reorder Suggested", True, int(max(0, row["Order_Up_To_Level"] - row["Stock_Available"]))
    if row["Stock_Available"] <= row["Reorder_Point"] * 1.5:
        return "Low Stock", False, 0
    return "Healthy", False, 0


def build_snapshot(sales: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    snapshot_date = sales["Order_Date"].max().normalize()
    state_region = sales[["State", "Region"]].drop_duplicates()

    metrics = compute_demand_metrics(sales, snapshot_date)
    metrics = assign_simulated_stock(metrics)

    status_rows = [classify_status(row) for _, row in metrics.iterrows()]
    metrics["Status"] = [item[0] for item in status_rows]
    metrics["Needs_Reorder"] = [item[1] for item in status_rows]
    metrics["Suggested_Reorder_Qty"] = [item[2] for item in status_rows]
    metrics["Snapshot_Date"] = snapshot_date.date().isoformat()

    snapshot = metrics.merge(master, on="Vehicle_ID", how="left")
    snapshot = snapshot.merge(state_region, on="State", how="left")

    columns = [
        "Snapshot_Date",
        "Vehicle_ID",
        "Vehicle_Name",
        "Vehicle_Type",
        "Vehicle_Category",
        "Brand",
        "Model",
        "Fuel_Type",
        "Region",
        "State",
        "Units_Sold_Last_180_Days",
        "Avg_Daily_Demand",
        "Std_Daily_Demand",
        "Lead_Time_Demand",
        "Safety_Stock",
        "Reorder_Point",
        "Order_Up_To_Level",
        "Stock_Available",
        "Needs_Reorder",
        "Suggested_Reorder_Qty",
        "Status",
    ]
    return snapshot[columns].sort_values(["Status", "Suggested_Reorder_Qty", "Stock_Available"], ascending=[True, False, True])


def plot_inventory(snapshot: pd.DataFrame) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    status_counts = snapshot["Status"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=status_counts.index, y=status_counts.values, ax=ax, color="#4C78A8")
    ax.set_title("Inventory Status Distribution")
    ax.set_xlabel("Status")
    ax.set_ylabel("Vehicle-State Combinations")
    fig.savefig(FIG_DIR / "inventory_status_distribution.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    reorder = snapshot[snapshot["Suggested_Reorder_Qty"] > 0].sort_values("Suggested_Reorder_Qty", ascending=False).head(15)
    if len(reorder):
        fig, ax = plt.subplots(figsize=(11, 6))
        labels = (reorder["Vehicle_Name"] + " | " + reorder["State"]).tolist()[::-1]
        ax.barh(labels, reorder["Suggested_Reorder_Qty"].values[::-1], color="#E45756")
        ax.set_title("Top Suggested Reorder Quantities")
        ax.set_xlabel("Suggested reorder quantity")
        fig.savefig(FIG_DIR / "inventory_reorder_priority.png", dpi=150, bbox_inches="tight")
        plt.close(fig)


def write_report(snapshot: pd.DataFrame) -> None:
    status_counts = snapshot["Status"].value_counts().to_string()
    reorder_items = snapshot[snapshot["Suggested_Reorder_Qty"] > 0].head(10)
    reorder_table = reorder_items[
        ["Vehicle_Name", "State", "Stock_Available", "Reorder_Point", "Safety_Stock", "Suggested_Reorder_Qty", "Status"]
    ].to_string(index=False)

    example = snapshot[snapshot["Suggested_Reorder_Qty"] > 0].iloc[0] if (snapshot["Suggested_Reorder_Qty"] > 0).any() else snapshot.iloc[0]

    lines = [
        "# Inventory Analytics Report",
        "",
        "## Important notice",
        "",
        "This inventory snapshot is **simulated** for learning. It is not real current stock. Historical transaction data alone does not prove actual inventory levels.",
        "",
        "## Assumptions",
        "",
        f"- Snapshot date: {snapshot['Snapshot_Date'].iloc[0]}",
        f"- Demand window: last {DEMAND_WINDOW_DAYS} days of transaction data",
        f"- Lead time: {LEAD_TIME_DAYS} days",
        f"- Review period: {REVIEW_PERIOD_DAYS} days",
        f"- Service-level z-value: {SERVICE_LEVEL_Z}",
        f"- Minimum safety stock: {MIN_SAFETY_STOCK_RATIO:.0%} of lead-time demand",
        "",
        "## Formulas",
        "",
        "```text",
        "Avg Daily Demand = Units sold in last 180 days / 180",
        "Lead Time Demand = Avg Daily Demand × Lead Time Days",
        "Safety Stock = max(z × Std Daily Demand × sqrt(Lead Time), 10% × Lead Time Demand)",
        "Reorder Point = Lead Time Demand + Safety Stock",
        "Order Up To Level = Avg Daily Demand × (Lead Time + Review Period) + Safety Stock",
        "Suggested Reorder Qty = max(0, Order Up To Level - Stock Available) for reorder items",
        "```",
        "",
        "## Example calculation",
        "",
        f"- Vehicle: {example['Vehicle_Name']} in {example['State']}",
        f"- Avg daily demand: {example['Avg_Daily_Demand']}",
        f"- Lead time demand: {example['Lead_Time_Demand']}",
        f"- Safety stock: {example['Safety_Stock']}",
        f"- Reorder point: {example['Reorder_Point']}",
        f"- Current simulated stock: {example['Stock_Available']}",
        f"- Suggested reorder qty: {example['Suggested_Reorder_Qty']}",
        f"- Status: {example['Status']}",
        "",
        "## Status summary",
        "",
        "```text",
        status_counts,
        "```",
        "",
        "## Top reorder suggestions",
        "",
        "```text",
        reorder_table,
        "```",
        "",
        "## Outputs",
        "",
        f"- Snapshot CSV: `data/processed/inventory_snapshot_2025_12_31.csv`",
        f"- Report: `outputs/reports/inventory_report.md`",
        "- Charts: `outputs/figures/inventory_status_distribution.png`, `outputs/figures/inventory_reorder_priority.png`",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def import_inventory_to_mysql(snapshot: pd.DataFrame) -> None:
    connection = mysql.connector.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT state_id, state_name FROM states")
            state_map = {state_name: state_id for state_id, state_name in cursor.fetchall()}

        rows = []
        for row in snapshot.itertuples(index=False):
            rows.append(
                (
                    row.Vehicle_ID,
                    state_map[row.State],
                    row.Snapshot_Date,
                    int(row.Stock_Available),
                    int(row.Reorder_Point),
                    int(row.Safety_Stock),
                    int(row.Suggested_Reorder_Qty),
                    row.Status,
                )
            )

        sql = """
        REPLACE INTO inventory (
            vehicle_id,
            state_id,
            snapshot_date,
            stock_available,
            reorder_point,
            safety_stock,
            suggested_reorder_qty,
            status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        with connection.cursor() as cursor:
            cursor.executemany(sql, rows)
        connection.commit()

        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM inventory")
            db_count = cursor.fetchone()[0]
        print(f"Imported inventory rows: {len(rows)}")
        print(f"Database inventory count: {db_count}")
        if db_count != len(rows):
            raise RuntimeError(f"Inventory count mismatch: csv={len(rows)}, db={db_count}")
    finally:
        connection.close()


def main() -> None:
    sales, master = load_data()
    snapshot = build_snapshot(sales, master)
    snapshot.to_csv(SNAPSHOT_PATH, index=False)

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    plot_inventory(snapshot)
    write_report(snapshot)
    import_inventory_to_mysql(snapshot)

    print(f"Snapshot rows: {len(snapshot)}")
    print(f"Snapshot date: {snapshot['Snapshot_Date'].iloc[0]}")
    print("\nStatus counts:")
    print(snapshot["Status"].value_counts().to_string())
    print(f"\nSaved snapshot: {SNAPSHOT_PATH}")
    print(f"Saved report: {REPORT_PATH}")


if __name__ == "__main__":
    main()

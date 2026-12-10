"""Validate the complete Vehicle Sales Analytics project artifacts."""

import json
from pathlib import Path

import joblib
import mysql.connector
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
DATA_PROCESSED = ROOT / "data" / "processed"
OUTPUTS_FIGURES = ROOT / "outputs" / "figures"
OUTPUTS_REPORTS = ROOT / "outputs" / "reports"

EXPECTED_FILES = [
    "data/raw/vehicle_master.csv",
    "data/raw/vehicle_sales_raw_25000.csv",
    "data/sample/vehicle_sales_sample_1000.csv",
    "data/processed/vehicle_sales_cleaned_25000.csv",
    "data/processed/monthly_demand_overall.csv",
    "data/processed/inventory_snapshot_2025_12_31.csv",
    "data/processed/cleaning_report.md",
    "database/database_schema.sql",
    "database/create_tables.sql",
    "database/sales_analysis.sql",
    "notebooks/01_data_understanding.ipynb",
    "notebooks/02_data_cleaning.ipynb",
    "notebooks/03_exploratory_data_analysis.ipynb",
    "notebooks/04_sales_analysis.ipynb",
    "notebooks/05_demand_forecasting.ipynb",
    "src/data_generation.py",
    "src/data_cleaning.py",
    "src/data_analysis.py",
    "src/forecasting.py",
    "src/inventory_analysis.py",
    "src/database_setup.py",
    "src/sql_analysis.py",
    "models/demand_forecast_overall.joblib",
    "models/forecast_metadata.json",
    "outputs/reports/eda_report.md",
    "outputs/reports/sql_analysis_summary.md",
    "outputs/reports/forecast_evaluation.csv",
    "outputs/reports/overall_forecast_future.csv",
    "outputs/reports/model_forecast_metrics.csv",
    "outputs/reports/model_forecast_future.csv",
    "outputs/reports/inventory_report.md",
    "app/main.py",
    "app/common.py",
    "app/dashboard.py",
    "app/sales_page.py",
    "app/vehicle_page.py",
    "app/forecast_page.py",
    "app/inventory_page.py",
    "app/insights_page.py",
    "requirements.txt",
    ".gitignore",
    ".env.example",
]

EXPECTED_FIGURES = [
    "monthly_sales_trend.png",
    "yearly_sales.png",
    "brand_performance.png",
    "model_wise_sales.png",
    "vehicle_type_comparison.png",
    "state_wise_sales.png",
    "region_revenue.png",
    "fuel_type_distribution.png",
    "average_price_by_category.png",
    "seasonal_demand.png",
    "promotion_impact.png",
    "forecast_test_actual_vs_predicted.png",
    "forecast_future_6m.png",
    "inventory_status_distribution.png",
    "inventory_reorder_priority.png",
]

NOTEBOOKS = [
    "01_data_understanding.ipynb",
    "02_data_cleaning.ipynb",
    "03_exploratory_data_analysis.ipynb",
    "04_sales_analysis.ipynb",
    "05_demand_forecasting.ipynb",
]

checks = []


def add_check(name: str, passed: bool, details: str = "") -> None:
    checks.append({"name": name, "status": "PASS" if passed else "FAIL", "details": details})


def check_required_files() -> None:
    missing = [rel for rel in EXPECTED_FILES if not (ROOT / rel).exists()]
    add_check("Required project files exist", not missing, f"missing={missing}" if missing else f"{len(EXPECTED_FILES)} files found")

    missing_figures = [name for name in EXPECTED_FIGURES if not (OUTPUTS_FIGURES / name).exists()]
    add_check("Expected figures exist", not missing_figures, f"missing={missing_figures}" if missing_figures else f"{len(EXPECTED_FIGURES)} figures found")

    missing_reports = []
    for name in [
        "eda_report.md",
        "sql_analysis_summary.md",
        "forecast_evaluation.csv",
        "overall_forecast_future.csv",
        "model_forecast_metrics.csv",
        "model_forecast_future.csv",
        "inventory_report.md",
    ]:
        if not (OUTPUTS_REPORTS / name).exists():
            missing_reports.append(name)
    add_check("Expected reports exist", not missing_reports, f"missing={missing_reports}" if missing_reports else "all reports found")


def check_notebooks() -> None:
    invalid = []
    empty = []
    for name in NOTEBOOKS:
        path = ROOT / "notebooks" / name
        try:
            notebook = json.loads(path.read_text(encoding="utf-8"))
            cells = notebook.get("cells", [])
            if not cells:
                empty.append(name)
        except Exception as exc:  # noqa: BLE001
            invalid.append(f"{name}: {exc}")
    passed = not invalid and not empty
    add_check("Notebooks are valid and non-empty", passed, f"invalid={invalid}; empty={empty}" if not passed else f"{len(NOTEBOOKS)} notebooks valid")


def check_cleaned_data() -> None:
    path = DATA_PROCESSED / "vehicle_sales_cleaned_25000.csv"
    if not path.exists():
        add_check("Cleaned dataset validation", False, "cleaned dataset missing")
        return

    df = pd.read_csv(path, parse_dates=["Order_Date"])
    checks_local = [
        ("row count is 25000", len(df) == 25000, str(len(df))),
        ("column count is 27", df.shape[1] == 27, str(df.shape[1])),
        ("no missing values", int(df.isna().sum().sum()) == 0, str(int(df.isna().sum().sum()))),
        ("unique Order_ID count is 25000", df["Order_ID"].nunique() == 25000, str(df["Order_ID"].nunique())),
        (
            "date range is 2021-2025",
            df["Order_Date"].min() >= pd.Timestamp("2021-01-01") and df["Order_Date"].max() <= pd.Timestamp("2025-12-31"),
            f"{df['Order_Date'].min().date()} to {df['Order_Date'].max().date()}",
        ),
        ("revenue formula consistent", bool(((df["Quantity_Sold"] * df["Unit_Price"] * (1 - df["Discount"] / 100) - df["Total_Sales"]).abs() < 0.01).all()), "max diff < 0.01"),
    ]
    passed = all(item[1] for item in checks_local)
    details = "; ".join(f"{name}: {detail}" for name, _, detail in checks_local)
    add_check("Cleaned dataset validation", passed, details)


def check_monthly_and_inventory_files() -> None:
    monthly_path = DATA_PROCESSED / "monthly_demand_overall.csv"
    inventory_path = DATA_PROCESSED / "inventory_snapshot_2025_12_31.csv"

    monthly_ok = False
    monthly_details = "missing"
    if monthly_path.exists():
        monthly = pd.read_csv(monthly_path)
        monthly_ok = len(monthly) == 60 and {"Period", "Units_Sold"}.issubset(monthly.columns)
        monthly_details = f"rows={len(monthly)}"

    inventory_ok = False
    inventory_details = "missing"
    if inventory_path.exists():
        inventory = pd.read_csv(inventory_path)
        inventory_ok = len(inventory) == 975 and {"Status", "Suggested_Reorder_Qty"}.issubset(inventory.columns)
        inventory_details = f"rows={len(inventory)}; statuses={inventory['Status'].nunique()}"

    add_check("Monthly demand and inventory files valid", monthly_ok and inventory_ok, f"monthly: {monthly_details}; inventory: {inventory_details}")


def check_database() -> None:
    load_dotenv(ROOT / ".env")
    config = {
        "host": __import__("os").getenv("DB_HOST", "127.0.0.1"),
        "port": int(__import__("os").getenv("DB_PORT", "3306")),
        "user": __import__("os").getenv("DB_USER", "root"),
        "password": __import__("os").getenv("DB_PASSWORD", ""),
        "database": __import__("os").getenv("DB_NAME", "vehicle_sales_db"),
    }
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        counts = {}
        for table in ["states", "vehicles", "sales_transactions", "inventory"]:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(Total_Sales), 0) FROM sales_transactions")
        db_revenue = float(cursor.fetchone()[0])
        cursor.execute("SELECT COALESCE(SUM(Stock_Available), 0) FROM inventory")
        db_stock = int(cursor.fetchone()[0])
        cursor.close()
        conn.close()

        expected = {"states": 15, "vehicles": 65, "sales_transactions": 25000, "inventory": 975}
        counts_ok = all(counts.get(table) == value for table, value in expected.items())
        add_check(
            "MySQL table counts",
            counts_ok,
            f"counts={counts}; expected={expected}",
        )
        add_check("Database revenue matches cleaned CSV", abs(db_revenue - 16071186587.0) < 1.0, f"db_revenue={db_revenue:,.2f}")
        add_check("Database inventory stock matches snapshot", db_stock == 3714, f"db_stock={db_stock}")
    except Exception as exc:  # noqa: BLE001
        add_check("MySQL connectivity and counts", False, str(exc))
        add_check("Database revenue matches cleaned CSV", False, "database unavailable")
        add_check("Database inventory stock matches snapshot", False, "database unavailable")


def check_model_artifacts() -> None:
    model_path = ROOT / "models" / "demand_forecast_overall.joblib"
    metadata_path = ROOT / "models" / "forecast_metadata.json"
    future_path = OUTPUTS_REPORTS / "overall_forecast_future.csv"

    try:
        bundle = joblib.load(model_path)
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        future = pd.read_csv(future_path)
        model_ok = isinstance(bundle, dict) and "model" in bundle and "feature_columns" in bundle
        metadata_ok = metadata.get("best_model") in {"LinearRegression", "Linear Regression"} and metadata.get("forecast_months") == 6
        future_ok = len(future) == 6 and {"Period", "Predicted_Units", "Model"}.issubset(future.columns)
        add_check("Model bundle loads correctly", model_ok, f"model_name={bundle.get('model_name') if isinstance(bundle, dict) else 'unknown'}")
        add_check("Forecast metadata is consistent", metadata_ok, f"best_model={metadata.get('best_model')}")
        add_check("Overall future forecast has 6 rows", future_ok, f"rows={len(future)}")
    except Exception as exc:  # noqa: BLE001
        add_check("Model artifacts validation", False, str(exc))
        add_check("Forecast metadata is consistent", False, "model load failed")
        add_check("Overall future forecast has 6 rows", False, "model load failed")


def write_report() -> Path:
    report_path = OUTPUTS_REPORTS / "project_validation.md"
    passed = sum(1 for check in checks if check["status"] == "PASS")
    failed = sum(1 for check in checks if check["status"] == "FAIL")

    lines = [
        "# Project Validation Report",
        "",
        f"Total checks: {len(checks)}",
        f"Passed: {passed}",
        f"Failed: {failed}",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
    ]
    for check in checks:
        lines.append(f"| {check['name']} | {check['status']} | {check['details']} |")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def main() -> None:
    check_required_files()
    check_notebooks()
    check_cleaned_data()
    check_monthly_and_inventory_files()
    check_database()
    check_model_artifacts()

    report_path = write_report()
    passed = sum(1 for check in checks if check["status"] == "PASS")
    failed = sum(1 for check in checks if check["status"] == "FAIL")

    print(f"Validation complete: {passed} passed, {failed} failed")
    print(f"Report saved to: {report_path}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

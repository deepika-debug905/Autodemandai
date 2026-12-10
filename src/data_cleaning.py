"""Validate, clean, and enrich the raw vehicle sales transaction data."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "vehicle_sales_raw_25000.csv"
MASTER_PATH = ROOT / "data" / "raw" / "vehicle_master.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
CLEAN_PATH = PROCESSED_DIR / "vehicle_sales_cleaned_25000.csv"
REPORT_PATH = PROCESSED_DIR / "cleaning_report.md"

ORIGINAL_COLUMNS = [
    "Order_ID",
    "Order_Date",
    "Vehicle_ID",
    "Vehicle_Name",
    "Vehicle_Type",
    "Vehicle_Category",
    "Brand",
    "Model",
    "Fuel_Type",
    "Region",
    "State",
    "Quantity_Sold",
    "Unit_Price",
    "Discount",
    "Total_Sales",
    "Stock_Available",
    "Promotion",
]

DERIVED_COLUMNS = [
    "Order_Year",
    "Order_Month",
    "Order_Month_Name",
    "Order_Quarter",
    "Order_Day",
    "Order_Weekday",
    "Order_Weekday_Name",
    "Order_Month_Key",
    "Is_Electric",
    "Is_Promotion",
]

STATE_REGION = {
    "Delhi": "North",
    "Haryana": "North",
    "Uttar Pradesh": "North",
    "Rajasthan": "West",
    "Maharashtra": "West",
    "Gujarat": "West",
    "Karnataka": "South",
    "Tamil Nadu": "South",
    "Telangana": "South",
    "Andhra Pradesh": "South",
    "Kerala": "South",
    "West Bengal": "East",
    "Bihar": "East",
    "Odisha": "East",
    "Madhya Pradesh": "Central",
}

VALID_FUEL_TYPES = {"Petrol", "Diesel", "CNG", "Electric"}
VALID_VEHICLE_TYPES = {"Two-Wheeler", "Four-Wheeler"}
VALID_PROMOTIONS = {"Yes", "No"}


def load_raw_data() -> pd.DataFrame:
    return pd.read_csv(RAW_PATH, parse_dates=["Order_Date"])


def missing_values_report(df: pd.DataFrame) -> pd.DataFrame:
    report = df.isna().sum().rename("Missing_Count").to_frame()
    report["Missing_Percent"] = (report["Missing_Count"] / len(df) * 100).round(4)
    return report.reset_index().rename(columns={"index": "Column"})


def duplicate_report(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"Check": "Exact duplicate rows", "Count": int(df.duplicated().sum())},
            {"Check": "Duplicate Order_ID", "Count": int(df["Order_ID"].duplicated().sum())},
        ]
    )


def invalid_value_report(df: pd.DataFrame) -> pd.DataFrame:
    expected_revenue = (
        df["Quantity_Sold"] * df["Unit_Price"] * (1 - df["Discount"] / 100)
    ).round(2)

    checks = {
        "Quantity_Sold <= 0": int((df["Quantity_Sold"] <= 0).sum()),
        "Unit_Price <= 0": int((df["Unit_Price"] <= 0).sum()),
        "Discount outside 0-100": int(((df["Discount"] < 0) | (df["Discount"] > 100)).sum()),
        "Total_Sales < 0": int((df["Total_Sales"] < 0).sum()),
        "Stock_Available < 0": int((df["Stock_Available"] < 0).sum()),
        "Order_Date outside 2021-2025": int(
            ((df["Order_Date"] < pd.Timestamp("2021-01-01")) | (df["Order_Date"] > pd.Timestamp("2025-12-31"))).sum()
        ),
        "Promotion invalid": int((~df["Promotion"].isin(VALID_PROMOTIONS)).sum()),
        "Vehicle_Type invalid": int((~df["Vehicle_Type"].isin(VALID_VEHICLE_TYPES)).sum()),
        "Fuel_Type invalid": int((~df["Fuel_Type"].isin(VALID_FUEL_TYPES)).sum()),
        "Region invalid": int((~df["Region"].isin(set(STATE_REGION.values()))).sum()),
        "State invalid": int((~df["State"].isin(STATE_REGION)).sum()),
        "State-Region mismatch": int((df["Region"] != df["State"].map(STATE_REGION)).sum()),
        "Revenue formula mismatch": int(((df["Total_Sales"] - expected_revenue).abs() > 0.01).sum()),
    }
    return pd.DataFrame([{"Check": key, "Invalid_Rows": value} for key, value in checks.items()])


def vehicle_consistency_report(df: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    master_keys = master[["Vehicle_ID"]].drop_duplicates()
    merged_keys = master_keys.merge(
        df[["Vehicle_ID"]].drop_duplicates(), on="Vehicle_ID", how="left", indicator=True
    )
    missing_in_master = int((merged_keys["_merge"] == "left_only").sum())

    attribute_columns = [
        "Vehicle_Name",
        "Vehicle_Type",
        "Vehicle_Category",
        "Brand",
        "Model",
        "Fuel_Type",
    ]
    txn_attrs = df[["Vehicle_ID"] + attribute_columns].drop_duplicates("Vehicle_ID")
    comparison = txn_attrs.merge(
        master[["Vehicle_ID"] + attribute_columns],
        on="Vehicle_ID",
        suffixes=("_txn", "_master"),
        how="inner",
    )
    mismatch_counts = {
        column: int((comparison[f"{column}_txn"] != comparison[f"{column}_master"]).sum())
        for column in attribute_columns
    }

    rows = [{"Check": "Vehicle_ID missing in master", "Count": missing_in_master}]
    rows.extend({"Check": f"{column} mismatch", "Count": count} for column, count in mismatch_counts.items())
    return pd.DataFrame(rows)


def outlier_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    def add_scope(column: str, data: pd.Series, scope: str) -> None:
        q1 = data.quantile(0.25)
        q3 = data.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = int(((data < lower) | (data > upper)).sum())
        rows.append(
            {
                "Column": column,
                "Scope": scope,
                "Q1": round(float(q1), 2),
                "Q3": round(float(q3), 2),
                "IQR": round(float(iqr), 2),
                "Lower_Bound": round(float(lower), 2),
                "Upper_Bound": round(float(upper), 2),
                "Outlier_Rows": outliers,
            }
        )

    for column in ["Quantity_Sold", "Discount", "Stock_Available"]:
        add_scope(column, df[column], "Overall")

    for column in ["Unit_Price", "Total_Sales"]:
        for vehicle_type, subset in df.groupby("Vehicle_Type"):
            add_scope(column, subset[column], vehicle_type)

    return pd.DataFrame(rows)


def clean_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    actions = {"rows_before": len(df)}

    rows_before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    actions["exact_duplicate_rows_removed"] = rows_before - len(df)

    rows_before = len(df)
    df = df.drop_duplicates(subset=["Order_ID"], keep="first").reset_index(drop=True)
    actions["duplicate_order_id_rows_removed"] = rows_before - len(df)

    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")

    numeric_int_columns = ["Quantity_Sold", "Unit_Price", "Stock_Available"]
    for column in numeric_int_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")
    df["Total_Sales"] = pd.to_numeric(df["Total_Sales"], errors="coerce")

    critical_mask = (
        df["Order_Date"].isna()
        | (df["Quantity_Sold"] <= 0)
        | (df["Unit_Price"] <= 0)
        | (df["Total_Sales"] < 0)
        | (df["Stock_Available"] < 0)
        | (df["Discount"] < 0)
        | (df["Discount"] > 100)
    )
    actions["critical_invalid_rows_removed"] = int(critical_mask.sum())
    df = df.loc[~critical_mask].copy()

    df["Quantity_Sold"] = df["Quantity_Sold"].astype(int)
    df["Unit_Price"] = df["Unit_Price"].astype(int)
    df["Stock_Available"] = df["Stock_Available"].astype(int)
    df["Discount"] = df["Discount"].astype(float)
    df["Total_Sales"] = (
        df["Quantity_Sold"] * df["Unit_Price"] * (1 - df["Discount"] / 100)
    ).round(2)

    df["Order_Year"] = df["Order_Date"].dt.year.astype(int)
    df["Order_Month"] = df["Order_Date"].dt.month.astype(int)
    df["Order_Month_Name"] = df["Order_Date"].dt.month_name()
    df["Order_Quarter"] = df["Order_Date"].dt.quarter.astype(int)
    df["Order_Day"] = df["Order_Date"].dt.day.astype(int)
    df["Order_Weekday"] = df["Order_Date"].dt.day_of_week.astype(int)
    df["Order_Weekday_Name"] = df["Order_Date"].dt.day_name()
    df["Order_Month_Key"] = df["Order_Date"].dt.strftime("%Y-%m")
    df["Is_Electric"] = df["Fuel_Type"].eq("Electric")
    df["Is_Promotion"] = df["Promotion"].eq("Yes")

    actions["rows_after"] = len(df)
    return df[ORIGINAL_COLUMNS + DERIVED_COLUMNS], actions


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    return "```text\n" + df.to_string(index=False) + "\n```"


def write_report(
    missing: pd.DataFrame,
    duplicates: pd.DataFrame,
    invalid: pd.DataFrame,
    consistency: pd.DataFrame,
    outliers: pd.DataFrame,
    actions: dict,
    rows_before: int,
    rows_after: int,
) -> None:
    lines = [
        "# Vehicle Sales Data Cleaning Report",
        "",
        "## Input",
        "",
        f"- Raw file: `{RAW_PATH.relative_to(ROOT)}`",
        f"- Vehicle master file: `{MASTER_PATH.relative_to(ROOT)}`",
        f"- Rows before cleaning: {rows_before}",
        f"- Rows after cleaning: {rows_after}",
        "",
        "## Missing Values",
        "",
        dataframe_to_markdown(missing),
        "",
        "## Duplicate Records",
        "",
        dataframe_to_markdown(duplicates),
        "",
        "## Invalid Value Checks",
        "",
        dataframe_to_markdown(invalid),
        "",
        "## Vehicle Master Consistency",
        "",
        dataframe_to_markdown(consistency),
        "",
        "## Outlier Investigation",
        "",
        "Outliers were investigated using the IQR method. They were not automatically removed because high-value vehicle transactions can be legitimate.",
        "",
        dataframe_to_markdown(outliers),
        "",
        "## Cleaning Actions",
        "",
        f"- Exact duplicate rows removed: {actions['exact_duplicate_rows_removed']}",
        f"- Duplicate Order_ID rows removed: {actions['duplicate_order_id_rows_removed']}",
        f"- Critical invalid rows removed: {actions['critical_invalid_rows_removed']}",
        "- Parsed `Order_Date` as datetime.",
        "- Converted numeric columns to numeric data types.",
        "- Recomputed `Total_Sales` from `Quantity_Sold`, `Unit_Price`, and `Discount`.",
        f"- Added derived columns: {', '.join(DERIVED_COLUMNS)}.",
        "",
        "## Output",
        "",
        f"- Cleaned file: `{CLEAN_PATH.relative_to(ROOT)}`",
        f"- Report file: `{REPORT_PATH.relative_to(ROOT)}`",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = load_raw_data()
    master = pd.read_csv(MASTER_PATH)

    rows_before = len(df)
    missing = missing_values_report(df)
    duplicates = duplicate_report(df)
    invalid = invalid_value_report(df)
    consistency = vehicle_consistency_report(df, master)
    outliers = outlier_report(df)

    cleaned, actions = clean_transactions(df)
    cleaned.to_csv(CLEAN_PATH, index=False)
    write_report(missing, duplicates, invalid, consistency, outliers, actions, rows_before, len(cleaned))

    print(f"Rows before: {rows_before}")
    print(f"Rows after: {len(cleaned)}")
    print(f"Columns after: {len(cleaned.columns)}")
    print(f"Missing values after: {int(cleaned.isna().sum().sum())}")
    print(f"Saved cleaned data: {CLEAN_PATH}")
    print(f"Saved report: {REPORT_PATH}")
    print("\nDerived columns:")
    print(cleaned[DERIVED_COLUMNS].head().to_string(index=False))


if __name__ == "__main__":
    main()

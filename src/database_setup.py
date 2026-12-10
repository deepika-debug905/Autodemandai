"""Create the MySQL schema and import the cleaned vehicle sales data."""

import os
from pathlib import Path

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "processed" / "vehicle_sales_cleaned_25000.csv"
MASTER_PATH = ROOT / "data" / "raw" / "vehicle_master.csv"
SCHEMA_PATH = ROOT / "database" / "database_schema.sql"

ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
}

VEHICLE_COLUMNS = [
    "Vehicle_ID",
    "Vehicle_Name",
    "Vehicle_Type",
    "Vehicle_Category",
    "Brand",
    "Model",
    "Fuel_Type",
    "Base_Price_INR",
]

SALES_INSERT_SQL = """
REPLACE INTO sales_transactions (
    transaction_id,
    order_date,
    vehicle_id,
    state_id,
    quantity_sold,
    unit_price,
    discount_percent,
    total_sales,
    stock_available,
    promotion_flag
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


def get_connection() -> mysql.connector.MySQLConnection:
    if not ENV_PATH.exists():
        print("Warning: .env file not found. Using default/empty DB_PASSWORD.")
        print("Create .env from .env.example if authentication fails.")
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print("MySQL connection failed.")
        print("Check DB_HOST, DB_PORT, DB_USER, and DB_PASSWORD in .env")
        print(f"Error: {err}")
        raise


def execute_sql_file(connection: mysql.connector.MySQLConnection, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    sql = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]

    with connection.cursor() as cursor:
        for statement in statements:
            cursor.execute(statement)
    connection.commit()
    print(f"Executed SQL file: {path.relative_to(ROOT)}")


def import_states(connection: mysql.connector.MySQLConnection, sales: pd.DataFrame) -> dict:
    states = sales[["State", "Region"]].drop_duplicates().sort_values("State")
    rows = [(row.State, row.Region) for row in states.itertuples(index=False)]

    with connection.cursor() as cursor:
        cursor.executemany(
            "INSERT IGNORE INTO states (state_name, region) VALUES (%s, %s)", rows
        )
    connection.commit()

    with connection.cursor() as cursor:
        cursor.execute("SELECT state_id, state_name FROM states")
        state_map = {state_name: state_id for state_id, state_name in cursor.fetchall()}

    print(f"Imported states: {len(state_map)}")
    return state_map


def import_vehicles(connection: mysql.connector.MySQLConnection, master: pd.DataFrame) -> int:
    rows = [tuple(getattr(row, column) for column in VEHICLE_COLUMNS) for row in master.itertuples(index=False)]
    placeholders = ", ".join(["%s"] * len(VEHICLE_COLUMNS))
    sql = f"INSERT IGNORE INTO vehicles ({', '.join(VEHICLE_COLUMNS)}) VALUES ({placeholders})"

    with connection.cursor() as cursor:
        cursor.executemany(sql, rows)
    connection.commit()
    print(f"Imported vehicles: {len(rows)}")
    return len(rows)


def import_sales(
    connection: mysql.connector.MySQLConnection,
    sales: pd.DataFrame,
    state_map: dict,
) -> int:
    rows = []
    for row in sales.itertuples(index=False):
        order_date = row.Order_Date
        if hasattr(order_date, "strftime"):
            order_date = order_date.strftime("%Y-%m-%d")
        rows.append(
            (
                row.Order_ID,
                order_date,
                row.Vehicle_ID,
                state_map[row.State],
                int(row.Quantity_Sold),
                float(row.Unit_Price),
                float(row.Discount),
                float(row.Total_Sales),
                int(row.Stock_Available),
                row.Promotion,
            )
        )

    batch_size = 1000
    with connection.cursor() as cursor:
        for start in range(0, len(rows), batch_size):
            cursor.executemany(SALES_INSERT_SQL, rows[start : start + batch_size])
            connection.commit()

    print(f"Imported sales transactions: {len(rows)}")
    return len(rows)


def main() -> None:
    if not CLEAN_PATH.exists():
        raise FileNotFoundError(f"Cleaned data not found: {CLEAN_PATH}")
    if not MASTER_PATH.exists():
        raise FileNotFoundError(f"Vehicle master not found: {MASTER_PATH}")
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

    sales = pd.read_csv(CLEAN_PATH, parse_dates=["Order_Date"])
    master = pd.read_csv(MASTER_PATH)

    connection = get_connection()
    try:
        execute_sql_file(connection, SCHEMA_PATH)
        state_map = import_states(connection, sales)
        import_vehicles(connection, master)
        imported_sales = import_sales(connection, sales, state_map)

        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM sales_transactions")
            db_sales_count = cursor.fetchone()[0]

        print("\nValidation counts:")
        for table in ["states", "vehicles", "sales_transactions", "inventory"]:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                print(f"{table}: {cursor.fetchone()[0]}")

        if db_sales_count != imported_sales:
            raise RuntimeError(
                f"Sales count mismatch: imported={imported_sales}, database={db_sales_count}"
            )
        print("Sales transaction count validated successfully.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()

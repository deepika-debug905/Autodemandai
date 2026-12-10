"""Execute the SQL business analysis queries and save the results."""

import os
import re
from pathlib import Path

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "database" / "sales_analysis.sql"
OUT_DIR = ROOT / "outputs" / "reports" / "sql"
SUMMARY_PATH = ROOT / "outputs" / "reports" / "sql_analysis_summary.md"

load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "vehicle_sales_db"),
}


def get_connection() -> mysql.connector.MySQLConnection:
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print("MySQL connection failed. Check .env credentials.")
        print(f"Error: {err}")
        raise


def extract_query_name(statement: str, fallback: str) -> str:
    match = re.search(r"QUERY_NAME:\s*([A-Za-z0-9_]+)", statement)
    return match.group(1) if match else fallback


def run_queries() -> list[dict]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sql_text = SQL_PATH.read_text(encoding="utf-8")
    statements = [part.strip() for part in sql_text.split(";") if part.strip()]

    results = []
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            for index, statement in enumerate(statements, start=1):
                upper_statement = statement.upper()
                if "USE VEHICLE_SALES_DB" in upper_statement and "SELECT" not in upper_statement:
                    continue

                query_name = extract_query_name(statement, f"query_{index:02d}")
                cursor.execute(statement)
                columns = [description[0] for description in cursor.description]
                rows = cursor.fetchall()
                result_df = pd.DataFrame(rows, columns=columns)

                output_path = OUT_DIR / f"{query_name}.csv"
                result_df.to_csv(output_path, index=False)

                results.append(
                    {
                        "query_name": query_name,
                        "rows": len(result_df),
                        "columns": len(columns),
                        "output_file": str(output_path.relative_to(ROOT)),
                    }
                )
                print(f"{query_name}: {len(result_df)} rows -> {output_path.name}")
    finally:
        connection.close()

    return results


def write_summary(results: list[dict]) -> None:
    lines = [
        "# SQL Analysis Summary",
        "",
        "| Query | Rows | Columns | Output |",
        "|---|---:|---:|---|",
    ]
    for result in results:
        lines.append(
            f"| {result['query_name']} | {result['rows']} | {result['columns']} | `{result['output_file']}` |"
        )
    lines.extend(
        [
            "",
            "Each query is documented inside `database/sales_analysis.sql`.",
            "CSV outputs are saved under `outputs/reports/sql/`.",
        ]
    )
    SUMMARY_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved summary: {SUMMARY_PATH}")


def print_key_results() -> None:
    key_files = [
        "total_sales_summary.csv",
        "vehicle_type_comparison.csv",
        "yearly_sales_growth.csv",
        "top_models_by_quantity.csv",
    ]
    for file_name in key_files:
        path = OUT_DIR / file_name
        if path.exists():
            print(f"\n--- {file_name} ---")
            print(pd.read_csv(path).head(10).to_string(index=False))


def main() -> None:
    results = run_queries()
    write_summary(results)
    print_key_results()


if __name__ == "__main__":
    main()

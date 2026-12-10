"""Streamlit entry point for Vehicle Sales Analytics."""

from pathlib import Path

import streamlit as st

# Add project root to Python path so app modules can find src/ scripts.
ROOT = Path(__file__).resolve().parents[1]
import sys

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import load_inventory, load_sales, sidebar_filters
from interface import apply_style, brand
from dashboard import dashboard_page
from forecast_page import forecast_page
from insights_page import insights_page
from inventory_page import inventory_page
from sales_page import sales_page
from vehicle_page import vehicle_page


st.set_page_config(
    page_title="AutoDemand AI · Vehicle Analytics",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="auto",
)


PAGES = {
    "Home / Overview Dashboard": dashboard_page,
    "Sales Analysis": sales_page,
    "Vehicle Analysis": vehicle_page,
    "Demand Forecasting": forecast_page,
    "Inventory Analytics": inventory_page,
    "Business Insights": insights_page,
}


def main() -> None:
    apply_style()
    try:
        sales = load_sales()
        inventory = load_inventory()
    except (FileNotFoundError, ValueError) as error:
        st.error(f"Dashboard data could not be loaded. Restore the processed CSV files and reload. {error}")
        return

    with st.sidebar:
        brand()
        st.divider()
        page_name = st.radio("Workspace", list(PAGES), format_func=lambda name: "Overview" if name == "Home / Overview Dashboard" else name)
        st.divider()
        with st.expander("Sales filters", expanded=False):
            filtered = sidebar_filters(sales)

    page = PAGES[page_name]

    if page_name == "Home / Overview Dashboard":
        page(filtered)
    elif page_name == "Sales Analysis":
        page(filtered)
    elif page_name == "Vehicle Analysis":
        page(filtered)
    elif page_name == "Inventory Analytics":
        page(inventory)
    elif page_name == "Business Insights":
        page(filtered, inventory)
    else:
        page()


if __name__ == "__main__":
    main()

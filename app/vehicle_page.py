"""Vehicle analysis page."""

import pandas as pd
import streamlit as st

from interface import page_header

CRORE = 1e7
LAKH = 1e5


def _category_breakdown(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby(["Vehicle_Type", "Vehicle_Category"], as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values(["Vehicle_Type", "Revenue_Crore"], ascending=[True, False])
    )


def _brand_comparison(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Brand", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Revenue_Crore", ascending=False)
        .head(12)
    )


def _model_comparison(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby(["Vehicle_Name", "Vehicle_Type", "Vehicle_Category"], as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Avg_Price=("Unit_Price", "mean"))
        .sort_values("Units", ascending=False)
        .head(20)
    )


def _fuel_analysis(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby(["Fuel_Type", "Vehicle_Type"], as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Avg_Price_Lakh=("Unit_Price", lambda s: s.mean() / LAKH))
        .sort_values("Units", ascending=False)
    )


def _avg_price_by_category(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Vehicle_Category", as_index=False)
        .agg(Avg_Price_Lakh=("Unit_Price", lambda s: s.mean() / LAKH), Units=("Quantity_Sold", "sum"))
        .sort_values("Avg_Price_Lakh")
    )


def vehicle_page(filtered: pd.DataFrame) -> None:
    page_header("Vehicle Analysis", "Compare models, manufacturers and fuel types.")

    if filtered.empty:
        st.warning("No sales match this selection. Open Sales filters and broaden the date range or clear a selection.")
        return

    breakdown = _category_breakdown(filtered)
    two = breakdown[breakdown["Vehicle_Type"] == "Two-Wheeler"]
    four = breakdown[breakdown["Vehicle_Type"] == "Four-Wheeler"]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Two-Wheeler Categories")
        st.bar_chart(two, x="Vehicle_Category", y=["Units", "Revenue_Crore"])
    with col2:
        st.subheader("Four-Wheeler Categories")
        st.bar_chart(four, x="Vehicle_Category", y=["Units", "Revenue_Crore"])

    st.subheader("Brand Comparison")
    st.bar_chart(_brand_comparison(filtered), x="Brand", y=["Units", "Revenue_Crore"])

    models = _model_comparison(filtered)
    st.subheader("Model Comparison")
    st.bar_chart(models.head(10), x="Vehicle_Name", y="Units")
    with st.expander("Top models table"):
        st.dataframe(models, width="stretch")

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Fuel Type Analysis")
        st.bar_chart(_fuel_analysis(filtered), x="Fuel_Type", y="Units")
    with col4:
        st.subheader("Average Price by Category")
        st.bar_chart(_avg_price_by_category(filtered), x="Vehicle_Category", y="Avg_Price_Lakh")

    with st.expander("Fuel type table"):
        st.dataframe(_fuel_analysis(filtered), width="stretch")

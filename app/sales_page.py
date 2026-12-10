"""Sales analysis page."""

import pandas as pd
import streamlit as st

from interface import page_header

from common import inr_crore

CRORE = 1e7


def _monthly(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Order_Month_Key", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .rename(columns={"Order_Month_Key": "Month"})
        .sort_values("Month")
    )


def _yearly(filtered: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        filtered.groupby("Order_Year", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Order_Year")
    )
    yearly["Year"] = yearly["Order_Year"].astype(str)
    yearly["Revenue_Growth_Pct"] = yearly["Revenue_Crore"].pct_change() * 100
    return yearly


def _state_sales(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("State", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Revenue_Crore", ascending=False)
        .head(15)
    )


def _region_revenue(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Region", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Revenue_Crore", ascending=False)
    )


def sales_page(filtered: pd.DataFrame) -> None:
    page_header("Sales Analysis", "Monthly sales, yearly growth and revenue across states.")

    if filtered.empty:
        st.warning("No sales match this selection. Open Sales filters and broaden the date range or clear a selection.")
        return

    monthly = _monthly(filtered)
    yearly = _yearly(filtered)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Monthly Sales Trend")
        st.line_chart(monthly, x="Month", y="Units")
    with col2:
        st.subheader("Monthly Revenue")
        st.bar_chart(monthly, x="Month", y="Revenue_Crore")

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Yearly Comparison")
        st.bar_chart(yearly, x="Year", y=["Units", "Revenue_Crore"])
    with col4:
        st.subheader("Revenue by Region")
        st.bar_chart(_region_revenue(filtered), x="Region", y="Revenue_Crore")

    st.subheader("State-wise Sales")
    st.bar_chart(_state_sales(filtered), x="State", y=["Units", "Revenue_Crore"])

    with st.expander("Monthly trend table"):
        st.dataframe(monthly.tail(24), width="stretch")

    with st.expander("Yearly comparison table"):
        st.dataframe(yearly, width="stretch")

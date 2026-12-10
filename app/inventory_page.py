"""Inventory analytics page."""

import pandas as pd
import streamlit as st

from interface import page_header


def _filtered_inventory(inv: pd.DataFrame) -> pd.DataFrame:
    st.subheader("Inventory Filters")
    col1, col2, col3 = st.columns(3)

    statuses = sorted(inv["Status"].unique().tolist())
    selected_status = col1.multiselect("Status", statuses, placeholder="All statuses")

    vehicle_types = sorted(inv["Vehicle_Type"].unique().tolist())
    selected_type = col2.multiselect("Vehicle Type", vehicle_types, placeholder="All vehicle types")

    states = sorted(inv["State"].unique().tolist())
    selected_state = col3.multiselect("State", states, placeholder="All states")

    filtered = inv.copy()
    if selected_status:
        filtered = filtered[filtered["Status"].isin(selected_status)]
    if selected_type:
        filtered = filtered[filtered["Vehicle_Type"].isin(selected_type)]
    if selected_state:
        filtered = filtered[filtered["State"].isin(selected_state)]
    return filtered


def inventory_page(inv: pd.DataFrame) -> None:
    page_header("Inventory Analytics", "Simulated stock positions as of 31 December 2025.")

    if inv.empty:
        st.warning("Inventory snapshot not found.")
        return

    filtered = _filtered_inventory(inv)
    if filtered.empty:
        st.warning("No inventory rows match the selected filters.")
        return

    reorder_items = filtered[filtered["Needs_Reorder"]]
    out_of_stock = int((filtered["Status"] == "Out of Stock").sum())
    reorder_count = int((filtered["Status"] == "Reorder Suggested").sum())
    low_stock = int((filtered["Status"] == "Low Stock").sum())
    healthy = int((filtered["Status"] == "Healthy").sum())
    suggested_units = int(filtered["Suggested_Reorder_Qty"].sum())

    cols = st.columns(5)
    cols[0].metric("Out of Stock", out_of_stock)
    cols[1].metric("Reorder Suggested", reorder_count)
    cols[2].metric("Low Stock", low_stock)
    cols[3].metric("Healthy", healthy)
    cols[4].metric("Suggested Units", f"{suggested_units:,}")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Status Distribution")
        status_counts = filtered["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Combinations"]
        st.bar_chart(status_counts, x="Status", y="Combinations")
    with col2:
        st.subheader("Top Reorder Suggestions")
        top_reorder = (
            reorder_items.sort_values("Suggested_Reorder_Qty", ascending=False)
            .head(15)[["Vehicle_Name", "State", "Suggested_Reorder_Qty"]]
        )
        if top_reorder.empty:
            st.info("No reorder suggestions for the current filters.")
        else:
            top_reorder["Label"] = top_reorder["Vehicle_Name"] + " | " + top_reorder["State"]
            st.bar_chart(top_reorder.set_index("Label")[["Suggested_Reorder_Qty"]])

    st.subheader("Inventory Detail")
    detail_cols = [
        "Vehicle_Name",
        "Brand",
        "Vehicle_Type",
        "Vehicle_Category",
        "State",
        "Region",
        "Stock_Available",
        "Avg_Daily_Demand",
        "Reorder_Point",
        "Safety_Stock",
        "Suggested_Reorder_Qty",
        "Status",
    ]
    st.dataframe(
        filtered.sort_values(["Needs_Reorder", "Suggested_Reorder_Qty", "Stock_Available"], ascending=[False, False, True])[detail_cols],
        width="stretch",
    )

    with st.expander("Inventory formulas and assumptions"):
        st.markdown(
            """
- Demand window: last 180 days of sales
- Lead time: 14 days
- Review period: 30 days
- Safety stock uses a service-level z-value of 1.65 and a minimum of 10% of lead-time demand
- Reorder point = lead-time demand + safety stock
- Suggested reorder quantity is calculated only for items at or below the reorder point
            """
        )

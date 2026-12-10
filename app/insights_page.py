"""Business insights page."""

import calendar

import pandas as pd
import streamlit as st

from interface import page_header

CRORE = 1e7


def _top_brands(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Brand", as_index=False)
        .agg(Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Units=("Quantity_Sold", "sum"))
        .sort_values("Revenue_Crore", ascending=False)
        .head(10)
    )


def _top_models(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("Vehicle_Name", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Units", ascending=False)
        .head(10)
    )


def _top_states(filtered: pd.DataFrame) -> pd.DataFrame:
    return (
        filtered.groupby("State", as_index=False)
        .agg(Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE), Units=("Quantity_Sold", "sum"))
        .sort_values("Revenue_Crore", ascending=False)
        .head(10)
    )


def _yearly_growth(filtered: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        filtered.groupby("Order_Year", as_index=False)
        .agg(Units=("Quantity_Sold", "sum"), Revenue_Crore=("Total_Sales", lambda s: s.sum() / CRORE))
        .sort_values("Order_Year")
    )
    yearly["Unit_Growth_Pct"] = yearly["Units"].pct_change() * 100
    yearly["Revenue_Growth_Pct"] = yearly["Revenue_Crore"].pct_change() * 100
    return yearly


def _seasonal_peak(filtered: pd.DataFrame) -> str:
    monthly_by_year = filtered.groupby(["Order_Year", "Order_Month"], as_index=False)["Quantity_Sold"].sum()
    seasonal = monthly_by_year.groupby("Order_Month")["Quantity_Sold"].mean()
    return calendar.month_name[int(seasonal.idxmax())]


def _recommendations(filtered: pd.DataFrame, inventory: pd.DataFrame) -> list[str]:
    recommendations = []
    if filtered.empty:
        return ["No sales data matches the current filters."]

    brand = _top_brands(filtered).iloc[0]
    model = _top_models(filtered).iloc[0]
    state = _top_states(filtered).iloc[0]
    peak_month = _seasonal_peak(filtered)
    type_revenue = filtered.groupby("Vehicle_Type")["Total_Sales"].sum()
    four_share = float(type_revenue.get("Four-Wheeler", 0) / filtered["Total_Sales"].sum() * 100)
    ev_share = float(filtered.loc[filtered["Fuel_Type"].eq("Electric"), "Quantity_Sold"].sum() / filtered["Quantity_Sold"].sum() * 100)

    recommendations.append(
        f"Focus inventory and marketing on {model['Vehicle_Name']} and {brand['Brand']}, the top model and brand in the selected data."
    )
    recommendations.append(
        f"Prioritize {state['State']} for regional distribution because it is the highest-revenue state in the selected data."
    )
    recommendations.append(
        f"Plan stock and promotions around {peak_month}, the peak average demand month in this dataset."
    )
    recommendations.append(
        f"Four-wheelers contribute {four_share:.1f}% of revenue, so premium vehicle availability is important even though two-wheelers sell more units."
    )
    recommendations.append(
        f"Electric vehicles represent {ev_share:.1f}% of units sold; monitor EV models separately as adoption changes."
    )

    if not inventory.empty:
        reorder_count = int((inventory["Status"] == "Reorder Suggested").sum())
        out_count = int((inventory["Status"] == "Out of Stock").sum())
        top_reorder = inventory[inventory["Suggested_Reorder_Qty"] > 0].sort_values("Suggested_Reorder_Qty", ascending=False)
        if len(top_reorder):
            row = top_reorder.iloc[0]
            recommendations.append(
                f"Inventory attention needed: {out_count} out-of-stock and {reorder_count} reorder-suggested combinations. Highest priority: {row['Vehicle_Name']} in {row['State']} ({row['Suggested_Reorder_Qty']} units)."
            )
        else:
            recommendations.append("No reorder suggestions are currently flagged in the inventory snapshot.")

    return recommendations


def insights_page(filtered: pd.DataFrame, inventory: pd.DataFrame) -> None:
    page_header("Business Insights", "Sales leaders, seasonal patterns and inventory priorities.")

    if filtered.empty:
        st.warning("No sales match this selection. Open Sales filters and broaden the date range or clear a selection.")
        return

    st.subheader("Top-Selling Vehicles")
    st.dataframe(_top_models(filtered), width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("High-Revenue Brands")
        st.dataframe(_top_brands(filtered), width="stretch")
    with col2:
        st.subheader("Demand Trends")
        st.dataframe(_yearly_growth(filtered), width="stretch")

    st.subheader("Inventory Warnings")
    if inventory.empty:
        st.info("Inventory snapshot is not available.")
    else:
        status_counts = inventory["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Combinations"]
        st.bar_chart(status_counts, x="Status", y="Combinations")
        top_reorder = inventory[inventory["Suggested_Reorder_Qty"] > 0].sort_values("Suggested_Reorder_Qty", ascending=False).head(10)
        if not top_reorder.empty:
            st.dataframe(
                top_reorder[["Vehicle_Name", "State", "Stock_Available", "Reorder_Point", "Suggested_Reorder_Qty", "Status"]],
                width="stretch",
            )

    st.subheader("Recommendations")
    for recommendation in _recommendations(filtered, inventory):
        st.write(f"- {recommendation}")

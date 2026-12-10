"""Vehicle sales overview with interactive demand and revenue comparisons."""

from html import escape

import altair as alt
import pandas as pd
import streamlit as st

from common import kpi_row
from interface import page_header

CRORE = 1e7


def monthly_trend(sales: pd.DataFrame) -> None:
    st.subheader("Monthly performance")
    measure = st.segmented_control(
        "Chart measure", ["Units sold", "Revenue"], default="Units sold",
        selection_mode="single", label_visibility="collapsed",
    )
    monthly = sales.groupby("Order_Month_Key", as_index=False).agg(
        Units=("Quantity_Sold", "sum"), Revenue=("Total_Sales", "sum")
    )
    monthly["Month"] = pd.to_datetime(monthly["Order_Month_Key"])
    monthly["Revenue"] /= CRORE
    field, unit = ("Revenue", "₹ crore") if measure == "Revenue" else ("Units", "Vehicles")
    base = alt.Chart(monthly).encode(
        x=alt.X("Month:T", axis=alt.Axis(title=None, format="%b %y", tickCount=5, grid=False)),
        y=alt.Y(f"{field}:Q", axis=alt.Axis(title=unit, tickCount=4)),
        tooltip=[alt.Tooltip("Month:T", format="%B %Y"), alt.Tooltip(f"{field}:Q", title=unit, format=",.2f" if field == "Revenue" else ",d")],
    )
    area = base.mark_area(color=alt.Gradient(
        gradient="linear", x1=0, x2=0, y1=0, y2=1,
        stops=[alt.GradientStop(offset=0, color="#a8d5b5"), alt.GradientStop(offset=1, color="#f5f9ef")],
    ))
    line = base.mark_line(color="#21664f", strokeWidth=2.8, point=len(monthly) == 1)
    st.altair_chart((area + line).properties(height=245), width="stretch")


def brand_ranking(sales: pd.DataFrame) -> None:
    st.subheader("Leading brands")
    st.caption("Top six by revenue · ₹ crore")
    values = sales.groupby("Brand")["Total_Sales"].sum().nlargest(6) / CRORE
    peak = values.max()
    rows = []
    for brand, revenue in values.items():
        width = 100 * revenue / peak if peak > 0 else 0
        rows.append(
            f'<li><div class="ad-rankline"><span>{escape(str(brand))}</span>'
            f'<b>{revenue:,.2f}</b></div><div class="ad-track" aria-hidden="true">'
            f'<span style="width:{width:.2f}%"></span></div></li>'
        )
    st.html('<ol class="ad-ranking">' + ''.join(rows) + '</ol>')
    with st.expander("All brands"):
        st.dataframe((sales.groupby("Brand")["Total_Sales"].sum() / CRORE).sort_values(ascending=False).rename("Revenue (₹ crore)"), width="stretch")


def dashboard_page(filtered: pd.DataFrame) -> None:
    page_header("Market overview", "Vehicle sales and demand across India’s synthetic market.", overview=True)
    if filtered.empty:
        st.warning("No sales match this selection. Open Sales filters and broaden the date range or clear a selection.")
        return

    kpi_row(filtered)
    trends, brands = st.columns([1.65, 1], gap="medium")
    with trends.container(border=True, key="trend_panel"):
        monthly_trend(filtered)
    with brands.container(border=True, key="brand_panel"):
        brand_ranking(filtered)

    yearly, states = st.columns(2)
    with yearly.container(border=True):
        st.subheader("Yearly revenue")
        revenue = filtered.groupby("Order_Year")["Total_Sales"].sum() / CRORE
        revenue.index = revenue.index.astype(str)
        st.bar_chart(revenue.rename("₹ crore"), color="#39745c", height=230)
    with states.container(border=True):
        st.subheader("Top states by revenue")
        revenue = filtered.groupby("State")["Total_Sales"].sum().nlargest(10) / CRORE
        st.bar_chart(revenue.rename("₹ crore"), horizontal=True, sort=False, color="#6e8451", height=230)

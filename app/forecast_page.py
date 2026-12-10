"""Demand forecasting page."""

import pandas as pd
import streamlit as st

from interface import page_header

from common import load_csv_report, load_monthly_demand, load_sales
import forecasting as fc


def _overall_forecast_section() -> None:
    st.subheader("Overall Monthly Demand Forecast")

    monthly = load_monthly_demand()
    metrics = load_csv_report("forecast_evaluation.csv")
    future = load_csv_report("overall_forecast_future.csv")
    future["Month_Start"] = pd.to_datetime(future["Month_Start"])

    best_model = metrics.sort_values(["RMSE", "MAE", "MAPE"], na_position="last").iloc[0]["Model"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Best Model", best_model)
    col2.metric("Test RMSE", f"{metrics.sort_values('RMSE').iloc[0]['RMSE']:.2f}")
    col3.metric("Forecast Months", len(future))

    st.dataframe(metrics, width="stretch")

    history = monthly.tail(18)[["Month_Start", "Units_Sold"]].copy()
    history["Series"] = "Actual"
    history["Value"] = history["Units_Sold"]
    future_plot = future[["Month_Start", "Predicted_Units"]].copy()
    future_plot["Series"] = f"Forecast ({best_model})"
    future_plot["Value"] = future_plot["Predicted_Units"]
    plot_df = pd.concat(
        [history[["Month_Start", "Series", "Value"]], future_plot[["Month_Start", "Series", "Value"]]],
        ignore_index=True,
    )

    chart = plot_df.pivot(index="Month_Start", columns="Series", values="Value").reset_index()
    chart["Month"] = chart["Month_Start"].dt.strftime("%Y-%m")
    st.line_chart(chart, x="Month", y=[c for c in chart.columns if c not in {"Month_Start", "Month"}])

    with st.expander("Next 6-month forecast table"):
        st.dataframe(future[["Period", "Month_Start", "Predicted_Units", "Model"]], width="stretch")


def _vehicle_forecast_section(sales: pd.DataFrame) -> None:
    st.subheader("Vehicle / Model-Level Forecast")
    st.caption("Select any vehicle model. The script rebuilds monthly demand, evaluates models on the latest 12 months, and forecasts the next 6 months.")

    vehicles = (
        sales[["Vehicle_ID", "Vehicle_Name", "Vehicle_Type", "Vehicle_Category", "Brand"]]
        .drop_duplicates("Vehicle_ID")
        .sort_values("Vehicle_Name")
    )
    vehicle_names = vehicles["Vehicle_Name"].tolist()
    selected_name = st.selectbox("Select vehicle model", vehicle_names)
    selected = vehicles[vehicles["Vehicle_Name"] == selected_name].iloc[0]

    with st.spinner("Building monthly demand and evaluating models..."):
        series = fc.build_monthly_series(sales, "Vehicle_ID", selected["Vehicle_ID"])
        if series["Units_Sold"].sum() == 0:
            st.warning("No sales history found for this vehicle.")
            return

        metrics, test_df = fc.run_evaluation(series)
        best_model = fc.choose_best_model(metrics)
        future = fc.retrain_and_forecast(series, best_model, fc.FORECAST_MONTHS)

    st.write(f"**{selected['Vehicle_Name']}** — {selected['Brand']} | {selected['Vehicle_Type']} | {selected['Vehicle_Category']}")

    col1, col2, col3 = st.columns(3)
    best_metrics = metrics[metrics["Model"] == best_model].iloc[0]
    col1.metric("Best Model", best_model)
    col2.metric("Backtest RMSE", f"{best_metrics['RMSE']:.2f}")
    col3.metric("Backtest MAPE", f"{best_metrics['MAPE']:.2f}%")

    st.dataframe(metrics, width="stretch")

    history = series.tail(24)[["Month_Start", "Units_Sold"]].copy()
    history["Series"] = "Actual"
    history["Value"] = history["Units_Sold"]
    future_plot = future[["Month_Start", "Predicted_Units"]].copy()
    future_plot["Series"] = f"Forecast ({best_model})"
    future_plot["Value"] = future_plot["Predicted_Units"]
    plot_df = pd.concat(
        [history[["Month_Start", "Series", "Value"]], future_plot[["Month_Start", "Series", "Value"]]],
        ignore_index=True,
    )
    chart = plot_df.pivot(index="Month_Start", columns="Series", values="Value").reset_index()
    chart["Month"] = chart["Month_Start"].dt.strftime("%Y-%m")
    st.line_chart(chart, x="Month", y=[c for c in chart.columns if c not in {"Month_Start", "Month"}])

    with st.expander("Vehicle forecast table"):
        st.dataframe(future[["Period", "Month_Start", "Predicted_Units", "Model"]], width="stretch")


def forecast_page() -> None:
    page_header("Demand Forecasting", "Monthly demand forecasts with a 12-month backtest.")

    sales = load_sales()
    _overall_forecast_section()
    st.divider()
    _vehicle_forecast_section(sales)

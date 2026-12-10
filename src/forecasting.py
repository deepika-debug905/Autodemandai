"""Build, evaluate, and save vehicle demand forecasting models."""

import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "processed" / "vehicle_sales_cleaned_25000.csv"
MONTHLY_PATH = ROOT / "data" / "processed" / "monthly_demand_overall.csv"
MODEL_DIR = ROOT / "models"
FIG_DIR = ROOT / "outputs" / "figures"
REPORT_DIR = ROOT / "outputs" / "reports"

EVAL_PATH = REPORT_DIR / "forecast_evaluation.csv"
OVERALL_FUTURE_PATH = REPORT_DIR / "overall_forecast_future.csv"
MODEL_METRICS_PATH = REPORT_DIR / "model_forecast_metrics.csv"
MODEL_FUTURE_PATH = REPORT_DIR / "model_forecast_future.csv"
BUNDLE_PATH = MODEL_DIR / "demand_forecast_overall.joblib"
META_PATH = MODEL_DIR / "forecast_metadata.json"

TEST_MONTHS = 12
FORECAST_MONTHS = 6
TOP_MODELS_FOR_LEVEL_FORECAST = 5
ORIGIN = pd.Timestamp("2021-01-01")

FEATURE_COLUMNS = [
    "months_since_start",
    "year",
    "month",
    "quarter",
    "month_sin",
    "month_cos",
    "days_in_month",
]

MODEL_NAMES = ["Seasonal Naive", "Linear Regression", "Random Forest"]


def load_clean_data() -> pd.DataFrame:
    return pd.read_csv(CLEAN_PATH, parse_dates=["Order_Date"])


def global_period_range(df: pd.DataFrame) -> pd.PeriodIndex:
    periods = df["Order_Date"].dt.to_period("M")
    return pd.period_range(periods.min(), periods.max(), freq="M")


def build_monthly_series(
    df: pd.DataFrame,
    group_column: str | None = None,
    group_value: object | None = None,
) -> pd.DataFrame:
    data = df
    if group_column is not None:
        data = data[data[group_column] == group_value].copy()

    full_index = global_period_range(df)
    if data.empty:
        units = pd.Series(0, index=full_index, dtype=int)
    else:
        monthly = data.groupby(data["Order_Date"].dt.to_period("M"))["Quantity_Sold"].sum()
        units = monthly.reindex(full_index, fill_value=0).astype(int)

    return pd.DataFrame(
        {
            "Period": units.index.astype(str),
            "Month_Start": units.index.to_timestamp(),
            "Units_Sold": units.values,
        }
    )


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    dates = pd.to_datetime(out["Month_Start"])
    out["months_since_start"] = (dates.dt.year - ORIGIN.year) * 12 + (dates.dt.month - ORIGIN.month)
    out["year"] = dates.dt.year.astype(int)
    out["month"] = dates.dt.month.astype(int)
    out["quarter"] = dates.dt.quarter.astype(int)
    out["month_sin"] = np.sin(2 * np.pi * out["month"] / 12)
    out["month_cos"] = np.cos(2 * np.pi * out["month"] / 12)
    out["days_in_month"] = dates.dt.days_in_month.astype(int)
    return out


def make_future_months(last_month_start: pd.Timestamp, periods: int = FORECAST_MONTHS) -> pd.DataFrame:
    last_period = pd.Period(pd.Timestamp(last_month_start), freq="M")
    future_periods = pd.period_range(start=last_period + 1, periods=periods, freq="M")
    future = pd.DataFrame(
        {
            "Period": future_periods.astype(str),
            "Month_Start": future_periods.to_timestamp(),
        }
    )
    return add_features(future)


def seasonal_naive_predict(train_df: pd.DataFrame, future_df: pd.DataFrame) -> np.ndarray:
    train_dates = pd.to_datetime(train_df["Month_Start"])
    train = pd.DataFrame(
        {
            "year": train_dates.dt.year,
            "month": train_dates.dt.month,
            "Units_Sold": train_df["Units_Sold"].astype(float),
        }
    )
    train_mean = float(train["Units_Sold"].mean()) if len(train) else 0.0
    predictions = []

    for row in future_df.itertuples(index=False):
        future_date = pd.Timestamp(row.Month_Start)
        same_month_last_year = train[
            (train["year"] == future_date.year - 1) & (train["month"] == future_date.month)
        ]
        if len(same_month_last_year):
            predictions.append(float(same_month_last_year.iloc[0]["Units_Sold"]))
            continue

        same_calendar_month = train[train["month"] == future_date.month]
        predictions.append(
            float(same_calendar_month["Units_Sold"].mean())
            if len(same_calendar_month)
            else train_mean
        )

    return np.array(predictions)


def make_regressor(model_name: str):
    if model_name == "Linear Regression":
        return LinearRegression()
    if model_name == "Random Forest":
        return RandomForestRegressor(
            n_estimators=300,
            max_depth=10,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        )
    raise ValueError(f"Unsupported model: {model_name}")


def fit_regressors(X_train: pd.DataFrame, y_train: pd.Series) -> dict:
    models = {}
    for model_name in ["Linear Regression", "Random Forest"]:
        model = make_regressor(model_name)
        model.fit(X_train, y_train)
        models[model_name] = model
    return models


def mape_score(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, int, int]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    nonzero = y_true != 0
    nonzero_count = int(nonzero.sum())
    zero_count = int((~nonzero).sum())
    if nonzero_count == 0:
        return float("nan"), zero_count, nonzero_count
    mape = float(np.mean(np.abs((y_true[nonzero] - y_pred[nonzero]) / y_true[nonzero])) * 100)
    return mape, zero_count, nonzero_count


def evaluate(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mape, zero_months, nonzero_months = mape_score(y_true, y_pred)
    return {
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
        "MAPE": round(mape, 4) if not np.isnan(mape) else None,
        "Zero_Actual_Months": zero_months,
        "Nonzero_Actual_Months": nonzero_months,
    }


def run_evaluation(series_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    features = add_features(series_df).sort_values("Month_Start").reset_index(drop=True)
    train = features.iloc[:-TEST_MONTHS].copy()
    test = features.iloc[-TEST_MONTHS:].copy()

    X_train = train[FEATURE_COLUMNS]
    y_train = train["Units_Sold"]
    models = fit_regressors(X_train, y_train)

    train_for_baseline = train[["Month_Start", "Units_Sold"]].copy()
    test["Actual"] = test["Units_Sold"]
    test["Seasonal Naive"] = np.clip(np.round(seasonal_naive_predict(train_for_baseline, test)), 0, None)

    for model_name, model in models.items():
        test[model_name] = np.clip(np.round(model.predict(test[FEATURE_COLUMNS])), 0, None)

    metrics = []
    for model_name in MODEL_NAMES:
        metrics.append({"Model": model_name, **evaluate(test["Actual"].values, test[model_name].values)})
    metrics_df = pd.DataFrame(metrics)

    keep_cols = ["Period", "Month_Start", "Actual"] + MODEL_NAMES
    return metrics_df, test[keep_cols].copy()


def choose_best_model(metrics_df: pd.DataFrame) -> str:
    sorted_metrics = metrics_df.sort_values(["RMSE", "MAE", "MAPE"], na_position="last")
    return str(sorted_metrics.iloc[0]["Model"])


def retrain_and_forecast(series_df: pd.DataFrame, model_name: str, periods: int = FORECAST_MONTHS) -> pd.DataFrame:
    features = add_features(series_df).sort_values("Month_Start").reset_index(drop=True)
    last_month_start = features["Month_Start"].max()
    future = make_future_months(last_month_start, periods=periods)

    if model_name == "Seasonal Naive":
        predictions = seasonal_naive_predict(series_df[["Month_Start", "Units_Sold"]], future)
    else:
        model = make_regressor(model_name)
        model.fit(features[FEATURE_COLUMNS], features["Units_Sold"])
        predictions = model.predict(future[FEATURE_COLUMNS])

    future["Predicted_Units"] = np.clip(np.round(predictions), 0, None).astype(int)
    future["Model"] = model_name
    return future[["Period", "Month_Start", "Predicted_Units", "Model"]]


def build_bundle(series_df: pd.DataFrame, model_name: str, metrics_df: pd.DataFrame, future_df: pd.DataFrame) -> dict:
    features = add_features(series_df).sort_values("Month_Start").reset_index(drop=True)
    bundle = {
        "model_name": model_name,
        "model_type": {
            "Seasonal Naive": "seasonal_naive",
            "Linear Regression": "linear_regression",
            "Random Forest": "random_forest",
        }[model_name],
        "feature_columns": FEATURE_COLUMNS,
        "origin": ORIGIN.isoformat(),
        "trained_through": str(features["Month_Start"].max().date()),
        "forecast_months": FORECAST_MONTHS,
        "test_months": TEST_MONTHS,
    }

    if model_name == "Seasonal Naive":
        bundle["train"] = series_df[["Month_Start", "Units_Sold"]].copy()
    else:
        model = make_regressor(model_name)
        model.fit(features[FEATURE_COLUMNS], features["Units_Sold"])
        bundle["model"] = model

    return bundle


def predict_with_bundle(bundle: dict, future_df: pd.DataFrame) -> np.ndarray:
    if bundle["model_type"] == "seasonal_naive":
        return seasonal_naive_predict(bundle["train"], future_df)
    return bundle["model"].predict(future_df[bundle["feature_columns"]])


def save_overall_outputs(series_df: pd.DataFrame, metrics_df: pd.DataFrame, test_df: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    best_model = choose_best_model(metrics_df)
    future_df = retrain_and_forecast(series_df, best_model, FORECAST_MONTHS)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    bundle = build_bundle(series_df, best_model, metrics_df, future_df)
    joblib.dump(bundle, BUNDLE_PATH)

    future_df.to_csv(OVERALL_FUTURE_PATH, index=False)
    metrics_df.to_csv(EVAL_PATH, index=False)

    metadata = {
        "target": "monthly_units_sold",
        "frequency": "MS",
        "best_model": best_model,
        "test_months": TEST_MONTHS,
        "forecast_months": FORECAST_MONTHS,
        "feature_columns": FEATURE_COLUMNS,
        "trained_through": bundle["trained_through"],
        "test_metrics": metrics_df.to_dict("records"),
        "future_predictions": future_df.to_dict("records"),
        "bundle_path": str(BUNDLE_PATH.relative_to(ROOT)),
        "monthly_demand_path": str(MONTHLY_PATH.relative_to(ROOT)),
    }
    META_PATH.write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")

    plot_test_results(test_df, best_model, metrics_df)
    plot_future(series_df, future_df, best_model)

    return best_model, future_df


def plot_test_results(test_df: pd.DataFrame, best_model: str, metrics_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11, 5))
    x = test_df["Period"]
    ax.plot(x, test_df["Actual"], marker="o", linewidth=2, label="Actual")
    ax.plot(x, test_df[best_model], marker="s", linewidth=2, label=f"Predicted ({best_model})")

    best_row = metrics_df[metrics_df["Model"] == best_model].iloc[0]
    ax.set_title(
        f"Demand Forecast Backtest - Best Model: {best_model} "
        f"(RMSE={best_row['RMSE']}, MAE={best_row['MAE']}, MAPE={best_row['MAPE']}%)"
    )
    ax.set_xlabel("Month")
    ax.set_ylabel("Units sold")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    fig.savefig(FIG_DIR / "forecast_test_actual_vs_predicted.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_future(series_df: pd.DataFrame, future_df: pd.DataFrame, best_model: str) -> None:
    history = series_df.tail(18)[["Month_Start", "Units_Sold"]].copy()
    history["Series"] = "Actual"
    history["Value"] = history["Units_Sold"]

    future_plot = future_df[["Month_Start", "Predicted_Units"]].copy()
    future_plot["Series"] = f"Forecast ({best_model})"
    future_plot["Value"] = future_plot["Predicted_Units"]

    plot_df = pd.concat(
        [history[["Month_Start", "Series", "Value"]], future_plot[["Month_Start", "Series", "Value"]]],
        ignore_index=True,
    )

    fig, ax = plt.subplots(figsize=(11, 5))
    for series_name, subset in plot_df.groupby("Series"):
        ax.plot(subset["Month_Start"], subset["Value"], marker="o", label=series_name)
    ax.set_title(f"Overall Monthly Demand Forecast - Next {FORECAST_MONTHS} Months")
    ax.set_xlabel("Month")
    ax.set_ylabel("Units sold")
    ax.legend()
    fig.savefig(FIG_DIR / "forecast_future_6m.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def run_model_level_forecasts(df: pd.DataFrame, top_n: int = TOP_MODELS_FOR_LEVEL_FORECAST) -> tuple[pd.DataFrame, pd.DataFrame]:
    totals = (
        df.groupby(["Vehicle_ID", "Vehicle_Name"], as_index=False)["Quantity_Sold"]
        .sum()
        .sort_values("Quantity_Sold", ascending=False)
        .head(top_n)
    )

    metric_rows = []
    future_rows = []

    for row in totals.itertuples(index=False):
        series = build_monthly_series(df, "Vehicle_ID", row.Vehicle_ID)
        if series["Units_Sold"].sum() == 0:
            continue

        metrics_df, _ = run_evaluation(series)
        best_model = choose_best_model(metrics_df)
        future = retrain_and_forecast(series, best_model, FORECAST_MONTHS)

        best_metrics = metrics_df[metrics_df["Model"] == best_model].iloc[0]
        metric_rows.append(
            {
                "Vehicle_ID": row.Vehicle_ID,
                "Vehicle_Name": row.Vehicle_Name,
                "Best_Model": best_model,
                "MAE": best_metrics["MAE"],
                "RMSE": best_metrics["RMSE"],
                "MAPE": best_metrics["MAPE"],
                "Zero_Actual_Months": best_metrics["Zero_Actual_Months"],
                "Nonzero_Actual_Months": best_metrics["Nonzero_Actual_Months"],
                "Forecast_6M_Total": int(future["Predicted_Units"].sum()),
            }
        )
        future.insert(0, "Vehicle_Name", row.Vehicle_Name)
        future.insert(0, "Vehicle_ID", row.Vehicle_ID)
        future_rows.append(future)

    metrics_out = pd.DataFrame(metric_rows).sort_values("RMSE")
    future_out = pd.concat(future_rows, ignore_index=True) if future_rows else pd.DataFrame()
    metrics_out.to_csv(MODEL_METRICS_PATH, index=False)
    future_out.to_csv(MODEL_FUTURE_PATH, index=False)
    return metrics_out, future_out


def main() -> None:
    df = load_clean_data()
    overall_series = build_monthly_series(df)
    overall_series.to_csv(MONTHLY_PATH, index=False)

    metrics_df, test_df = run_evaluation(overall_series)
    best_model, future_df = save_overall_outputs(overall_series, metrics_df, test_df)
    model_metrics, model_future = run_model_level_forecasts(df)

    print("Overall monthly demand rows:", len(overall_series))
    print("\nOverall model evaluation:")
    print(metrics_df.to_string(index=False))
    print("\nBest overall model:", best_model)
    print("\nNext 6-month overall forecast:")
    print(future_df.to_string(index=False))
    print("\nTop model-level forecast metrics:")
    print(model_metrics.head().to_string(index=False))
    print(f"\nSaved bundle: {BUNDLE_PATH}")
    print(f"Saved metadata: {META_PATH}")
    print(f"Saved evaluation: {EVAL_PATH}")
    print(f"Saved model metrics: {MODEL_METRICS_PATH}")
    print(f"Saved figures: forecast_test_actual_vs_predicted.png, forecast_future_6m.png")


if __name__ == "__main__":
    main()

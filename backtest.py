"""
Backtesting & Accuracy Evaluation

C1 : Generate historical forecasts
C2 : Calculate MAPE accuracy metrics
C3 : Calculate confidence bands
"""

import os
import numpy as np
import pandas as pd

from forecast import load_data, generate_forecast


# --------------------------------------------------
# Helper Function
# --------------------------------------------------

def calculate_ape(actual, forecast):
    """
    Absolute Percentage Error

    Formula:
    |Actual - Forecast| / Actual * 100
    """

    return abs(actual - forecast) / actual * 100


# --------------------------------------------------
# Main Backtest Function
# --------------------------------------------------

def run_backtest(
    forecast_origins=(94, 113, 134),
    output_file="outputs/backtest.csv",
    forecast_file="outputs/forecast_next4w.csv",
):
    """
    Generate historical forecasts and
    compare them against actual sales.
    """

    os.makedirs(
        os.path.dirname(output_file),
        exist_ok=True,
    )

    # -----------------------------------------
    # Load input datasets
    # -----------------------------------------

    demand_df, sku_df, _ = load_data()

    # Actual sales lookup
    actual_sales_lookup = {
        (row.sku_id, row.week_no): row.weekly_units
        for row in demand_df.itertuples(index=False)
        if pd.notna(row.weekly_units)
    }

    # SKU → Category mapping
    sku_category_lookup = dict(
        zip(
            sku_df["sku_id"],
            sku_df["category"],
        )
    )

    results = []

    # -----------------------------------------
    # Run forecast at multiple historical points
    # -----------------------------------------

    for origin_week in forecast_origins:

        forecast_df = generate_forecast(
            origin_week
        )

        for row in forecast_df.itertuples(index=False):

            actual_units = actual_sales_lookup.get(
                (row.sku_id, row.week_no),
                np.nan,
            )

            forecast_units = row.forecast_units

            baseline_units = row.baseline_units

            # Model forecast error
            model_ape = (
                calculate_ape(
                    actual_units,
                    forecast_units,
                )
                if pd.notna(actual_units)
                and actual_units != 0
                else np.nan
            )

            # Baseline forecast error
            baseline_ape = (
                calculate_ape(
                    actual_units,
                    baseline_units,
                )
                if pd.notna(actual_units)
                and actual_units != 0
                else np.nan
            )

            relative_error = (
                (actual_units - forecast_units)
                / forecast_units
                if pd.notna(actual_units)
                and forecast_units != 0
                else np.nan
            )

            results.append(
                {
                    "origin_week": origin_week,
                    "sku_id": row.sku_id,
                    "category": sku_category_lookup.get(
                        row.sku_id,
                        "",
                    ),
                    "week_no": row.week_no,
                    "week_start": row.week_start,
                    "festival_label": row.festival_label,
                    "is_festive_week": int(
                        bool(row.festival_label)
                    ),
                    "baseline_units": baseline_units,
                    "multiplier": row.multiplier,
                    "forecast_units": forecast_units,
                    "actual_units": actual_units,
                    "model_ape": model_ape,
                    "baseline_ape": baseline_ape,
                    "relative_error": relative_error,
                }
            )

    # -----------------------------------------
    # Save backtest data
    # -----------------------------------------

    backtest_df = pd.DataFrame(results)

    backtest_df.to_csv(
        output_file,
        index=False,
    )

    # -----------------------------------------
    # C2 - Accuracy Metrics
    # -----------------------------------------

    overall_model_mape = (
        backtest_df["model_ape"].mean()
    )

    overall_baseline_mape = (
        backtest_df["baseline_ape"].mean()
    )

    festive_summary = (
        backtest_df
        .groupby("is_festive_week")
        .agg(
            observations=("model_ape", "count"),
            model_mape=("model_ape", "mean"),
            baseline_mape=("baseline_ape", "mean"),
        )
        .reset_index()
    )

    category_summary = (
        backtest_df
        .groupby("category")
        .agg(
            observations=("model_ape", "count"),
            model_mape=("model_ape", "mean"),
            baseline_mape=("baseline_ape", "mean"),
        )
        .reset_index()
    )

    # -----------------------------------------
    # C3 - Confidence Interval
    # -----------------------------------------

    errors = (
        backtest_df["relative_error"]
        .dropna()
    )

    mean_error = errors.mean()

    std_error = errors.std()

    lower_factor = (
        1
        + mean_error
        - 1.96 * std_error
    )

    upper_factor = (
        1
        + mean_error
        + 1.96 * std_error
    )

    percent_within_1_std = (
        (
            (errors >= mean_error - std_error)
            &
            (errors <= mean_error + std_error)
        )
        .mean()
        * 100
    )

    percent_within_2_std = (
        (
            (errors >= mean_error - 2 * std_error)
            &
            (errors <= mean_error + 2 * std_error)
        )
        .mean()
        * 100
    )

    lower_bound = (
        backtest_df["forecast_units"]
        * lower_factor
    )

    upper_bound = (
        backtest_df["forecast_units"]
        * upper_factor
    )

    percent_inside_band = (
        (
            (backtest_df["actual_units"] >= lower_bound)
            &
            (backtest_df["actual_units"] <= upper_bound)
        )
        .mean()
        * 100
    )

    # -----------------------------------------
    # Add bands to future forecast
    # -----------------------------------------

    if os.path.exists(forecast_file):

        forecast_output = pd.read_csv(
            forecast_file
        )

        forecast_output["lower_units"] = (
            forecast_output["forecast_units"]
            * lower_factor
        )

        forecast_output["upper_units"] = (
            forecast_output["forecast_units"]
            * upper_factor
        )

        forecast_output.to_csv(
            forecast_file,
            index=False,
        )

    # -----------------------------------------
    # Print Summary
    # -----------------------------------------

    print("\n=== C2 Accuracy Metrics ===")

    print(
        f"Model MAPE : {overall_model_mape:.2f}%"
    )

    print(
        f"Baseline MAPE : {overall_baseline_mape:.2f}%"
    )

    print("\nFestive Summary")
    print(festive_summary)

    print("\nCategory Summary")
    print(category_summary)

    print("\n=== C3 Confidence Band ===")

    print(
        f"Mean Error : {mean_error:.4f}"
    )

    print(
        f"Std Error : {std_error:.4f}"
    )

    print(
        f"Lower Factor : {lower_factor:.4f}"
    )

    print(
        f"Upper Factor : {upper_factor:.4f}"
    )

    print(
        f"Within 1 SD : {percent_within_1_std:.2f}%"
    )

    print(
        f"Within 2 SD : {percent_within_2_std:.2f}%"
    )

    print(
        f"Inside Forecast Band : {percent_inside_band:.2f}%"
    )

    return backtest_df


if __name__ == "__main__":
    run_backtest()
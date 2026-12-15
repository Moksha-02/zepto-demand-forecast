"""
Festive Demand Forecasting

R2: Calculate baseline demand
R4: Calculate festive uplift multipliers
R5: Generate forecasts for future weeks
B2: Run forecasting pipeline and save output
"""

import os
import numpy as np
import pandas as pd


# --------------------------------------------------
# Load Input Files
# --------------------------------------------------
def load_data(
    demand_file="data/weekly_demand.csv",
    sku_file="data/sku_master.csv",
    calendar_file="data/calendar.csv",
):
    """
    Load demand, SKU master and calendar datasets.
    """
    demand = pd.read_csv(demand_file)
    sku_master = pd.read_csv(sku_file)
    calendar = pd.read_csv(calendar_file)

    return demand, sku_master, calendar


# --------------------------------------------------
# R2 - Baseline Demand
# --------------------------------------------------
def get_baseline_demand(
    demand_df,
    sku_id,
    target_week,
    min_history_weeks=4,
):
    """
    Calculate average demand using the last 12 non-festive weeks.

    Returns:
        Average weekly demand
        NaN if insufficient history
    """

    history = demand_df[
        (demand_df["sku_id"] == sku_id)
        & (demand_df["week_no"].between(target_week - 12, target_week - 1))
        & (demand_df["is_festive_week"] == 0)
        & (demand_df["weekly_units"].notna())
    ]

    if len(history) < min_history_weeks:
        return np.nan

    return history["weekly_units"].mean()


# --------------------------------------------------
# R4 - Festival Multipliers
# --------------------------------------------------
def calculate_festival_multipliers(
    origin_week,
    demand_df=None,
    sku_df=None,
):
    """
    Calculate average festive uplift multiplier.

    Multiplier =
        festive_week_units / baseline_units

    Aggregated by:
        category + festival_label
    """

    if demand_df is None or sku_df is None:
        demand_df, sku_df, _ = load_data()

    historical_data = (
        demand_df[demand_df["week_no"] <= origin_week]
        .merge(
            sku_df[["sku_id", "category"]],
            on="sku_id",
            how="inner",
        )
    )

    festive_data = historical_data[
        (historical_data["is_festive_week"] == 1)
        & (historical_data["festival_label"].notna())
        & (historical_data["weekly_units"].notna())
    ]

    multiplier_rows = []

    for row in festive_data.itertuples(index=False):

        baseline_units = get_baseline_demand(
            demand_df,
            row.sku_id,
            row.week_no,
        )

        if pd.notna(baseline_units) and baseline_units > 0:

            uplift_ratio = row.weekly_units / baseline_units

            multiplier_rows.append(
                (
                    row.category,
                    row.festival_label,
                    uplift_ratio,
                )
            )

    if not multiplier_rows:
        return {}

    multiplier_df = pd.DataFrame(
        multiplier_rows,
        columns=[
            "category",
            "festival_label",
            "uplift_ratio",
        ],
    )

    result = (
        multiplier_df
        .groupby(
            ["category", "festival_label"]
        )["uplift_ratio"]
        .mean()
        .to_dict()
    )

    return result


# --------------------------------------------------
# R5 - Forecast Generation
# --------------------------------------------------
def generate_forecast(
    origin_week,
    forecast_horizon=4,
):
    """
    Generate forecast for the next N weeks.

    Uses:
        Baseline Demand × Festival Multiplier
    """

    demand_df, sku_df, calendar_df = load_data()

    history = demand_df[
        demand_df["week_no"] <= origin_week
    ]

    multipliers = calculate_festival_multipliers(
        origin_week,
        history,
        sku_df,
    )

    # Latest known price per SKU
    latest_prices = (
        history
        .dropna(subset=["price_inr"])
        .sort_values(["sku_id", "week_no"])
        .groupby("sku_id")["price_inr"]
        .last()
        .to_dict()
    )

    future_weeks = range(
        origin_week + 1,
        origin_week + forecast_horizon + 1,
    )

    forecast_calendar = (
        calendar_df[
            calendar_df["week_no"].isin(future_weeks)
        ][
            [
                "week_no",
                "week_start",
                "festival_label",
            ]
        ]
        .drop_duplicates()
        .sort_values("week_no")
    )

    results = []

    forecast_start_week = origin_week + 1

    for sku in sku_df.itertuples(index=False):

        baseline_units = get_baseline_demand(
            history,
            sku.sku_id,
            forecast_start_week,
        )

        # Skip cold-start SKUs
        if pd.isna(baseline_units):
            continue

        price = latest_prices.get(
            sku.sku_id,
            0,
        )

        for week in forecast_calendar.itertuples(index=False):

            festival = (
                week.festival_label
                if pd.notna(week.festival_label)
                else None
            )

            multiplier = (
                multipliers.get(
                    (sku.category, festival),
                    1.0,
                )
                if festival
                else 1.0
            )

            forecast_units = baseline_units * multiplier
            forecast_value = forecast_units * price

            results.append(
                {
                    "sku_id": sku.sku_id,
                    "week_no": week.week_no,
                    "week_start": week.week_start,
                    "festival_label": festival or "",
                    "baseline_units": round(
                        baseline_units,
                        2,
                    ),
                    "multiplier": round(
                        multiplier,
                        3,
                    ),
                    "forecast_units": round(
                        forecast_units,
                        2,
                    ),
                    "price_inr": price,
                    "value_inr": round(
                        forecast_value,
                        2,
                    ),
                }
            )

    return pd.DataFrame(results)


# --------------------------------------------------
# B2 - Execute Forecast Pipeline
# --------------------------------------------------
def run_forecast(
    origin_week=144,
    output_file="outputs/forecast_next4w.csv",
):
    """
    Run complete forecasting process.
    """

    os.makedirs(
        os.path.dirname(output_file),
        exist_ok=True,
    )

    demand_df, sku_df, _ = load_data()

    forecast_df = generate_forecast(
        origin_week
    )

    forecast_df.to_csv(
        output_file,
        index=False,
    )

    included_skus = set(
        forecast_df["sku_id"].unique()
    )

    excluded_skus = [
        sku.sku_id
        for sku in sku_df.itertuples(index=False)
        if sku.sku_id not in included_skus
    ]

    print(
        f"Forecast saved to {output_file}"
    )

    print(
        f"Rows: {len(forecast_df)}"
    )

    print(
        f"Qualified SKUs: {forecast_df['sku_id'].nunique()}"
    )

    print(
        "Cold-start SKUs:",
        ", ".join(excluded_skus)
        if excluded_skus
        else "None",
    )

    weekly_summary = (
        forecast_df
        .groupby(
            [
                "week_no",
                "week_start",
                "festival_label",
            ],
            as_index=False,
        )
        .agg(
            total_units=(
                "forecast_units",
                "sum",
            ),
            total_value=(
                "value_inr",
                "sum",
            ),
        )
    )

    print("\nWeekly Forecast Summary")

    for row in weekly_summary.itertuples(index=False):

        label = (
            row.festival_label
            if row.festival_label
            else "Normal Week"
        )

        print(
            f"Week {row.week_no} | "
            f"{label} | "
            f"Units={row.total_units:,.2f} | "
            f"Value=INR {row.total_value:,.2f}"
        )

    return forecast_df


if __name__ == "__main__":
    run_forecast()
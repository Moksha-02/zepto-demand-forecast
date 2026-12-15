"""Cold-start SKU forecasting and evaluation for Part E (E3(b)-(d))."""

from __future__ import annotations

import math
import os
import pandas as pd

try:
    from forecast import _load_inputs, festive_multipliers
except ImportError:
    def _load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        weekly_df = pd.read_csv("data/weekly_demand.csv")
        sku_df = pd.read_csv("data/sku_master.csv")
        cal_df = pd.read_csv("data/calendar.csv")
        return weekly_df, sku_df, cal_df

    def festive_multipliers(
        origin: int,
        weekly_df: pd.DataFrame | None = None,
        sku_df: pd.DataFrame | None = None,
    ) -> dict[tuple[str, str], float]:
        w_df, s_df, _ = _load_inputs() if (weekly_df is None or sku_df is None) else (weekly_df, sku_df, None)
        hist = w_df[w_df["week_no"] <= origin].copy()
        merged = hist.merge(s_df[["sku_id", "category"]], on="sku_id", how="inner")

        # R2 baseline per (sku_id, week W): mean of non-festive weeks in [W-12, W-1] with >= 4 weeks
        non_fest = merged[(merged["is_festive_week"] == 0) & (merged["weekly_units"].notna())]
        sku_weeks = merged[["sku_id", "week_no", "is_festive_week", "festival_label", "weekly_units", "category"]].drop_duplicates()

        baselines: dict[tuple[str, int], float] = {}
        for row in sku_weeks.itertuples(index=False):
            w_no = int(row.week_no)
            win = non_fest[
                (non_fest["sku_id"] == row.sku_id)
                & (non_fest["week_no"].between(w_no - 12, w_no - 1))
            ]
            if len(win) >= 4:
                baselines[(row.sku_id, w_no)] = float(win["weekly_units"].mean())

        ratios: list[dict[str, object]] = []
        for row in sku_weeks.itertuples(index=False):
            lbl = "" if pd.isna(row.festival_label) else str(row.festival_label).strip()
            if int(row.is_festive_week) == 1 and lbl and pd.notna(row.weekly_units):
                base = baselines.get((row.sku_id, int(row.week_no)))
                if base is not None and base > 0:
                    ratios.append(
                        {
                            "category": str(row.category),
                            "festival_label": lbl,
                            "ratio": float(row.weekly_units) / base,
                        }
                    )

        if not ratios:
            return {}
        r_df = pd.DataFrame(ratios)
        grouped = r_df.groupby(["category", "festival_label"], as_index=False)["ratio"].mean()
        return {
            (str(r.category), str(r.festival_label)): float(r.ratio)
            for r in grouped.itertuples(index=False)
        }

try:
    from backtest import ape
except ImportError:
    def ape(actual: float, predicted: float) -> float:
        return abs(actual - predicted) / abs(actual) * 100.0


def run_cold_start_e3(
    origin: int = 144,
    out_csv: str = "outputs/forecast_cold_start.csv",
) -> pd.DataFrame:
    """Generate 12-row cold-start forecast (weeks 145-148) plus E3(c) and E3(d) metrics."""
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)

    weekly_df, sku_df, cal_df = _load_inputs()
    history = weekly_df[weekly_df["week_no"] <= origin].copy()

    multiplier_map = festive_multipliers(
        origin,
        weekly_df=history,
        sku_df=sku_df,
    )

    target_skus = ["SKU031", "SKU032", "SKU033"]
    target_weeks = [145, 146, 147, 148]

    forecast_weeks = (
        cal_df[cal_df["week_no"].isin(target_weeks)][["week_no", "festival_label"]]
        .drop_duplicates("week_no")
        .sort_values("week_no")
    )

    latest_prices = (
        history[history["price_inr"].notna()]
        .sort_values(["sku_id", "week_no"])
        .groupby("sku_id", as_index=False)["price_inr"]
        .last()
    )

    price_map = dict(zip(latest_prices["sku_id"], latest_prices["price_inr"]))
    category_map = dict(zip(sku_df["sku_id"], sku_df["category"]))

    forecast_rows = []
    interval_rows = []

    print("\n=== E3(d) Cold-Start Baseline Intervals ===")

    for sku_id in target_skus:
        category = category_map[sku_id]
        price = int(price_map[sku_id])

        baseline_data = history[
            (history["sku_id"] == sku_id)
            & (history["week_no"].between(133, 144))
            & (history["is_festive_week"] == 0)
            & (history["weekly_units"].notna())
        ]

        weeks_count = len(baseline_data)
        baseline_units = float(baseline_data["weekly_units"].mean())
        std_dev = float(baseline_data["weekly_units"].std(ddof=1)) if weeks_count > 1 else 0.0
        std_error = std_dev / math.sqrt(weeks_count) if weeks_count > 0 else 0.0

        lower_ci = baseline_units - 1.96 * std_error
        upper_ci = baseline_units + 1.96 * std_error

        interval_rows.append(
            {
                "sku_id": sku_id,
                "category": category,
                "n_weeks": weeks_count,
                "baseline_units": round(baseline_units, 2),
                "sd_sample": round(std_dev, 2),
                "ci_lower": round(lower_ci, 2),
                "ci_upper": round(upper_ci, 2),
            }
        )

        print(
            f"{sku_id} ({category}): "
            f"n={weeks_count}, "
            f"baseline={baseline_units:.2f}, "
            f"SD={std_dev:.2f}, "
            f"95% CI=[{lower_ci:.2f}, {upper_ci:.2f}]"
        )

        for week in forecast_weeks.itertuples(index=False):
            festival = (
                str(week.festival_label).strip()
                if pd.notna(week.festival_label)
                else ""
            )

            multiplier = (
                float(multiplier_map.get((category, festival), 1.0))
                if festival
                else 1.0
            )

            forecast_units = baseline_units * multiplier
            forecast_value = forecast_units * price

            forecast_rows.append(
                {
                    "sku_id": sku_id,
                    "week_no": int(week.week_no),
                    "festival_label": festival,
                    "n_weeks": weeks_count,
                    "baseline_units": round(baseline_units, 6),
                    "multiplier": round(multiplier, 6),
                    "forecast_units": round(forecast_units, 6),
                    "price_inr": price,
                    "value_inr": round(forecast_value, 2),
                }
            )

    forecast_df = pd.DataFrame(forecast_rows)
    forecast_df.to_csv(out_csv, index=False)

    total_value = float(forecast_df["value_inr"].sum())

    print(
        f"\nSaved {out_csv} ({len(forecast_df)} rows). "
        f"Cold-start 4-week total value: INR {total_value:,.2f}"
    )

    print("\n=== E3(c) Reality Check on Navratri Weeks 143 & 144 ===")

    for sku_id in target_skus:
        category = category_map[sku_id]

        baseline_data = history[
            (history["sku_id"] == sku_id)
            & (history["week_no"].between(133, 144))
            & (history["is_festive_week"] == 0)
            & (history["weekly_units"].notna())
        ]

        baseline_units = float(baseline_data["weekly_units"].mean())
        navratri_multiplier = float(
            multiplier_map.get((category, "Navratri"), 1.0)
        )
        predicted_units = baseline_units * navratri_multiplier

        for week_no in [143, 144]:
            actual_rows = history[
                (history["sku_id"] == sku_id)
                & (history["week_no"] == week_no)
            ]

            actual_units = (
                float(actual_rows["weekly_units"].iloc[0])
                if len(actual_rows) > 0 and pd.notna(actual_rows["weekly_units"].iloc[0])
                else float("nan")
            )

            error_pct = (
                ape(actual_units, predicted_units)
                if pd.notna(actual_units) and actual_units != 0
                else float("nan")
            )

            print(
                f"{sku_id} ({category}) Week {week_no}: "
                f"predicted={predicted_units:.2f}, "
                f"actual={actual_units:.2f}, "
                f"APE={error_pct:.2f}%"
            )

    return forecast_df


if __name__ == "__main__":
    run_cold_start_e3()
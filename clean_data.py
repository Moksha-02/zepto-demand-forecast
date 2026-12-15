"""
Clean Zepto daily sales data according to Part A1 rules.
"""

import os
import numpy as np
import pandas as pd


def print_dataset_status(step_name: str, sales_data: pd.DataFrame) -> None:
    """
    Display basic information after each cleaning step.

    Shows:
    - Total number of rows
    - Number of unique SKU IDs
    """

    print(
        f"{step_name}: "
        f"rows={len(sales_data)}, "
        f"distinct_sku_id={sales_data['sku_id'].nunique(dropna=True)}"
    )


def clean_daily_sales(
    input_file: str = "data/raw_daily_sales.csv",
    output_file: str = "data/clean_daily_sales.csv",
) -> pd.DataFrame:
    """
    Clean raw sales data and save the cleaned version.

    Cleaning Rules:
    1. Remove exact duplicate rows.
    2. Standardize SKU IDs.
    3. Convert selling_price into price_inr.
    4. Replace units_sold > 1000 with blank values.
    5. Keep all other missing units_sold values as blanks.
    """

    # Create output folder if it does not already exist
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)

    # Read raw CSV file
    sales_data = pd.read_csv(input_file)

    print_dataset_status("Before cleaning", sales_data)

    # --------------------------------------------------
    # Rule 1: Remove exact duplicate rows
    # --------------------------------------------------
    sales_data = sales_data.drop_duplicates().copy()

    print_dataset_status(
        "After Rule 1 - Remove duplicate rows",
        sales_data,
    )

    # --------------------------------------------------
    # Rule 2: Standardize SKU IDs
    #
    # Examples:
    # " abc123 " -> "ABC123"
    # "AbC789"   -> "ABC789"
    # --------------------------------------------------
    sales_data["sku_id"] = (
        sales_data["sku_id"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    print_dataset_status(
        "After Rule 2 - Standardize SKU IDs",
        sales_data,
    )

    # --------------------------------------------------
    # Rule 3: Convert selling_price into numeric price_inr
    #
    # Examples:
    # "INR 560" -> 560
    # "₹560"    -> 560
    # "Rs.560"  -> 560
    # --------------------------------------------------

    price_text = sales_data["selling_price"].astype(str)

    cleaned_price_text = (
        price_text
        .str.replace(
            r"(?i)inr|rs\.?|₹|,",
            "",
            regex=True,
        )
        .str.strip()
    )

    sales_data["price_inr"] = pd.to_numeric(
        cleaned_price_text,
        errors="raise",
    ).astype("int64")

    print_dataset_status(
        "After Rule 3 - Create price_inr",
        sales_data,
    )

    # --------------------------------------------------
    # Rule 4: units_sold greater than 1000
    # is considered a data-entry error.
    #
    # Example:
    # 1500 -> NaN
    # 2500 -> NaN
    # --------------------------------------------------

    sales_data["units_sold"] = pd.to_numeric(
        sales_data["units_sold"],
        errors="coerce",
    )

    invalid_units_mask = sales_data["units_sold"] > 1000

    number_of_invalid_rows = int(
        invalid_units_mask.sum()
    )

    sales_data.loc[
        invalid_units_mask,
        "units_sold"
    ] = np.nan

    print_dataset_status(
        f"After Rule 4 - Blanked invalid units_sold "
        f"(count={number_of_invalid_rows})",
        sales_data,
    )

    # --------------------------------------------------
    # Rule 5: Keep missing values as missing
    # Never replace with 0
    # --------------------------------------------------

    total_missing_units = int(
        sales_data["units_sold"].isna().sum()
    )

    print_dataset_status(
        f"After Rule 5 - Total blank units_sold="
        f"{total_missing_units}",
        sales_data,
    )

    # Final columns required in output file
    cleaned_sales_data = sales_data[
        [
            "sale_date",
            "sku_id",
            "units_sold",
            "price_inr",
        ]
    ]

    # Save clean dataset
    cleaned_sales_data.to_csv(
        output_file,
        index=False,
    )

    print(
        f"Saved cleaned file: {output_file} "
        f"({len(cleaned_sales_data)} rows)"
    )

    return cleaned_sales_data


if __name__ == "__main__":
    clean_daily_sales()
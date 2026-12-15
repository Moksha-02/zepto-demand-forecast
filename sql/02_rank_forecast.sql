-- B3: Top 3 SKUs per category by 4-week INR value and share of category 4-week value
WITH sku_4w AS (
    SELECT
        f.sku_id,
        m.sku_name,
        m.category,
        SUM(f.forecast_units) AS four_week_units,
        SUM(f.value_inr) AS four_week_value_inr
    FROM forecast_next4w AS f
    INNER JOIN sku_master AS m
        ON f.sku_id = m.sku_id
    GROUP BY
        f.sku_id,
        m.sku_name,
        m.category
),
ranked AS (
    SELECT
        category,
        sku_id,
        sku_name,
        ROUND(four_week_units, 2) AS four_week_units,
        ROUND(four_week_value_inr, 2) AS four_week_value_inr,
        ROUND(SUM(four_week_value_inr) OVER (PARTITION BY category), 2) AS category_4w_value_inr,
        ROUND(
            100.0 * four_week_value_inr / NULLIF(SUM(four_week_value_inr) OVER (PARTITION BY category), 0),
            2
        ) AS share_pct,
        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY four_week_value_inr DESC, sku_id ASC
        ) AS rank_in_category
    FROM sku_4w
)
SELECT
    category,
    rank_in_category,
    sku_id,
    sku_name,
    four_week_units,
    four_week_value_inr,
    category_4w_value_inr,
    share_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY
    category ASC,
    rank_in_category ASC;
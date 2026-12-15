WITH base AS (
    SELECT
        m.category,
        AVG(w.weekly_units) AS base_units
    FROM weekly_demand AS w
    INNER JOIN sku_master AS m
        ON w.sku_id = m.sku_id
    WHERE w.week_no BETWEEN 83 AND 94
      AND w.is_festive_week = 0
    GROUP BY m.category
),
diwali_2024 AS (
    SELECT
        m.category,
        SUM(w.weekly_units) AS diwali_week_units
    FROM weekly_demand AS w
    INNER JOIN sku_master AS m
        ON w.sku_id = m.sku_id
    WHERE w.week_no = 95
    GROUP BY m.category
)
SELECT
    d.category,
    ROUND(d.diwali_week_units, 2) AS diwali_week_units,
    ROUND(b.base_units, 2) AS base_units,
    ROUND(d.diwali_week_units / b.base_units, 2) AS uplift
FROM diwali_2024 AS d
INNER JOIN base AS b
    ON d.category = b.category
ORDER BY d.category;
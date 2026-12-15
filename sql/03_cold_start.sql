-- E3(a): SKUs with fewer than 4 non-festive weeks in weeks 133 to 144
WITH all_skus AS (
    SELECT
        sku_id,
        sku_name,
        category,
        launch_date
    FROM sku_master
),
non_festive_counts AS (
    SELECT
        w.sku_id,
        COUNT(*) AS non_festive_weeks_133_144
    FROM weekly_demand AS w
    WHERE w.week_no BETWEEN 133 AND 144
      AND w.is_festive_week = 0
      AND w.weekly_units IS NOT NULL
    GROUP BY w.sku_id
)
SELECT
    s.sku_id,
    s.sku_name,
    s.category,
    s.launch_date,
    COALESCE(n.non_festive_weeks_133_144, 0) AS non_festive_weeks_133_144
FROM all_skus AS s
LEFT JOIN non_festive_counts AS n
    ON s.sku_id = n.sku_id
WHERE COALESCE(n.non_festive_weeks_133_144, 0) < 4
ORDER BY s.sku_id;
SELECT
    sales.sku_id,
    cal.week_no,
    cal.week_start,
    cal.is_festive_week,
    NULLIF(cal.festival_label, '') AS festival_label,
    AVG(sales.units_sold) * 7 AS weekly_units,
    MAX(sales.price_inr) AS price_inr
FROM clean_daily_sales sales
JOIN calendar cal
    ON sales.sale_date = cal.date
GROUP BY
    sales.sku_id,
    cal.week_no,
    cal.week_start,
    cal.is_festive_week,
    NULLIF(cal.festival_label, '')
ORDER BY
    sales.sku_id,
    cal.week_no;
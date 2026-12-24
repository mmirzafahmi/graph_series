-- Question 3: monthly revenue per store, and the change from the month before
WITH monthly AS (
    SELECT
        store_id,
        date_trunc('month', order_date) AS month,
        sum(total) AS revenue
    FROM orders
    GROUP BY 1, 2
)
SELECT
    store_id,
    month,
    revenue,
    revenue - lag(revenue) OVER (PARTITION BY store_id ORDER BY month) AS change
FROM monthly
ORDER BY store_id, month;

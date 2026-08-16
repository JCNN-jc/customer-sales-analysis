-- ROW_NUMBER gives each order a sequence number for the same customer.
WITH ranked_orders AS (
    SELECT
        order_id,
        user_id,
        order_date,
        revenue,
        ROW_NUMBER() OVER (
            PARTITION BY user_id
            ORDER BY order_date, order_id
        ) AS order_number
    FROM orders
)
SELECT
    CASE
        WHEN order_number = 1 THEN 'new_customer_order'
        ELSE 'returning_customer_order'
    END AS customer_order_type,
    COUNT(*) AS orders,
    ROUND(SUM(revenue), 2) AS revenue
FROM ranked_orders
GROUP BY customer_order_type
ORDER BY orders DESC;

-- Repeat purchase rate among customers who placed at least one order.
WITH customer_orders AS (
    SELECT
        user_id,
        COUNT(*) AS order_count
    FROM orders
    GROUP BY user_id
)
SELECT
    COUNT(*) AS purchasing_customers,
    SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS repeat_purchase_rate_pct
FROM customer_orders;

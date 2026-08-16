-- 1. Overall business KPIs
SELECT
    ROUND(SUM(revenue), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(revenue), 2) AS average_order_value
FROM orders;

-- 2. Monthly revenue and orders
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    ROUND(SUM(revenue), 2) AS revenue,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(revenue), 2) AS aov
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- 3. Product category performance
SELECT
    product_category,
    ROUND(SUM(revenue), 2) AS revenue,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(revenue), 2) AS aov
FROM orders
GROUP BY product_category
HAVING COUNT(DISTINCT order_id) >= 20
ORDER BY revenue DESC;

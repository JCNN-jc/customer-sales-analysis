-- Revenue by device
SELECT
    u.device,
    COUNT(DISTINCT o.order_id) AS orders,
    COUNT(DISTINCT o.user_id) AS customers,
    ROUND(SUM(o.revenue), 2) AS revenue,
    ROUND(AVG(o.revenue), 2) AS aov
FROM orders o
INNER JOIN users u
    ON o.user_id = u.user_id
GROUP BY u.device
ORDER BY revenue DESC;

-- Revenue by acquisition channel
SELECT
    u.acquisition_channel,
    COUNT(DISTINCT u.user_id) AS users,
    COUNT(DISTINCT o.user_id) AS purchasing_users,
    ROUND(SUM(COALESCE(o.revenue, 0)), 2) AS revenue
FROM users u
LEFT JOIN orders o
    ON u.user_id = o.user_id
GROUP BY u.acquisition_channel
ORDER BY revenue DESC;

-- Revenue by country
SELECT
    u.country,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(o.revenue), 2) AS revenue
FROM orders o
INNER JOIN users u
    ON o.user_id = u.user_id
GROUP BY u.country
ORDER BY revenue DESC;

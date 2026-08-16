-- Overall user funnel.
WITH user_funnel AS (
    SELECT
        user_id,
        MAX(CASE WHEN event_type = 'view_product' THEN 1 ELSE 0 END) AS viewed,
        MAX(CASE WHEN event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS added_to_cart,
        MAX(CASE WHEN event_type = 'checkout' THEN 1 ELSE 0 END) AS checked_out,
        MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchased
    FROM events
    GROUP BY user_id
)
SELECT
    SUM(viewed) AS view_users,
    SUM(added_to_cart) AS cart_users,
    SUM(checked_out) AS checkout_users,
    SUM(purchased) AS purchase_users,
    ROUND(100.0 * SUM(added_to_cart) / SUM(viewed), 2) AS view_to_cart_pct,
    ROUND(100.0 * SUM(checked_out) / SUM(added_to_cart), 2) AS cart_to_checkout_pct,
    ROUND(100.0 * SUM(purchased) / SUM(checked_out), 2) AS checkout_to_purchase_pct,
    ROUND(100.0 * SUM(purchased) / SUM(viewed), 2) AS overall_conversion_pct
FROM user_funnel;

-- Funnel by device.
WITH user_funnel AS (
    SELECT
        user_id,
        MAX(CASE WHEN event_type = 'view_product' THEN 1 ELSE 0 END) AS viewed,
        MAX(CASE WHEN event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS added_to_cart,
        MAX(CASE WHEN event_type = 'checkout' THEN 1 ELSE 0 END) AS checked_out,
        MAX(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchased
    FROM events
    GROUP BY user_id
)
SELECT
    u.device,
    SUM(f.viewed) AS view_users,
    SUM(f.added_to_cart) AS cart_users,
    SUM(f.checked_out) AS checkout_users,
    SUM(f.purchased) AS purchase_users,
    ROUND(100.0 * SUM(f.checked_out) / SUM(f.added_to_cart), 2) AS cart_to_checkout_pct,
    ROUND(100.0 * SUM(f.purchased) / SUM(f.viewed), 2) AS overall_conversion_pct
FROM user_funnel f
INNER JOIN users u
    ON f.user_id = u.user_id
GROUP BY u.device
ORDER BY overall_conversion_pct DESC;

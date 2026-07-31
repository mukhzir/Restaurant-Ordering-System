-- Query 1: Show all available menu items.
SELECT item_id, item_name, category, price
FROM menu_item
WHERE available = TRUE
ORDER BY category, item_name;

-- Query 2: Show customers and the menu items they ordered.
-- This query uses all four tables.
SELECT
    co.order_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    mi.item_name,
    oi.quantity,
    oi.price_at_order,
    co.order_date
FROM customer c
JOIN customer_order co ON c.customer_id = co.customer_id
JOIN order_item oi ON co.order_id = oi.order_id
JOIN menu_item mi ON oi.item_id = mi.item_id
ORDER BY co.order_id, mi.item_name;

-- Query 3: Show total quantity sold and sales for each menu item.
SELECT
    mi.item_name,
    SUM(oi.quantity) AS quantity_sold,
    SUM(oi.quantity * oi.price_at_order) AS total_sales
FROM menu_item mi
JOIN order_item oi ON mi.item_id = oi.item_id
GROUP BY mi.item_id, mi.item_name
ORDER BY total_sales DESC;

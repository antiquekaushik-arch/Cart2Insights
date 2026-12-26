-- Cart2Insights
-- Data Quality and Database Validation

-- 1. Verify record counts across all nine tables

SELECT 'customers' AS table_name, COUNT(*) AS total_records FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'sellers', COUNT(*) FROM sellers
UNION ALL
SELECT 'reviews', COUNT(*) FROM reviews
UNION ALL
SELECT 'geolocation', COUNT(*) FROM geolocation
UNION ALL
SELECT 'category_translation', COUNT(*) FROM category_translation;


-- 2. Order status distribution

SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    ) AS percentage
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;


-- 3. Missing delivery information

SELECT
    order_status,
    COUNT(*) AS missing_delivery_dates
FROM orders
WHERE order_delivered_customer_date IS NULL
GROUP BY order_status;


-- 4. Duplicate review ID investigation

SELECT
    review_id,
    COUNT(*) AS occurrences
FROM reviews
GROUP BY review_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;


-- 5. Timestamp anomaly investigation

SELECT
    COUNT(*) FILTER (
        WHERE order_approved_at <
              order_purchase_timestamp
    ) AS approval_before_purchase,

    COUNT(*) FILTER (
        WHERE order_delivered_carrier_date <
              order_approved_at
    ) AS carrier_before_approval,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date <
              order_delivered_carrier_date
    ) AS customer_before_carrier

FROM orders;


-- 6. Missing product measurements

SELECT
    COUNT(*) FILTER (
        WHERE product_weight_g IS NULL
    ) AS missing_weight,

    COUNT(*) FILTER (
        WHERE product_length_cm IS NULL
    ) AS missing_length,

    COUNT(*) FILTER (
        WHERE product_height_cm IS NULL
    ) AS missing_height,

    COUNT(*) FILTER (
        WHERE product_width_cm IS NULL
    ) AS missing_width

FROM products;


-- 7. Unmatched product categories

SELECT
    p.product_category_name,
    COUNT(*) AS unmatched_products
FROM products p
LEFT JOIN category_translation ct
    ON p.product_category_name =
       ct.product_category_name
WHERE p.product_category_name IS NOT NULL
    AND ct.product_category_name IS NULL
GROUP BY p.product_category_name
ORDER BY unmatched_products DESC;


-- 8. Verify database constraints

SELECT
    table_name,
    constraint_name,
    constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'public'
AND constraint_type IN (
    'PRIMARY KEY',
    'FOREIGN KEY'
)
ORDER BY constraint_type, table_name;


-- 9. Foreign key integrity validation

SELECT
    'order_items - orders' AS relationship,
    COUNT(*) AS orphan_records
FROM order_items oi
LEFT JOIN orders o ON oi.order_id = o.order_id
WHERE oi.order_id IS NOT NULL
AND o.order_id IS NULL

UNION ALL

SELECT 'order_items - products', COUNT(*)
FROM order_items oi
LEFT JOIN products p ON oi.product_id = p.product_id
WHERE oi.product_id IS NOT NULL
AND p.product_id IS NULL

UNION ALL

SELECT 'order_items - sellers', COUNT(*)
FROM order_items oi
LEFT JOIN sellers s ON oi.seller_id = s.seller_id
WHERE oi.seller_id IS NOT NULL
AND s.seller_id IS NULL

UNION ALL

SELECT 'payments - orders', COUNT(*)
FROM payments p
LEFT JOIN orders o ON p.order_id = o.order_id
WHERE p.order_id IS NOT NULL
AND o.order_id IS NULL

UNION ALL

SELECT 'reviews - orders', COUNT(*)
FROM reviews r
LEFT JOIN orders o ON r.order_id = o.order_id
WHERE r.order_id IS NOT NULL
AND o.order_id IS NULL;
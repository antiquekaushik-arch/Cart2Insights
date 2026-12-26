
-- Cart2Insights
-- SQL Business Performance Analysis


-- 1. BUSINESS OVERVIEW

SELECT
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    SUM(oi.price) AS product_revenue,
    SUM(oi.freight_value) AS total_freight,
    SUM(oi.price + oi.freight_value) AS total_order_value,
    ROUND(
        SUM(oi.price + oi.freight_value)::NUMERIC /
        NULLIF(COUNT(DISTINCT o.order_id), 0), 2
    ) AS average_order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered';


-- 2. MONTHLY REVENUE TREND

SELECT
    TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY 1;


-- 3. MONTH-OVER-MONTH REVENUE GROWTH
-- CTE and Window Function

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)
            AS month,
        SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
),
calendar AS (
    SELECT GENERATE_SERIES(
        MIN(month), MAX(month), INTERVAL '1 month'
    ) AS month
    FROM monthly_sales
),
complete_months AS (
    SELECT
        c.month,
        COALESCE(m.revenue, 0) AS revenue
    FROM calendar c
    LEFT JOIN monthly_sales m ON c.month = m.month
),
growth AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (ORDER BY month)
            AS previous_revenue
    FROM complete_months
)
SELECT
    month,
    revenue,
    previous_revenue,
    ROUND(
        ((revenue - previous_revenue) * 100.0 /
        NULLIF(previous_revenue, 0))::NUMERIC, 2
    ) AS growth_percentage
FROM growth
ORDER BY month;


-- 4. TOP PRODUCT CATEGORIES

SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS category,
    COUNT(*) AS items_sold,
    SUM(oi.price) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY revenue DESC
LIMIT 15;


-- 5. TOP SELLING PRODUCTS

SELECT
    oi.product_id,
    COUNT(*) AS items_sold,
    SUM(oi.price) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY oi.product_id
ORDER BY items_sold DESC
LIMIT 10;


-- 6. CUSTOMER DISTRIBUTION

SELECT
    customer_state,
    COUNT(DISTINCT customer_unique_id) AS unique_customers
FROM customers
GROUP BY customer_state
ORDER BY unique_customers DESC;


-- 7. REPEAT CUSTOMER ANALYSIS

WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE
        WHEN order_count > 1 THEN 'Repeat Customer'
        ELSE 'Single-Order Customer'
    END AS customer_type,
    COUNT(*) AS total_customers
FROM customer_orders
GROUP BY 1;


-- 8. TOP CUSTOMERS BY SPENDING

SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price + oi.freight_value) AS total_spending
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
ORDER BY total_spending DESC
LIMIT 20;


-- 9. TOP SELLERS WITH REVENUE RANKING

WITH seller_sales AS (
    SELECT
        oi.seller_id,
        SUM(oi.price) AS revenue,
        COUNT(DISTINCT oi.order_id) AS total_orders
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
)
SELECT
    seller_id,
    revenue,
    total_orders,
    DENSE_RANK() OVER (
        ORDER BY revenue DESC
    ) AS seller_rank
FROM seller_sales
ORDER BY seller_rank
LIMIT 20;


-- 10. ABOVE-AVERAGE SELLER REVENUE
-- Subquery

WITH seller_sales AS (
    SELECT
        oi.seller_id,
        SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id
)
SELECT seller_id, revenue
FROM seller_sales
WHERE revenue > (
    SELECT AVG(revenue)
    FROM seller_sales
)
ORDER BY revenue DESC;


-- 11. PAYMENT METHOD ANALYSIS

SELECT
    payment_type,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT order_id) AS unique_orders,
    SUM(payment_value) AS total_payment,
    ROUND(AVG(payment_value)::NUMERIC, 2)
        AS average_payment
FROM payments
GROUP BY payment_type
ORDER BY total_payment DESC;


-- 12. DELIVERY PERFORMANCE

WITH delivery AS (
    SELECT
        order_id,
        CASE
            WHEN order_delivered_customer_date::DATE
                <= order_estimated_delivery_date::DATE
            THEN 'On Time'
            ELSE 'Delayed'
        END AS delivery_status
    FROM orders
    WHERE order_status = 'delivered'
    AND order_delivered_customer_date IS NOT NULL
    AND order_estimated_delivery_date IS NOT NULL
    AND order_delivered_customer_date
        >= order_purchase_timestamp
)
SELECT
    delivery_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (), 2
    ) AS percentage
FROM delivery
GROUP BY delivery_status;


-- 13. AVERAGE DELIVERY TIME BY STATE

SELECT
    c.customer_state,
    COUNT(*) AS delivered_orders,
    ROUND(
        AVG(
            o.order_delivered_customer_date::DATE -
            o.order_purchase_timestamp::DATE
        ), 2
    ) AS average_delivery_days
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
AND o.order_delivered_customer_date IS NOT NULL
AND o.order_delivered_customer_date
    >= o.order_purchase_timestamp
GROUP BY c.customer_state
ORDER BY average_delivery_days DESC;


-- 14. REVIEW SCORE DISTRIBUTION

SELECT
    review_score,
    COUNT(*) AS total_reviews,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (), 2
    ) AS percentage
FROM reviews
GROUP BY review_score
ORDER BY review_score;


-- 15. DELIVERY PERFORMANCE VS CUSTOMER RATING

WITH order_reviews AS (
    SELECT
        order_id,
        AVG(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
)
SELECT
    CASE
        WHEN o.order_delivered_customer_date::DATE
            <= o.order_estimated_delivery_date::DATE
        THEN 'On Time'
        ELSE 'Delayed'
    END AS delivery_status,
    COUNT(*) AS reviewed_orders,
    ROUND(AVG(r.review_score)::NUMERIC, 2)
        AS average_rating
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
AND o.order_delivered_customer_date IS NOT NULL
AND o.order_estimated_delivery_date IS NOT NULL
AND o.order_delivered_customer_date
    >= o.order_purchase_timestamp
GROUP BY 1;


-- 16. MONTHLY CANCELLATION RATE

SELECT
    TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS month,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE order_status = 'canceled'
    ) AS cancelled_orders,
    ROUND(
        COUNT(*) FILTER (
            WHERE order_status = 'canceled'
        ) * 100.0 / COUNT(*), 2
    ) AS cancellation_rate
FROM orders
GROUP BY 1
ORDER BY 1;


-- 17. SALES PERFORMANCE BY LOCATION

SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price) AS revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY revenue DESC;


-- 18. HIGH-VOLUME SELLERS
-- HAVING Clause

SELECT
    oi.seller_id,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    SUM(oi.price) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY oi.seller_id
HAVING COUNT(DISTINCT oi.order_id) >= 100
ORDER BY revenue DESC;

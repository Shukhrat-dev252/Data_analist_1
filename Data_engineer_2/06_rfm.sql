USE olist;

DROP TABLE IF EXISTS rfm;

CREATE TABLE rfm AS
WITH base AS (
    SELECT
        c.customer_unique_id,
        MAX(o.order_purchase_timestamp) AS last_order,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.price) AS monetary
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
ref AS (
    SELECT MAX(order_purchase_timestamp) AS max_date FROM orders
)
SELECT
    b.customer_unique_id,
    DATEDIFF(r.max_date, b.last_order) AS recency,
    b.frequency,
    ROUND(b.monetary, 2) AS monetary
FROM base b
CROSS JOIN ref r;
SELECT
    frequency,
    COUNT(*) AS customers,
    ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 1) AS pct
FROM rfm
GROUP BY frequency
ORDER BY frequency;
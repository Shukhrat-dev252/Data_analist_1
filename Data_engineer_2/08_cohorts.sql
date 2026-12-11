USE olist;

WITH orders_c AS (
    SELECT
        c.customer_unique_id,
        CAST(DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m-01') AS DATE) AS order_month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
),
cohort AS (
    SELECT customer_unique_id, MIN(order_month) AS cohort_month
    FROM orders_c
    GROUP BY customer_unique_id
),
activity AS (
    SELECT DISTINCT
        oc.customer_unique_id,
        ch.cohort_month,
        TIMESTAMPDIFF(MONTH, ch.cohort_month, oc.order_month) AS month_number
    FROM orders_c oc
    JOIN cohort ch ON ch.customer_unique_id = oc.customer_unique_id
)
SELECT
    DATE_FORMAT(cohort_month, '%Y-%m') AS cohort,
    COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END) AS cohort_size,
    ROUND(COUNT(DISTINCT CASE WHEN month_number = 1 THEN customer_unique_id END) * 100
          / COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END), 2) AS m1_pct,
    ROUND(COUNT(DISTINCT CASE WHEN month_number = 2 THEN customer_unique_id END) * 100
          / COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END), 2) AS m2_pct,
    ROUND(COUNT(DISTINCT CASE WHEN month_number = 3 THEN customer_unique_id END) * 100
          / COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END), 2) AS m3_pct,
    ROUND(COUNT(DISTINCT CASE WHEN month_number = 6 THEN customer_unique_id END) * 100
          / COUNT(DISTINCT CASE WHEN month_number = 0 THEN customer_unique_id END), 2) AS m6_pct
FROM activity
WHERE cohort_month BETWEEN '2017-01-01' AND '2018-02-01'
GROUP BY cohort_month
ORDER BY cohort_month;
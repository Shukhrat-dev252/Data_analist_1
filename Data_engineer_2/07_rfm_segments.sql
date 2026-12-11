USE olist;

DROP TABLE IF EXISTS rfm_segments;

CREATE TABLE rfm_segments AS
WITH scored AS (
    SELECT
        customer_unique_id,
        recency,
        frequency,
        monetary,
        NTILE(4) OVER (ORDER BY recency DESC) AS r_score,  -- 4 = недавно купил
        NTILE(4) OVER (ORDER BY monetary)     AS m_score   -- 4 = много потратил
    FROM rfm
)
SELECT
    *,
    CASE
        WHEN frequency >= 2 AND r_score >= 3 THEN '1. Repeat - active'
        WHEN frequency >= 2 AND r_score <= 2 THEN '2. Repeat - lapsed'
        WHEN r_score >= 3 AND m_score >= 3   THEN '3. New - high value'
        WHEN r_score >= 3 AND m_score <= 2   THEN '4. New - low value'
        WHEN m_score >= 3                    THEN '5. At risk - high value'
        ELSE                                      '6. Lost - low value'
    END AS segment
FROM scored;

SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(COUNT(*) * 100 / SUM(COUNT(*)) OVER (), 1) AS customers_pct,
    ROUND(SUM(monetary), 0) AS revenue,
    ROUND(SUM(monetary) * 100 / SUM(SUM(monetary)) OVER (), 1) AS revenue_pct,
    ROUND(AVG(monetary), 2) AS avg_spend,
    ROUND(AVG(recency)) AS avg_recency_days
FROM rfm_segments
GROUP BY segment
ORDER BY segment;
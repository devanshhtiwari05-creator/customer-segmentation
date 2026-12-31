DROP VIEW IF EXISTS rfm;
CREATE VIEW rfm AS
WITH snap AS (
  SELECT date(MAX(invoice_date), '+1 day') AS snapshot FROM sales
),
base AS (
  SELECT customer_id,
         CAST(julianday(snapshot) - julianday(date(MAX(invoice_date))) AS INTEGER) AS recency,
         COUNT(DISTINCT invoice) AS frequency,
         ROUND(SUM(revenue), 2) AS monetary
  FROM sales CROSS JOIN snap
  GROUP BY customer_id
)
SELECT *,
  NTILE(5) OVER (ORDER BY recency DESC, customer_id) AS r_score,
  NTILE(5) OVER (ORDER BY frequency, customer_id) AS f_score,
  NTILE(5) OVER (ORDER BY monetary, customer_id) AS m_score
FROM base;

DROP VIEW IF EXISTS retention;
CREATE VIEW retention AS
WITH first_buy AS (
  SELECT customer_id, strftime('%Y-%m-01', MIN(invoice_date)) AS cohort_month
  FROM sales GROUP BY customer_id
),
activity AS (
  SELECT DISTINCT customer_id, strftime('%Y-%m-01', invoice_date) AS month
  FROM sales
),
counts AS (
  SELECT cohort_month,
    (strftime('%Y', month) - strftime('%Y', cohort_month)) * 12
    + (strftime('%m', month) - strftime('%m', cohort_month)) AS month_index,
    COUNT(*) AS active
  FROM activity JOIN first_buy USING (customer_id)
  GROUP BY 1, 2
)
SELECT cohort_month, month_index, active,
  ROUND(1.0 * active / FIRST_VALUE(active) OVER
        (PARTITION BY cohort_month ORDER BY month_index), 4) AS retention_rate
FROM counts;
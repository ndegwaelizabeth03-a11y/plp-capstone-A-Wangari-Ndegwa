-- name: monthly_growth
-- Q1. How is net revenue changing month to month? (window function: LAG)
-- Note: the final month may be incomplete; do not read it as a fall.
WITH m AS (
  SELECT strftime('%Y-%m', invoicedate) AS month, SUM(revenue) AS net_revenue
  FROM sales GROUP BY month
)
SELECT month, ROUND(net_revenue, 2) AS net_revenue,
       ROUND(100.0 * (net_revenue / LAG(net_revenue) OVER (ORDER BY month) - 1), 1) AS growth_pct
FROM m ORDER BY month;

-- name: top_products
-- Q2. Which products earn the most? (JOIN)
SELECT p.stockcode, p.description, ROUND(SUM(s.revenue), 2) AS net_revenue
FROM sales s JOIN products p ON p.stockcode = s.stockcode
GROUP BY p.stockcode, p.description ORDER BY net_revenue DESC LIMIT 10;

-- name: key_markets
-- Q3. Which markets have enough customers to target? (GROUP BY with HAVING)
SELECT country, COUNT(DISTINCT customer_id) AS customers, ROUND(SUM(revenue), 2) AS net_revenue
FROM sales GROUP BY country
HAVING COUNT(DISTINCT customer_id) >= 10
ORDER BY net_revenue DESC;

-- name: top_product_per_market
-- Q4. What sells best in each sizeable market? (window function: RANK)
WITH t AS (
  SELECT s.country, p.description, SUM(s.revenue) AS net_revenue,
         RANK() OVER (PARTITION BY s.country ORDER BY SUM(s.revenue) DESC) AS rnk
  FROM sales s JOIN products p ON p.stockcode = s.stockcode
  WHERE s.country IN (SELECT country FROM sales GROUP BY country HAVING COUNT(DISTINCT customer_id) >= 10)
  GROUP BY s.country, p.description
)
SELECT country, description, ROUND(net_revenue, 2) AS net_revenue FROM t WHERE rnk = 1;

-- name: customer_concentration
-- Q5. How much revenue comes from the top 20% of identified customers? (window function: NTILE)
WITH c AS (
  SELECT customer_id, SUM(revenue) AS spend FROM sales
  WHERE customer_id IS NOT NULL GROUP BY customer_id
), b AS (
  SELECT spend, NTILE(5) OVER (ORDER BY spend DESC) AS fifth FROM c
)
SELECT ROUND(100.0 * SUM(CASE WHEN fifth = 1 THEN spend ELSE 0 END) / SUM(spend), 1) AS top20_share_pct FROM b;

SELECT system, AVG(COALESCE(issued_pct, preview_pct, 0)) AS utilization
FROM orders
GROUP BY system;

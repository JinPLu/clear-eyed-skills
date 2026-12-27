SELECT machine, AVG(hits) AS percent
FROM shift JOIN journal USING (ticket) JOIN bench USING (file)
WHERE event = 'A'
GROUP BY machine;

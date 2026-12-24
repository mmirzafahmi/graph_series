-- Question 1: who did Ayu bring in, within three referrals?
WITH RECURSIVE network AS (
    SELECT referred_id AS customer_id, 1 AS steps
    FROM referrals
    WHERE referrer_id = 'C0001'

    UNION ALL

    SELECT r.referred_id, n.steps + 1
    FROM network AS n
    JOIN referrals AS r ON r.referrer_id = n.customer_id
    WHERE n.steps < 3
)
SELECT c.customer_id, c.name, n.steps
FROM network AS n
JOIN customers AS c USING (customer_id)
ORDER BY n.steps, c.customer_id;

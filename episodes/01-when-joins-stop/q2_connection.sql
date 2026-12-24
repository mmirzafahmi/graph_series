-- Question 2: how are Ayu and Bima connected?
WITH RECURSIVE edges AS (
    -- every link, listed in both directions
    SELECT referrer_id AS a, referred_id AS b FROM referrals
    UNION ALL
    SELECT referred_id, referrer_id FROM referrals
    UNION ALL
    SELECT customer_id, device_id FROM customer_devices
    UNION ALL
    SELECT device_id, customer_id FROM customer_devices
),
walk AS (
    SELECT 'C0001' AS node, ['C0001'] AS path, 0 AS steps

    UNION ALL

    SELECT e.b, list_append(w.path, e.b), w.steps + 1
    FROM walk AS w
    JOIN edges AS e ON e.a = w.node
    WHERE w.steps < 8
      AND w.node <> 'C0030'                 -- stop once we arrive
      AND NOT list_contains(w.path, e.b)    -- do not walk in circles
)
SELECT steps, array_to_string(path, ' > ') AS path
FROM walk
WHERE node = 'C0030'
ORDER BY steps
LIMIT 1;

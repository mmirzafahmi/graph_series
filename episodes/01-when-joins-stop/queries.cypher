// Question 1: who did Ayu bring in, within three referrals?
MATCH p = (ayu:Customer {id: 'C0001'})-[:REFERRED]->{1,3}(c:Customer)
RETURN c.id, c.name, length(p) AS steps
ORDER BY steps, c.id;

// Question 1, as a picture
MATCH p = (ayu:Customer {id: 'C0001'})-[:REFERRED]->{1,3}(:Customer)
RETURN p;

// Question 2: how are Ayu and Bima connected?
MATCH p = SHORTEST 1
  (ayu:Customer {id: 'C0001'})
  -[:REFERRED|USED_DEVICE]-{1,8}
  (bima:Customer {id: 'C0030'})
RETURN p;

// Exercise: go to five referrals
MATCH p = (ayu:Customer {id: 'C0001'})-[:REFERRED]->{1,5}(c:Customer)
RETURN length(p) AS steps, count(*) AS customers
ORDER BY steps;

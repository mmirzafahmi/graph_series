// 1. One node per customer and per device
CREATE CONSTRAINT customer_id IF NOT EXISTS
FOR (c:Customer) REQUIRE c.id IS UNIQUE;

CREATE CONSTRAINT device_id IF NOT EXISTS
FOR (d:Device) REQUIRE d.id IS UNIQUE;

// 2. Customers become nodes
LOAD CSV WITH HEADERS FROM 'file:///sample/customers.csv' AS row
MERGE (c:Customer {id: row.customer_id})
SET c.name = row.name, c.signup_date = date(row.signup_date);

// 3. Referrals become relationships
LOAD CSV WITH HEADERS FROM 'file:///sample/referrals.csv' AS row
MATCH (referrer:Customer {id: row.referrer_id})
MATCH (referred:Customer {id: row.referred_id})
MERGE (referrer)-[r:REFERRED]->(referred)
SET r.on = date(row.referred_on);

// 4. Devices become nodes, linked to the customers who used them
LOAD CSV WITH HEADERS FROM 'file:///sample/customer_devices.csv' AS row
MATCH (c:Customer {id: row.customer_id})
MERGE (d:Device {id: row.device_id})
MERGE (c)-[:USED_DEVICE]->(d);

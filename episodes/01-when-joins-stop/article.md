# When a join stops being enough

*Graph analysis with Neo4j, episode 1 of 12. By Mirza Fahmi.*

Your coffee chain runs a referral program. A customer called Ayu keeps showing up in the reports, and someone asks: **who did she bring in, and who did they bring in, three steps out?**

You can answer that in SQL. Then comes the follow-up: **how is Ayu connected to Bima?** That one is where SQL starts to hurt.

In this episode you will start Neo4j, load a small sample, and answer both questions twice: once in SQL, once in Cypher, Neo4j's query language. You will also meet a third question that should stay in SQL.

**You need:** Docker, Python 3, everyday SQL, and the `graph_series` project folder. No graph knowledge.

## The one new idea

In a relational table, a link between two people is a value that appears in two places. To follow it, the database searches for the match. Every extra step is another join.

In a graph, the link is a stored thing with a name and a direction. To follow it, the database walks along it.

![A referral as two table rows, and as two arrows in a graph.](images/00-idea.svg)

Four words cover everything in this episode:

- **Node:** a thing, such as a customer or a device.
- **Label:** what kind of thing it is, such as `Customer`.
- **Relationship:** a named arrow between two nodes, such as `REFERRED`.
- **Property:** a value stored on either one, such as `name`.

## Step 1: Start Neo4j

The project's `docker-compose.yml` starts Neo4j Community Edition:

```yaml
services:
  neo4j:
    image: neo4j:2026.11.0
    container_name: graph-series
    ports:
      # 127.0.0.1 keeps the database reachable from this computer only.
      - "127.0.0.1:7474:7474"
      - "127.0.0.1:7687:7687"
    environment:
      # No password: fine for local sample data, never for anything else.
      NEO4J_AUTH: "none"
    volumes:
      - ./data:/import
      - neo4j-data:/data

volumes:
  neo4j-data:
```

Run this from the `graph_series` folder. The first run downloads the image.

```bash
docker compose up -d
```

Give it a few seconds, then open <http://localhost:7474>. Leave the password blank and select **Connect**.

![Neo4j Browser's connection screen. Leave the password empty for this local setup.](images/01-connect.png)

If the page does not open, run `docker compose ps -a`. An empty list means the container was never created, usually because the command ran in a different folder.

## Step 2: Load the sample

The sample has 1,000 invented customers, their referrals, and the phones they ordered from. Paste this script into the editor at the top of Neo4j Browser and select **Run**. It is saved as `load.cypher` in the episode folder.

```cypher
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
```

Each CSV row becomes a node or an arrow. `MERGE` means "find this, or create it", so running the script twice does no harm. Episode 3 covers loading properly.

![Five statements, five green ticks.](images/02-load.png)

Check what arrived:

```cypher
MATCH (n)
RETURN labels(n)[0] AS item, count(*) AS total
UNION ALL
MATCH ()-[r]->()
RETURN type(r) AS item, count(*) AS total;
```

![Your totals should match these exactly.](images/03-counts.png)

There are 1,041 `USED_DEVICE` arrows but only 1,000 devices, so some phones are shared. Remember that.

## Step 3: Who did Ayu bring in?

### In SQL

The number of steps can vary, so this needs a recursive query. It starts with the people Ayu referred, then keeps joining back to the referrals table.

```sql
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
```

The same CSV files run in DuckDB, with no server to set up:

```bash
pip install duckdb
python episodes/01-when-joins-stop/run_sql.py q1_referrals.sql
```

It returns 20 customers: 4 at one step, 7 at two, and 9 at three.

### In Cypher

```cypher
MATCH p = (ayu:Customer {id: 'C0001'})-[:REFERRED]->{1,3}(c:Customer)
RETURN c.id, c.name, length(p) AS steps
ORDER BY steps, c.id;
```

The first line is a drawing of the answer. Round brackets are nodes, and the arrow is a relationship. `{1,3}` means "follow this arrow one to three times".

![The first rows of the result: the same 20 customers, in the same order as the SQL.](images/04-q1-table.png)

Return the path itself, and Neo4j Browser draws it:

```cypher
MATCH p = (ayu:Customer {id: 'C0001'})-[:REFERRED]->{1,3}(:Customer)
RETURN p;
```

![Ayu is the node in the middle, with 20 customers around her. Zoom in to see names.](images/05-q1-graph.png)

So far this is a matter of taste. The SQL is longer, but it is ordinary SQL, and it works.

## Step 4: How is Ayu connected to Bima?

Bima (`C0030`) is not in Ayu's network. Nobody referred him, and he has his own small branch. Is there any link between them, through referrals **or** shared phones?

### In SQL

The question barely changed, but the query has to be rebuilt:

```sql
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
```

It now does three new jobs. It lists every link in both directions, it remembers the path so far, and it stops itself from walking in circles. The answer is one row:

```text
6 | C0001 > C0003 > C0008 > C0016 > D0016 > C0031 > C0030
```

### In Cypher

```cypher
MATCH p = SHORTEST 1
  (ayu:Customer {id: 'C0001'})
  -[:REFERRED|USED_DEVICE]-{1,8}
  (bima:Customer {id: 'C0030'})
RETURN p;
```

Three things changed from the first query. `REFERRED|USED_DEVICE` allows either kind of link. Dropping the arrowhead allows either direction. `SHORTEST 1` asks for one shortest path.

![Two separate referral branches, joined by one phone: D0016.](images/06-q2-path.png)

There it is. Olivia, in Ayu's network, and Bella, whom Bima referred, both ordered from phone `D0016`.

That is a lead, not a verdict. Siblings share phones too. Telling a family from a fraud ring is where this series is heading.

### What the follow-up cost

| | Question 1 | Question 2 |
| --- | --- | --- |
| SQL | 14 lines | 24 lines, rebuilt |
| Cypher | 3 lines | 5 lines, same shape |

This is the real argument for a graph. The follow-up question stays about as easy to ask as the first one.

## The trap: "graphs are faster"

Notice what that table does not show: speed. On a sample this small, both databases answer in a few milliseconds, so this episode proves nothing about performance.

And plenty of questions have no path in them at all. Take monthly revenue per store:

```sql
-- Question 3: monthly revenue per store, and the change from the month before
WITH monthly AS (
    SELECT
        store_id,
        date_trunc('month', order_date) AS month,
        sum(total) AS revenue
    FROM orders
    GROUP BY 1, 2
)
SELECT
    store_id,
    month,
    revenue,
    revenue - lag(revenue) OVER (PARTITION BY store_id ORDER BY month) AS change
FROM monthly
ORDER BY store_id, month;
```

```text
store_id | month   |  revenue |  change
S01      | 2026-01 |   394000 |
S01      | 2026-02 |  1094000 |  700000
S01      | 2026-03 |  2782000 | 1688000
```

Nothing here follows a link from one thing to the next. It scans rows, groups them and adds them up, which is what a warehouse is built for. Moving it to Neo4j would add a second system and gain nothing.

| Keep it in the warehouse when you | Try a graph when you |
| --- | --- |
| Sum, count or average many rows | Follow links from one thing to another |
| Compare periods or segments | Do not know how many steps it takes |
| Know every join in advance | Mix several kinds of link in one question |

## Your turn

1. Change question 1 to go **five** steps out, in both SQL and Cypher. How many customers are at each step?
2. In question 2, remove `USED_DEVICE` so that only referrals count. What comes back, and what does that tell you?

**Answers.** (1) 4, 7, 9, 5 and 3, so 28 in total. In each language you change one number. (2) Nothing comes back. Referrals alone never connect Ayu and Bima, so the shared phone is their only link.

When you are done, `docker compose down` stops Neo4j and keeps your data for next time.

## Next: from tables to a graph model

We turned customers and devices into nodes, and referrals into arrows, without saying why. Episode 2 takes the coffee chain's full schema and works through each choice: what becomes a node, what becomes a relationship, and what should stay a property.

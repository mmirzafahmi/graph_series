# Graph analysis with Neo4j: tutorial series curriculum

Dec 23, 2026 · @Mirza Fahmi

Twelve hands-on episodes take a SQL-fluent data person from their first Cypher query to a scheduled graph pipeline that flags fraud rings. Every episode works on the same synthetic coffee-chain dataset and ends with something that runs.

## Audience and outcomes

The series is for data engineers, analytics engineers and analysts who write SQL daily and have never used a graph database. Readers need SQL joins and window functions, basic Python, and Docker. No graph theory or machine learning is assumed.

By the end, a reader can:

- Decide whether a problem belongs in a graph or should stay in the warehouse
- Model relational tables as a property graph and load them idempotently
- Write Cypher for multi-hop, path and pattern questions
- Choose, run and sanity-check centrality, community, similarity and embedding algorithms
- Run graph scoring on a schedule and write the results back to the warehouse

## The running dataset

One fictional coffee chain supplies every example, so readers learn new techniques without learning a new domain. A seeded Python generator writes it as CSV files.

```mermaid
graph LR
  Customer -->|USED_DEVICE| Device
  Customer -->|PAID_WITH| Card
  Customer -->|REFERRED| Customer
  Customer -->|PLACED| Order
  Order -->|CONTAINS| Product
  Order -->|AT| Store
  Order -->|REDEEMED| Promo
  Store -->|ROAD| Store
```

Devices and cards are the two node types that fake accounts in one ring share.

The generator plants answers that readers can check their work against:

- **Fraud rings:** groups of fake accounts that share devices and cards to farm referral promos. Their labels sit in a separate file, first opened in episode 10.
- **A false lead:** in-store kiosks used by hundreds of honest customers, which makes naive clustering fail in episode 6.
- **Influencers:** a few customers who start long referral chains.
- **Product affinities:** items bought together more often than chance.

Proposed size is 10,000 customers, 150,000 orders, 60 products and 200 stores. Test that it runs comfortably on a laptop before fixing it.

## Series at a glance

Episodes 1–4 teach the database, 5–10 teach the analysis, and 11–12 put it to work. Each part builds on the one before and can be released as its own batch.

| # | Episode | Question it answers | Methods |
| --- | --- | --- | --- |
|  | **Part 1: Foundations** |  |  |
| 1 | When a join stops being enough | Who is within three referrals of this customer? | SQL recursion vs Cypher |
| 2 | From tables to a graph model | What becomes a node, a relationship or a property? | Property graph modelling |
| 3 | Loading data you can re-run | Can I load twice and get the same graph? | Constraints, `MERGE`, batched Python loads |
| 4 | Cypher for multi-hop questions | How are these two accounts connected? | Quantified paths, shortest path |
|  | **Part 2: Graph analysis** |  |  |
| 5 | Your first graph algorithm | Which products and devices have the most connections? | Projections, degree centrality |
| 6 | Finding communities | Which accounts belong together? | Weakly connected components, Louvain, Leiden |
| 7 | Finding who matters | Who drives referrals, and who bridges groups? | PageRank, betweenness |
| 8 | Similarity and recommendations | What should we suggest to this customer? | Node similarity, collaborative filtering |
| 9 | Weighted paths | What is the fastest restocking route between stores? | Dijkstra, Yen’s k-shortest paths |
| 10 | Embeddings as model features | Do graph features improve a fraud classifier? | FastRP, scikit-learn |
|  | **Part 3: Production** |  |  |
| 11 | Graph scoring as a pipeline | How do scores stay fresh in the warehouse? | Dagster, incremental load, write-back |
| 12 | Capstone: catch the fraud rings | Does the graph beat a good SQL rule? | Everything above, precision and recall |

## Part 1: Foundations

### 1. When a join stops being enough

- **Concepts:** nodes, relationships, traversal, and where a warehouse is still the better tool
- **Build:** start Neo4j in Docker, load a small sample, then answer the same three-hop referral question with a recursive SQL query and with Cypher
- **Exercise:** extend both versions to five hops and compare the code and the run time
- **Trap:** selling graphs as always faster. A daily revenue rollup belongs in SQL, and the episode shows one.

### 2. From tables to a graph model

- **Concepts:** labels, relationship types, direction, and modelling from the questions backwards
- **Build:** turn the coffee chain’s relational schema into the graph model above, one decision at a time
- **Exercise:** add loyalty tiers, and defend making them a property or a node
- **Trap:** copying the schema one-to-one, so that join tables become nodes nobody needs

### 3. Loading data you can re-run

- **Concepts:** uniqueness constraints, `MERGE` vs `CREATE`, batching, transactions
- **Build:** load the full dataset with `LOAD CSV`, then again with the Python driver and `UNWIND` batches
- **Exercise:** run the load twice and prove that node and relationship counts did not change
- **Trap:** calling `MERGE` on a whole pattern, which creates duplicate nodes when only part of it exists. Merge the nodes first, then the relationship.

### 4. Cypher for multi-hop questions

- **Concepts:** pattern matching, aggregation, quantified path patterns, shortest paths, reading a `PROFILE` plan
- **Build:** trace every connection between two suspicious accounts through devices, cards and referrals
- **Exercise:** find customers who share a device with someone they referred
- **Trap:** unbounded paths and multiplied rows. Cap the hops and check cardinality before aggregating.

## Part 2: Graph analysis

### 5. Your first graph algorithm

- **Concepts:** the Graph Data Science (GDS) library, in-memory projections, the stream, stats, mutate and write modes, memory estimates
- **Build:** project customers and devices, run degree centrality, and check the result against a plain Cypher count
- **Exercise:** project a weighted customer-to-product graph from orders
- **Trap:** forgetting that a projection is a snapshot. New data in the database does not appear until it is rebuilt.

### 6. Finding communities

- **Concepts:** weakly connected components vs modularity-based clustering, and what makes a community meaningful
- **Build:** group accounts by shared devices and cards, first with components, then with Louvain and Leiden
- **Exercise:** compare cluster sizes before and after removing kiosks
- **Trap:** the kiosk. One shared device joins hundreds of honest customers into a giant “ring”, so shared identifiers need filtering or down-weighting first.

### 7. Finding who matters

- **Concepts:** degree, PageRank and betweenness, and the different meaning of “important” in each
- **Build:** rank customers in the referral network three ways, then explain where the rankings disagree
- **Exercise:** approximate betweenness with sampling and measure how much the top 20 changes
- **Trap:** ignoring direction. PageRank rewards incoming links, so referrals must be reversed to credit the referrer.

### 8. Similarity and recommendations

- **Concepts:** bipartite graphs, Jaccard and overlap similarity, top-K limits
- **Build:** a “customers like you also bought” recommender using node similarity
- **Exercise:** hold out the last month of orders and compare hit rate against a plain bestseller list
- **Trap:** skipping the baseline. Popular products make almost any recommender look good.

### 9. Weighted paths

- **Concepts:** relationship weights, single shortest path, alternative routes
- **Build:** find the fastest restocking route between two stores, then the three best alternatives
- **Exercise:** close one road and re-route
- **Trap:** projecting roads as one-way. Each road is stored once, so it must be projected as undirected or valid routes disappear.

### 10. Embeddings as model features

- **Concepts:** what a node embedding captures, FastRP, joining graph features to tabular ones
- **Build:** train a fraud classifier in scikit-learn on tabular features, then add graph features and compare
- **Exercise:** find out which single graph feature helps most
- **Trap:** leakage. Members of one ring must never sit in both training and test sets, so split by ring rather than by customer.

## Part 3: Production

### 11. Graph scoring as a pipeline

- **Concepts:** the graph as a derived store, incremental loads, projection lifecycle, write-back, data checks
- **Build:** a Dagster job that syncs new orders from the warehouse, rebuilds projections, runs the algorithms and writes scores back as a table
- **Exercise:** add a check that fails the run when the largest cluster suddenly grows
- **Trap:** treating community IDs as stable keys. They can change between runs, so store a run ID or seed from the previous result.

### 12. Capstone: catch the fraud rings

- **Brief:** the finance team can review 50 accounts a week. Give them the right 50.
- **Build:** combine clusters, centrality and embeddings into one ranked list with a readable reason for each account
- **Compare:** score it against a strong SQL rule, such as “three or more accounts on one non-kiosk device”, using precision at 50 and recall
- **Deliver:** a short write-up that says whether the graph earned its extra infrastructure
- **Trap:** reporting accuracy. When few accounts are fraudulent, flagging nobody scores well.

## Stack and setup

Everything runs free on a laptop, with no cloud account. Pin the series to Neo4j 2026.12, the next long-term support (LTS) release, once it ships. The newest release found on 23 December 2026 was 2026.11.0, so draft on that.

| Component | Choice | Why |
| --- | --- | --- |
| Database | Neo4j Community, in Docker | One command to start |
| Algorithms | GDS plugin, same version line as Neo4j | Community includes every algorithm |
| Python access | Neo4j driver and the GDS Python client | Driver for loading, client for analysis |
| Warehouse | DuckDB | Local stand-in for BigQuery or ClickHouse |
| Orchestration | Dagster | Used in episode 11 only |
| Modelling | scikit-learn | Used in episodes 10 and 12 only |

Three setup rules avoid most reader problems:

- **Never use the `latest` image tag.** Neo4j and GDS versions must match, and [Neo4j’s Docker example](https://neo4j.com/docs/graph-data-science/current/installation/installation-docker/) uses `latest`.
- **Design for the free limits.** [GDS Community](https://neo4j.com/docs/graph-data-science/current/introduction/) is capped at 4 CPU cores and 3 stored models. Episode 10 trains outside Neo4j, so the model cap never applies.
- **Teach current path syntax.** Use [quantified path patterns](https://neo4j.com/docs/cypher-manual/current/patterns/variable-length-patterns/), and mention the older `*1..3` form once because readers will meet it elsewhere.

## Production plan

Build the dataset and the capstone before writing episode 1. If the planted rings turn out too easy or impossible to find, the generator changes, and every earlier episode changes with it.

1. Write the data generator and the Docker setup
2. Prototype episode 12 and tune the planted rings until the comparison with SQL is a fair fight
3. Write and publish Part 1, then check where readers get stuck
4. Write and publish Parts 2 and 3

For a shorter first release, publish episodes 1, 2, 3, 5, 6 and 12, with the capstone limited to clustering.

Each episode follows the same shape:

1. A business question, and the SQL answer where one exists
2. The one new idea, with a small drawing
3. The build, runnable from a clean checkout
4. A check against a planted answer or a plain query
5. The trap, shown failing and then fixed
6. The exercise, with its solution in the repo

Suggested repo layout:

```text
graph_series/
  README.md
  docker-compose.yml
  data/
    generate.py
    labels/            fraud labels, opened in episode 10
  common/              connection and loading helpers
  episodes/
    01-when-joins-stop/
      article.md
      notebook.ipynb
      solution.ipynb
    02-graph-model/
    ...
  pipeline/            Dagster project, episode 11
```

## Sources

- [Neo4j release notes](https://neo4j.com/release-notes/page/24/): current Neo4j and GDS versions
- [Aura release notes, November 2026](https://neo4j.com/release-notes/aura/neo4j-aura-database-november-2026/): 2026.12 named as the LTS release
- [GDS and Neo4j compatibility](https://neo4j.com/docs/graph-data-science/current/installation/supported-neo4j-versions/)
- [GDS introduction](https://neo4j.com/docs/graph-data-science/current/introduction/): Community and Enterprise limits
- [Betweenness centrality](https://neo4j.com/docs/graph-data-science/current/algorithms/betweenness-centrality/): cost and sampling, episode 7
- [Leiden](https://neo4j.com/docs/graph-data-science/current/algorithms/leiden/): undirected projection and seeding, episodes 6 and 11
- [FastRP](https://neo4j.com/docs/graph-data-science/current/machine-learning/node-embeddings/fastrp/): random seeds, episode 10

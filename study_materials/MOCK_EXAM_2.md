# DP-700 Mock Exam 2 — 50 Questions (All Three Pillars)
## Based on Will's course, Aleksi's playlist, and study session Q&A
## Target: 80%+ (40/50) to feel exam-ready

**Instructions:** Choose the BEST answer. Give all answers at once (e.g., "1-B, 2-A...").
Answers with explanations are at the bottom of the file.

---

# PILLAR 1: Implement & Manage an Analytics Solution (17 Questions)

---

### Q1. Spark Settings
A data engineering team wants to pre-install specific Python libraries and manage Spark settings in a way that supports CI/CD and deployment pipelines. What should they use?

A. Starter pool with workspace-level Spark settings
B. Custom Spark pool in workspace settings
C. A Fabric Environment item
D. Capacity-level Spark configuration

---

### Q2. Starter Pool
Which statement about the Fabric Starter Pool is TRUE?

A. You can change the node size from Medium to Large
B. Startup time is typically several minutes
C. It is shared across all workspaces on the same capacity
D. Node size is locked to Medium and cannot be changed

---

### Q3. Session Sharing
A data pipeline runs 10 notebooks sequentially. Each notebook currently starts a new Spark session, causing slow startup overhead. What should the engineer configure to share a single Spark session across all 10 notebook activities?

A. Enable High Concurrency in workspace settings
B. Assign the same session tag to all notebook activities in the pipeline
C. Use notebookutils.notebook.runMultiple() instead of pipeline
D. Set Reserve Maximum Cores to ON

---

### Q4. Domains
A Domain Administrator wants to access the data in a workspace that belongs to their domain. Can they?

A. Yes — Domain Admins have Viewer access to all workspaces in their domain
B. Yes — Domain Admins automatically get Contributor access
C. No — Domain Admin role does not grant workspace-level access
D. Yes — but only if the workspace is in the same capacity

---

### Q5. Git Integration
A workspace admin connects their workspace to an Azure DevOps repository and switches to a feature branch. What happens to other users in the workspace?

A. They continue working on the main branch
B. They are all switched to the feature branch — branch changes affect everyone
C. They see a prompt asking which branch they prefer
D. They are disconnected until the admin switches back

---

### Q6. What Gets Tracked in Git
Which of the following is tracked when a Fabric workspace is connected to Git?

A. Lakehouse table definitions and data
B. Data pipeline refresh schedules
C. Data warehouse structure (CREATE TABLE/VIEW statements)
D. Lakehouse file data

---

### Q7. Database Projects
In the SQL Database Project workflow for deploying warehouse changes, what artifact is created during the BUILD step?

A. A JSON deployment manifest
B. A DAC pack (.dacpac) file
C. A Docker container image
D. A Bicep template

---

### Q8. Deployment Pipelines
A data engineer deploys a Direct Lake semantic model from Development to Test. The semantic model still reads data from the Development Lakehouse. What did they forget?

A. To enable Git integration on the Test workspace
B. To configure a deployment rule redirecting the data source to the Test Lakehouse
C. To run OPTIMIZE on the Test Lakehouse tables
D. To refresh the semantic model after deployment

---

### Q9. Workspace Roles
Which TWO capabilities distinguish a Member from a Contributor in a Fabric workspace? (Choose 2)

A. Members can share items at the item level; Contributors cannot
B. Members can add other users and assign roles; Contributors cannot
C. Members can create and edit items; Contributors cannot
D. Members can view execution outputs; Contributors cannot

---

### Q10. Item-Level Sharing
A data engineer shares a warehouse with a user, ticking NO additional permission boxes. What can the user do?

A. Query all tables using T-SQL
B. Nothing — they can connect to the warehouse but cannot see any data
C. Read all underlying OneLake files
D. Build Power BI reports on the default semantic model

---

### Q11. Row-Level Security
Which step is NOT part of implementing Row-Level Security in a Fabric Data Warehouse?

A. Create a security schema
B. Create an inline table-valued function that filters by USER_NAME()
C. Create a security policy with ADD FILTER PREDICATE
D. Create an index on the filter column for performance

---

### Q12. Dynamic Data Masking
A data engineer needs to mask email addresses but the `email()` function always replaces the domain with `.com`. The original emails use `.org`. Which masking function should they use instead?

A. `default()`
B. `email()` with a domain parameter
C. `partial()` with appropriate prefix/suffix values
D. `random()`

---

### Q13. DDM Warning
Which statement about Dynamic Data Masking is TRUE?

A. DDM encrypts the underlying data at rest
B. Users cannot infer masked values through SQL queries
C. DDM should always be combined with RLS/CLS as it only masks the display
D. NULL values are masked as 'XXXX' by default

---

### Q14. Endorsement
A Fabric admin wants to label a Lakehouse as the core, authoritative source of customer data for the organization. Which endorsement should they apply?

A. Promoted
B. Certified
C. Master Data
D. Sensitivity Label: Highly Confidential

---

### Q15. OneLake Data Access Model
A data engineer enables the OneLake Data Access Model on a Lakehouse. What should they know?

A. It can be disabled if they change their mind later
B. It is a one-way door — once enabled, it cannot be disabled
C. It only protects tables, not files
D. It requires a Premium capacity

---

### Q16. Orchestration Patterns
A data pipeline needs to ingest data from 25 different tables. The engineer wants to avoid creating 25 separate Copy Data activities. What pattern should they use?

A. Create 25 separate pipelines, one per table
B. Metadata-driven pipeline with Lookup → For Each → Copy Data using dynamic content
C. Use Dataflow Gen2 with 25 queries
D. Create a notebook with 25 read/write statements

---

### Q17. Pipeline Conditions
In a data pipeline, an activity is connected to the next activity with an **On Completion** dependency. When will the next activity run?

A. Only when the previous activity succeeds
B. Only when the previous activity fails
C. When the previous activity completes, whether it succeeded OR failed
D. When the previous activity is skipped

---

# PILLAR 2: Ingest and Transform Data (17 Questions)

---

### Q18. Data Store Choice
A company needs to build a star schema with fact and dimension tables, support multi-table transactions, and serve as the gold layer for Power BI reports. Which data store should they choose?

A. Lakehouse
B. Warehouse
C. Eventhouse
D. SQL Database

---

### Q19. Data Store for Streaming
An IoT company streams millions of sensor readings per second and needs real-time dashboards with time-series analytics. Which data store is most appropriate?

A. Lakehouse
B. Warehouse
C. Eventhouse / KQL Database
D. Dataflow Gen2

---

### Q20. Write Operations
A data engineer wants to write transformed data into a Fabric Data Warehouse from a PySpark notebook. Is this possible?

A. Yes — use df.write.format("delta").saveAsTable("WarehouseTable")
B. Yes — but only if the warehouse is in the same workspace
C. No — you cannot write to a Warehouse from PySpark. Write to a Lakehouse instead.
D. Yes — use the JDBC connector

---

### Q21. COPY INTO
Which statement about the COPY INTO command in a Fabric Data Warehouse is TRUE?

A. It can ingest data from Amazon S3 buckets
B. It can ingest data from Lakehouse Files area
C. It is one of the fastest methods for loading data from ADLS Gen2
D. It supports incremental loading with MERGE semantics

---

### Q22. Primary Keys
A data engineer runs `CREATE TABLE Products (ID int PRIMARY KEY, Name varchar(50))` in a Fabric Warehouse. What happens?

A. The table is created with an enforced primary key
B. The table is created with a non-enforced primary key
C. The statement fails — PRIMARY KEY cannot be specified in CREATE TABLE in Fabric
D. The table is created but the PRIMARY KEY is silently ignored

---

### Q23. SCD Type 2
A customer moves to a new address. The company needs to keep the old address for historical reporting. Which SCD type should they implement?

A. SCD Type 0
B. SCD Type 1
C. SCD Type 2
D. SCD Type 3

---

### Q24. Shortcuts vs Mirroring
A data engineer needs to provide Fabric users access to data in an ADLS Gen2 storage account without copying the data. Which approach should they use?

A. Database mirroring
B. OneLake shortcut
C. Dataflow Gen2 with staging
D. Data Pipeline with scheduled refresh

---

### Q25. Mirroring
Which of the following is TRUE about database mirroring in Fabric?

A. Mirrored data can be edited and written back to the source database
B. Mirrored databases include views from the source system
C. Mirrored data is stored as Delta Parquet in OneLake and is read-only in Fabric
D. Mirroring only supports Azure SQL Database

---

### Q26. KQL Filtering
A KQL query needs to search a `Description` column for the term "error" across billions of rows. Which operator is MOST performant?

A. `| where Description contains "error"`
B. `| where Description has "error"`
C. `| where Description =~ "error"`
D. `| where Description startswith "error"`

---

### Q27. KQL Materialized Views
A data engineer creates a materialized view with `backfill = true` on a table with 500 million rows, but does NOT use the `async` keyword. What is likely to happen?

A. The view is created instantly with no historical data
B. The view creation may timeout or fail due to the large backfill
C. The view is created but cannot be queried for 24 hours
D. The system automatically adds async when it detects a large dataset

---

### Q28. OneLake Availability
A data engineer enables OneLake availability on a KQL database and then tries to rename a table. What happens?

A. The table is renamed in both the KQL database and OneLake
B. The rename succeeds in the KQL database but not in OneLake
C. The rename fails — table operations are blocked when OneLake availability is ON
D. The rename succeeds but requires a manual sync to OneLake

---

### Q29. Eventstream Manage Fields
A data engineer creates an eventstream with a Group By aggregation on a `fareAmount` column, but no aggregation columns are available in the dropdown. What is the most likely cause?

A. The KQL database is at capacity
B. The fareAmount column is still a string type — Manage Fields was not configured first
C. Group By only works with count(), not sum()
D. The eventstream is in edit mode, not live mode

---

### Q30. Window Types
A streaming analytics solution needs to calculate the average temperature every 5 minutes, with non-overlapping time windows. Which window type should be used?

A. Hopping window
B. Sliding window
C. Tumbling window
D. Session window

---

### Q31. PySpark MERGE
Which code snippet correctly performs an incremental merge in PySpark?

A. `spark.read.format("delta").load("Tables/Sales").merge(updatesDF, "ID = ID").execute()`
B. `DeltaTable.forName(spark, "Sales").alias("t").merge(updatesDF.alias("s"), "t.ID = s.ID").whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()`
C. `df.write.format("delta").mode("merge").saveAsTable("Sales")`
D. `spark.sql("MERGE INTO Sales USING updates ON Sales.ID = updates.ID").execute()`

---

### Q32. Streaming Checkpoint
A PySpark streaming job fails to restart from where it left off and reprocesses all data from the beginning. What is the most likely issue?

A. Missing `trigger(availableNow=True)` setting
B. Missing `checkpointLocation` in the writeStream configuration
C. Using `append` output mode instead of `complete`
D. The Lakehouse does not support streaming

---

### Q33. Eventstream vs Spark Structured Streaming
A company is migrating from Azure Databricks and has existing PySpark streaming code. Which streaming tool should they use in Fabric?

A. Eventstream
B. Spark Structured Streaming
C. Dataflow Gen2
D. KQL Database with update policies

---

### Q34. KQL Default Sort
What is the default sort order when using `| sort by Column` in KQL?

A. Ascending
B. Descending
C. No guaranteed order
D. Alphabetical

---

# PILLAR 3: Monitor and Optimize an Analytics Solution (16 Questions)

---

### Q35. Monitoring Hub
A data engineer clicks on a failed notebook run in the Monitoring Hub. What tools are available in the clickthrough experience?

A. Query Activity Tab and Query Insights
B. Refresh History with table-level details
C. Monitor Run Series and Spark History Server
D. Data Insights and Runtime Logs

---

### Q36. Capacity Metrics App
A Fabric capacity exceeds 100% CU usage for 15 minutes. What happens FIRST?

A. All jobs are immediately terminated
B. Background jobs (scheduled pipelines) are rejected first
C. Interactive jobs (user UI actions) are rejected first
D. The capacity is automatically scaled up

---

### Q37. Throttling Recovery
After a throttling event, what happens to the excess CU usage?

A. It is billed separately as an overage charge
B. It is "paid back" by reducing future capacity allowance (burndown)
C. It is forgiven — no further impact
D. The capacity is locked for 24 hours

---

### Q38. Spark Skew Detection
A Spark notebook job has one task taking significantly longer than all others. Where should the engineer look to diagnose this?

A. Monitoring Hub → Activity Summary
B. Monitor Run Series → Anomaly Detection
C. Spark History Server → Diagnostics tab (data skew / time skew)
D. Capacity Metrics App → CU breakdown

---

### Q39. Eventstream Monitoring
An eventstream shows incoming messages in Data Insights but zero outgoing messages. What does this indicate?

A. The source is down
B. A transformation or destination node is failing — check node status and Runtime Logs
C. The eventstream is in edit mode
D. The KQL database has reached its retention limit

---

### Q40. Pipeline Debugging
A data pipeline uses dynamic expressions (`@item().sourceTable`) in a For Each loop, but the Copy Data activity fails with "property not found." Where should the engineer look to debug?

A. Monitoring Hub → Activity Summary → error message only
B. Activity Summary → Inputs/Outputs panel to see actual JSON data structure
C. Capacity Metrics App → pipeline CU consumption
D. Git history → check pipeline JSON changes

---

### Q41. Warehouse Query Optimization
A data engineer wants to identify which T-SQL queries in a warehouse are consuming the most resources and running frequently. Which tool should they use?

A. Monitoring Hub
B. Capacity Metrics App
C. Query Activity Tab → Frequently Run Queries and Long Running Queries
D. Spark History Server

---

### Q42. OPTIMIZE
What is the primary purpose of the OPTIMIZE command on a Lakehouse Delta table?

A. Remove old unreferenced parquet files
B. Compact many small parquet files into fewer, larger files
C. Enable V-ordering for faster reads
D. Partition the table by a specified column

---

### Q43. VACUUM
After running `VACUUM my_table RETAIN 168 HOURS` on a Delta table, what limitation is introduced?

A. The table becomes read-only for 7 days
B. New data cannot be appended for 168 hours
C. Delta time travel is blocked beyond 7 days (168 hours) in the past
D. The table must be re-optimized before querying

---

### Q44. V-ORDER Warehouse
A data engineer disables V-ordering on a Fabric Data Warehouse with `ALTER DATABASE CURRENT SET VORDER = OFF`. Later, they want to re-enable it. What happens?

A. They can re-enable it with `SET VORDER = ON`
B. They need to contact Microsoft support to re-enable
C. The action is irreversible — V-ordering cannot be re-enabled on this warehouse
D. V-ordering automatically re-enables after 30 days

---

### Q45. V-ORDER Strategy
In a medallion architecture, which layer benefits MOST from having V-ordering enabled?

A. Bronze (raw data) — optimizes write speed
B. Silver (cleaned data) — balances read and write
C. Gold (analytics) — optimizes read speed for dashboards and semantic models
D. All layers equally benefit from V-ordering

---

### Q46. Partitioning
A data engineer partitions a 500 MB Delta table by `customer_id` (100,000 unique values). What problem will this likely cause?

A. Improved query performance
B. The small file problem — 100,000 tiny partition folders with tiny files
C. Data loss due to partitioning
D. V-ordering will be automatically disabled

---

### Q47. KQL Optimization
Which KQL query is MOST optimized?

A. `SensorData | join Metadata on SensorID | where ingestion_time() > ago(1h) | project SensorID, Value`
B. `SensorData | where ingestion_time() > ago(1h) | project SensorID, Value | join Metadata on SensorID`
C. `SensorData | project SensorID, Value | join Metadata on SensorID | where ingestion_time() > ago(1h)`
D. `SensorData | join Metadata on SensorID | project SensorID, Value | where ingestion_time() > ago(1h)`

---

### Q48. Dataflow Gen2 Optimization
A Dataflow Gen2 is consuming excessive capacity units. Which optimization should be tried FIRST?

A. Switch to a Notebook
B. Enable Fast Copy mode
C. Add more columns to the output
D. Increase the refresh frequency

---

### Q49. Pipeline Resilience
A Copy Data activity in a data pipeline occasionally fails due to transient network errors. Which setting makes the pipeline more resilient without changing the data source?

A. Enable fault tolerance to skip incompatible rows
B. Set retry count to 3 with a 30-second retry interval
C. Add an On Failure dependency to restart the entire pipeline
D. Increase the degree of parallelism to 256

---

### Q50. Alerts
A company needs real-time alerts when IoT sensor temperature exceeds 100°C in their streaming data. Which Fabric feature should they use?

A. Monitoring Hub notifications
B. Data Pipeline On Failure → Teams activity
C. Activator as an eventstream destination with a condition trigger
D. Scheduled Power BI alert

---

# ANSWER KEY

---

| Q | Answer | Explanation |
|---|--------|-------------|
| 1 | **C** | Environments are Fabric items that support CI/CD and can be checked into Git. Custom pools (B) don't support CI/CD. |
| 2 | **D** | Starter pool node size is locked to Medium — cannot be changed. Startup is ~10 seconds (B is wrong). |
| 3 | **B** | Session tags in pipeline notebook activities allow multiple notebooks to share one Spark session. High concurrency (A) is for interactive use. |
| 4 | **C** | Domain Admin does NOT grant workspace-level access. Being a domain admin doesn't let you see data. |
| 5 | **B** | Branch changes affect all users in the workspace — it's not per-session. Only admins can switch branches. |
| 6 | **C** | Warehouse structure (CREATE TABLE/VIEW) is tracked. Lakehouse tables (A), refresh schedules (B), and file data (D) are NOT tracked. |
| 7 | **B** | BUILD creates a DAC pack (.dacpac) — a portable artifact that can be published back to Fabric via SQL connection string. |
| 8 | **B** | Direct Lake semantic models need deployment rules to redirect data source connections per stage. Import mode uses auto-binding instead. |
| 9 | **A, B** | Members can share items AND add users/assign roles. Contributors cannot do either. Both can create/edit items and view outputs. |
| 10 | **B** | No boxes ticked = read permission only (front door access). Cannot see any data. This is the prerequisite for OLS/CLS. |
| 11 | **D** | RLS requires: security schema (optional), function, security policy. No index is needed — the function filters dynamically. |
| 12 | **C** | `email()` always masks domain as `.com`. Use `partial()` to preserve the original domain structure. |
| 13 | **C** | DDM only masks the display — users can infer data via WHERE queries. Must combine with RLS/CLS. NULL values are never masked (D is wrong). |
| 14 | **C** | Master Data = "core single source of truth." Certified = "meets quality standards." Promoted = "recommended for use." |
| 15 | **B** | OneLake Data Access Model is a one-way door — once enabled, cannot be disabled. |
| 16 | **B** | Metadata-driven pipeline: Lookup reads metadata table → For Each iterates → Copy Data uses `@item()` dynamic content. Pipeline never needs to change. |
| 17 | **C** | On Completion runs when previous activity completes regardless of success or failure (but NOT on skip). |
| 18 | **B** | Warehouse supports star schema, multi-table transactions, T-SQL, and is ideal as a BI serving gold layer. |
| 19 | **C** | Eventhouse / KQL Database is optimized for millions of events/sec, real-time dashboards, and time-series analytics. |
| 20 | **C** | Cannot write to a Warehouse from PySpark. Warehouse writes use T-SQL. Common pattern: write to Lakehouse, then shortcut/cross-query. |
| 21 | **C** | COPY INTO is one of the fastest methods for ADLS Gen2 (CSV/Parquet). It does NOT support S3 (A) or Lakehouse files (B). |
| 22 | **C** | PRIMARY KEY cannot be specified in CREATE TABLE in Fabric. Must use ALTER TABLE ADD CONSTRAINT ... NOT ENFORCED. |
| 23 | **C** | SCD Type 2 tracks full history with ValidFrom/ValidTo dates. Customer's old address is preserved for historical reporting. |
| 24 | **B** | OneLake shortcut virtualizes ADLS Gen2 data without copying. Mirroring (A) is for databases, not storage accounts. |
| 25 | **C** | Mirrored data → Delta Parquet in OneLake, read-only in Fabric. Views are NOT mirrored (B). Supports multiple sources (D is wrong). |
| 26 | **B** | `has` matches whole terms using the index (fast). `contains` (A) scans substrings (slow). `=~` (C) is case-insensitive equality, not term search. |
| 27 | **B** | Without `async`, large backfills can timeout/fail. Fabric waits for the entire backfill to complete before the view is usable. |
| 28 | **C** | When OneLake availability is ON: cannot rename tables, alter schemas, apply RLS, or delete/truncate data. Must disable first. |
| 29 | **B** | Streaming data often arrives as strings. Manage Fields must be added FIRST to cast types before aggregation dropdowns show numeric columns. |
| 30 | **C** | Tumbling = fixed-size, non-overlapping. Hopping (A) overlaps. Sliding (B) = every possible interval. Session (D) = variable length. |
| 31 | **B** | MERGE requires DeltaTable (not DataFrame). Must use `.alias()` for both sides, chain conditions, and end with `.execute()`. |
| 32 | **B** | `checkpointLocation` is mandatory for streaming. Without it, the stream has no bookmark and restarts from zero. |
| 33 | **B** | Existing PySpark streaming code → Spark Structured Streaming. Eventstream is for no-code scenarios. |
| 34 | **B** | KQL default sort is DESCENDING. PySpark default is ASCENDING. T-SQL has no default (must specify). |
| 35 | **C** | Notebook clickthrough in Monitoring Hub shows Monitor Run Series (performance trends) and Spark History Server (deep dive). |
| 36 | **C** | Interactive jobs (UI clicks) are rejected FIRST. Background jobs (scheduled) are rejected if overuse continues. |
| 37 | **B** | Overuse is "paid back" via burndown — future capacity allowance is reduced. Visualized in the Capacity Metrics App. |
| 38 | **C** | Spark History Server → Diagnostics tab shows data skew and time skew. Monitor Run Series (B) shows trends, not per-task skew. |
| 39 | **B** | Incoming > 0, outgoing = 0 → data enters but doesn't reach destination. A transformation or destination node is broken. |
| 40 | **B** | Inputs/Outputs panel shows the actual JSON data structure being passed — essential for debugging dynamic expression issues. |
| 41 | **C** | Query Activity Tab has Long Running Queries (by duration) and Frequently Run Queries (by count) — both identify optimization candidates. |
| 42 | **B** | OPTIMIZE compacts small files into larger ones (solves small file problem). VACUUM (A) removes old files. V-ORDER (C) is a separate operation. |
| 43 | **C** | VACUUM removes parquet files needed for time travel. After vacuuming with 168h retention, you can't time-travel beyond 7 days. |
| 44 | **C** | `ALTER DATABASE SET VORDER = OFF` is irreversible for Warehouse. Cannot be re-enabled. |
| 45 | **C** | Gold/analytics layer benefits most — read-heavy, feeds dashboards. Bronze (A) is write-heavy, V-ORDER adds ~15% write penalty. |
| 46 | **B** | 100K unique values → 100K tiny partitions. Small file problem — worse performance, not better. Aim for ~1 GB per partition. |
| 47 | **B** | Filter (`where`) and project EARLY, before the join. Reduces data volume before the expensive join operation. |
| 48 | **B** | Fast Copy uses Copy Data infrastructure internally — better performance. Switching tools (A) is a bigger change to try later. |
| 49 | **B** | Retry with interval handles transient network errors. Fault tolerance (A) is for data quality issues, not connectivity. |
| 50 | **C** | Activator is the Fabric feature for condition-based real-time alerts on streaming data. Pipeline On Failure (B) is for pipeline errors, not data conditions. |

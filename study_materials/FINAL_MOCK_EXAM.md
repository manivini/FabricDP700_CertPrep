# DP-700 Final Mock Exam — 54 Questions
## Attempt this AFTER completing all topic quizzes
## Target: 80%+ (43/54) to feel exam-ready

---

# SECTION 0: Pillar 1 — Implement & Manage an Analytics Solution (9 Questions)

**Q0A.** A Fabric workspace admin wants to ensure all Spark notebooks in the workspace use memory-optimized nodes with autoscaling between 2 and 8 nodes. Where should they configure this?

A. In each individual notebook's settings
B. In the Workspace Settings → Spark section
C. In the Fabric Admin Portal → Capacity settings
D. In the Data Pipeline → Notebook Activity settings

---

**Q0B.** A data engineering team needs to collaborate on developing Fabric items using branches and track code history. Which lifecycle management feature should they configure?

A. Deployment pipelines
B. Git integration
C. Database projects
D. Sensitivity labels

---

**Q0C.** Which Fabric workspace role allows a user to create and edit items but NOT manage workspace access for other users?

A. Admin
B. Member
C. Contributor
D. Viewer

---

**Q0D.** A data engineer needs to ensure that users in the Sales department can only see rows in a lakehouse table where Region = 'EMEA'. Which security feature should they implement?

A. Column-level security
B. Row-level security via the SQL analytics endpoint
C. Dynamic data masking
D. Object-level security

---

**Q0E.** What is the purpose of endorsing items in Microsoft Fabric?

A. To encrypt sensitive data in the item
B. To promote or certify items as trusted, making them easier to discover
C. To restrict access to the item to workspace admins only
D. To enable version control on the item

---

**Q0F.** A company has Development, Test, and Production workspaces. They want to promote Fabric items from Dev to Test to Prod with approval gates. Which feature should they use?

A. Git integration with branches
B. Deployment pipelines
C. Database projects
D. Azure DevOps Pipelines

---

**Q0G.** Which statement about OneLake workspace settings is TRUE?

A. Each workspace gets its own isolated OneLake storage account
B. All workspaces share a single OneLake — data is organized by workspace folders
C. OneLake only stores Delta tables, not files
D. OneLake requires a separate Azure subscription from Fabric

---

**Q0H.** A data engineer wants to track all workspace activity including who accessed what items and when. Which feature should they enable?

A. Sensitivity labels
B. Workspace logging
C. Dynamic data masking
D. Git integration audit log

---

**Q0I.** Which of the following is NOT a valid trigger type for a Data Pipeline in Fabric?

A. Schedule trigger (run at specific times)
B. Event-based trigger (e.g., file lands in storage)
C. Real-time Hub event trigger (workspace item events, OneLake events)
D. CPU utilization trigger (run when capacity usage drops below threshold)

---

# SECTION 1: Loading Patterns & Data Ingestion (9 Questions)

**Q1.** A company has a 200GB table in Snowflake that needs to be kept in sync with Fabric with minimal development effort and near real-time latency. What should they use?

A. Data Pipeline with incremental copy using watermark column
B. Database Mirroring
C. Dataflow Gen2 with scheduled refresh
D. Spark Structured Streaming from Snowflake

---

**Q2.** A data engineer implements an incremental load in a notebook. After the MERGE step completes successfully, what is the next critical step?

A. Run OPTIMIZE on the target table
B. Drop the staging temporary view
C. Update the watermark value to the max timestamp from the processed batch
D. Trigger a semantic model refresh

---

**Q3.** Which of the following is TRUE about database mirroring in Fabric?

A. Mirrored databases support full read-write access
B. Mirrored databases store data as CSV files in OneLake
C. Mirrored databases are read-only and store data as Delta Parquet in OneLake
D. Mirrored databases require manual CDC configuration

---

**Q4.** A company wants to replicate data from an on-premises PostgreSQL database into Fabric. Database mirroring does not support PostgreSQL. Which approach should they use?

A. Open Mirroring with a landing zone
B. Data Pipeline with Copy Activity via the on-premises data gateway
C. Spark Structured Streaming from PostgreSQL
D. Create a shortcut to the PostgreSQL database

---

**Q5.** Which code correctly performs an incremental MERGE in PySpark?

A. `spark.read.format("delta").load("Tables/Customers").merge(updates_df, "ID = ID").execute()`
B. `DeltaTable.forName(spark, "Customers").alias("t").merge(updates_df.alias("s"), "t.ID = s.ID").whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()`
C. `spark.table("Customers").merge(updates_df, "ID = ID").whenMatchedUpdateAll().execute()`
D. `DeltaTable.forName(spark, "Customers").merge(updates_df, "ID = ID").save()`

---

**Q6.** A source system physically deletes rows without any soft delete flag or CDC. You need to detect which rows were deleted. What approach should you use?

A. Use a watermark column to find deleted rows
B. Compare full source snapshot to target using an anti join
C. Use database mirroring — it handles deletes automatically
D. Check the Delta transaction log for delete operations

---

**Q7.** What is the difference between `saveAsTable("Sales")` and `save("Tables/Sales")`?

A. `saveAsTable` writes Parquet, `save` writes Delta
B. `saveAsTable` creates a managed table registered in the Spark catalog; `save` writes to a path (can be unmanaged)
C. `saveAsTable` supports overwrite mode, `save` does not
D. They are identical — no difference

---

**Q8.** Which tool supports incremental loading with MERGE in Fabric? (Select all that apply)

A. Notebooks with PySpark
B. Data Pipeline Copy Activity
C. Dataflow Gen2
D. Spark SQL in a notebook

---

**Q9.** A data engineer needs to perform a full load of a CSV file into a managed Delta table. Which code is correct?

A. `spark.read.format("csv").option("header", True).load("Files/data.csv").write.format("delta").mode("overwrite").saveAsTable("Sales")`
B. `spark.read.format("delta").load("Files/data.csv").write.saveAsTable("Sales")`
C. `spark.read.format("csv").load("Files/data.csv").write.format("csv").save("Tables/Sales")`
D. `spark.readStream.format("csv").load("Files/data.csv").writeStream.start("Tables/Sales")`

---

# SECTION 2: PySpark & Spark SQL (9 Questions)

**Q10.** A data engineer needs to run 4 ETL notebooks in parallel from a master notebook. Which method should they use?

A. `notebookutils.notebook.run(["NB1","NB2","NB3","NB4"])`
B. `notebookutils.notebook.runMultiple(["NB1","NB2","NB3","NB4"])`
C. `notebookutils.notebook.runParallel(["NB1","NB2","NB3","NB4"])`
D. Call `notebookutils.notebook.run()` four times in sequence

---

**Q11.** A pipeline has 3 notebook activities. The engineer wants them to share the same Spark session. What should they configure?

A. Enable High Concurrency mode
B. Use `notebookutils.notebook.runMultiple()` instead
C. Assign the same session tag to all 3 notebook activities
D. Set the Spark pool to 1 node

---

**Q12.** Fill in the blank:

```python
stream_df.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("____", "Files/checkpoints/stream1") \
    .start("Tables/Output")
```

A. `checkpoint`
B. `checkpointLocation`
C. `bookmarkPath`
D. `progressLocation`

---

**Q13.** What does `df.dropDuplicates(["CustomerID"])` do?

A. Drops all rows where CustomerID is null
B. Removes all rows that have duplicate CustomerID values, keeping none
C. Removes duplicate rows based on CustomerID, keeping the first occurrence
D. Drops the CustomerID column from the DataFrame

---

**Q14.** Which PySpark join type should you use to find rows in your target table that do NOT exist in the latest source extract?

A. `"left"`
B. `"inner"`
C. `"semi"`
D. `"anti"`

---

**Q15.** What is the output of this code?

```python
df.withColumn("Total", concat(col("First"), lit("-"), col("Last")))
```

A. Creates a new column "Total" containing First and Last separated by a hyphen
B. Replaces the First column with a concatenation of First and Last
C. Drops the First and Last columns and adds a Total column
D. Throws an error because `concat` requires `col()` for the hyphen

---

**Q16.** A notebook has a parameter cell with `month = "January"`. When called from a pipeline with `month = "March"`, what happens?

A. The parameter cell value changes permanently to "March"
B. A new cell is injected AFTER the parameter cell with `month = "March"`
C. A new cell is injected BEFORE the parameter cell with `month = "March"`
D. The pipeline passes the value via environment variables

---

**Q17.** Which statement about notebookutils is FALSE?

A. `notebookutils.fs.mv()` can move files within the Lakehouse
B. `notebookutils.credentials.getSecret()` retrieves secrets from Azure Key Vault
C. `notebookutils` is available in T-SQL notebooks
D. `notebookutils.notebook.runMultiple()` runs notebooks in parallel

---

**Q18.** What is the default write mode when using `df.write.saveAsTable("MyTable")`?

A. `overwrite`
B. `append`
C. `ignore`
D. `error` (errorifexists)

---

# SECTION 3: T-SQL in Fabric (9 Questions)

**Q19.** What is unique about primary key constraints in a Fabric data warehouse?

A. They are clustered and enforced, just like SQL Server
B. They must be defined during CREATE TABLE
C. They are always NONCLUSTERED and NOT ENFORCED
D. They cannot be created at all

---

**Q20.** Which T-SQL method is the fastest for ingesting data from ADLS Gen2 into a Fabric warehouse?

A. INSERT INTO ... SELECT
B. CREATE TABLE AS SELECT (CTAS)
C. COPY INTO
D. SELECT INTO

---

**Q21.** How do you generate surrogate keys in a Fabric warehouse? (IDENTITY columns are not supported)

A. Use a SEQUENCE object
B. Use NEWID() for each row
C. Use ROW_NUMBER() OVER (ORDER BY ...) added to the MAX existing surrogate key
D. Use IDENTITY(1,1) in the CREATE TABLE statement

---

**Q22.** You need to add a primary key constraint to an existing table in Fabric warehouse. Which syntax is correct?

A. `CREATE TABLE Products (ID INT PRIMARY KEY)`
B. `ALTER TABLE Products ADD CONSTRAINT PK_Products PRIMARY KEY NONCLUSTERED (ID) NOT ENFORCED`
C. `ALTER TABLE Products SET PRIMARY KEY (ID)`
D. `UPDATE TABLE Products ADD PRIMARY KEY (ID)`

---

**Q23.** Which of the following is NOT a valid table creation method in a Fabric warehouse?

A. CREATE TABLE
B. COPY INTO (for ingestion from ADLS Gen2)
C. CREATE TABLE AS SELECT (CTAS)
D. df.write.saveAsTable() from PySpark

---

**Q24.** What happens if you insert duplicate values into a primary key column in a Fabric warehouse?

A. The insert is rejected with an error
B. The duplicate is silently accepted — primary keys are NOT ENFORCED
C. The duplicate replaces the existing row
D. A warning is logged but the insert proceeds

---

**Q25.** Which SQL endpoint behavior is correct?

A. Lakehouse SQL endpoint supports full read-write (INSERT, UPDATE, DELETE)
B. Warehouse SQL endpoint is read-only
C. Lakehouse SQL endpoint is read-only (SELECT only); Warehouse SQL endpoint supports full read-write
D. Both endpoints support full read-write

---

**Q26.** A data engineer wants to create a table and load data from another table in one step. Which T-SQL syntax should they use?

A. `INSERT INTO NewTable SELECT * FROM OldTable`
B. `CREATE TABLE NewTable AS SELECT * FROM OldTable`
C. `SELECT * INTO NewTable FROM OldTable`
D. Both B and C are valid

---

**Q27.** What is the Lakehouse SQL analytics endpoint?

A. A full T-SQL engine that supports INSERT, UPDATE, DELETE on lakehouse tables
B. A read-only T-SQL interface that allows SELECT queries over lakehouse Delta tables
C. A Spark SQL interface for querying lakehouse tables
D. A KQL interface for querying lakehouse tables

---

# SECTION 4: KQL (9 Questions)

**Q28.** What is the difference between `has` and `contains` in KQL?

A. `has` is case-sensitive, `contains` is case-insensitive
B. `has` searches for whole indexed terms (faster), `contains` searches for substrings (slower)
C. `has` and `contains` are identical
D. `has` works on numbers, `contains` works on strings

---

**Q29.** What is the default sort order in KQL?

A. Ascending
B. Descending
C. Random
D. No default — must always specify

---

**Q30.** Which KQL management command creates a table?

A. `CREATE TABLE Students (ID int, Name string)`
B. `.create table Students (ID: int, Name: string)`
C. `NEW TABLE Students (ID int, Name string)`
D. `.make table Students (ID: int, Name: string)`

---

**Q31.** What happens when you try to `.clear table` data on a KQL table that has OneLake availability turned ON?

A. The data is cleared successfully
B. An error is thrown — you must turn off OneLake availability first
C. Only half the data is cleared
D. The table is dropped entirely

---

**Q32.** How do you create a materialized view with historical data backfill in KQL?

A. `.create materialized-view with (backfill=true) MyView on table RawData { ... }`
B. `.create view MyView WITH BACKFILL ON table RawData { ... }`
C. `CREATE MATERIALIZED VIEW MyView WITH (backfill=true) AS SELECT ...`
D. `.create materialized-view MyView on table RawData { ... }` (backfill happens automatically)

---

**Q33.** Which KQL operator would you use to select specific columns from a table?

A. `select`
B. `project`
C. `columns`
D. `fields`

---

**Q34.** Fill in the blank to count events per 12-minute interval:

```kql
RawBikes
| summarize count() by ____(ingestion_time(), 12m)
```

A. `window`
B. `bucket`
C. `bin`
D. `interval`

---

**Q35.** A KQL function is most similar to which T-SQL concept?

A. A view
B. A stored procedure
C. A trigger
D. An index

---

**Q36.** Which equality operator is MORE EFFICIENT in KQL?

A. `==` (case-sensitive)
B. `=~` (case-insensitive)
C. Both are equally efficient
D. `contains`

---

# SECTION 5: SCD, Streaming & Architecture (9 Questions)

**Q37.** A company needs to track the full history of customer address changes for historical reporting. Which SCD type should they implement?

A. SCD Type 0
B. SCD Type 1
C. SCD Type 2
D. SCD Type 3

---

**Q38.** In an SCD Type 2 implementation in a Fabric warehouse, why is a surrogate key needed?

A. Because IDENTITY columns are required
B. Because the natural key (e.g., CustomerID) will have duplicates across multiple historical rows
C. Because surrogate keys improve query performance
D. Because Fabric requires all tables to have surrogate keys

---

**Q39.** Which window type in an Eventstream produces non-overlapping windows of fixed length?

A. Hopping window
B. Tumbling window
C. Sliding window
D. Session window

---

**Q40.** When should you choose Eventstreams over Spark Structured Streaming?

A. When you need complex transformations on the stream
B. When the stream source is a Delta table
C. When you want a no-code approach with basic transformations and direct ingestion to KQL database
D. When you need unit testing of your streaming code

---

**Q41.** What is the role of `Manage Fields` operation in an Eventstream?

A. Encrypt sensitive fields
B. Select specific columns AND convert data types for downstream operations
C. Create new calculated fields using Python
D. Join fields from multiple streams

---

**Q42.** In star schema design, which statement is TRUE?

A. Fact tables store descriptive data about dimensions
B. Dimension tables store measurable numeric data
C. Fact tables store measurable data and are typically larger than dimension tables
D. Star schema requires more joins than snowflake schema

---

**Q43.** What are the 4 semantic model refresh options in Fabric?

A. Manual, Scheduled, Pipeline Activity, REST API
B. Auto-refresh (Direct Lake), Scheduled refresh, Pipeline semantic model refresh activity, Sempy (semantic link)
C. Incremental, Full, Partition, Hybrid
D. On-demand, Timed, Event-driven, Continuous

---

**Q44.** A logistics company wants to alert dispatchers when more than 50 delivery vehicles pass a checkpoint in a 5-minute period. Which Eventstream window type is most appropriate?

A. Tumbling window
B. Hopping window
C. Sliding window paired with a filter
D. Session window

---

**Q45.** Which statement about shortcuts in Fabric is TRUE?

A. Shortcuts copy data from the source to the lakehouse
B. Shortcuts can only be created in the Tables folder of a lakehouse
C. Shortcuts in the Tables folder can only be created at the top level (no subdirectories)
D. Shortcuts are only available for internal OneLake sources

---

# END OF EXAM

## Scoring Guide
- 40-45 correct: Exam ready — go book it!
- 35-39 correct: Almost there — review weak areas
- 30-34 correct: Need more prep on specific topics
- Below 30: Continue studying before attempting the exam

## Answer Key (DO NOT READ UNTIL YOU'VE ATTEMPTED ALL QUESTIONS)

Scroll down for answers...
.
.
.
.
.
.
.
.
.
.
.
.
.
.
.
.
.

### ANSWERS

**Section 0: Pillar 1**
| Q | Answer | Explanation |
|---|--------|-------------|
| 0A | B | Workspace Settings → Spark is where you configure node size, autoscaling |
| 0B | B | Git integration provides branching and code history |
| 0C | C | Contributor can create/edit items but cannot manage workspace access |
| 0D | B | Row-level security filters rows; implemented via SQL analytics endpoint |
| 0E | B | Endorsing = promote or certify items as trusted for discoverability |
| 0F | B | Deployment pipelines move items across Dev/Test/Prod with stages |
| 0G | B | All workspaces share one OneLake, organized by workspace folders |
| 0H | B | Workspace logging tracks activity and access |
| 0I | D | CPU utilization trigger does not exist; the other three are valid |

**Section 1-5**
| Q | Answer | Q | Answer | Q | Answer |
|---|--------|---|--------|---|--------|
| 1 | B | 16 | B | 31 | B |
| 2 | C | 17 | C | 32 | A |
| 3 | C | 18 | D | 33 | B |
| 4 | B | 19 | C | 34 | C |
| 5 | B | 20 | C | 35 | B |
| 6 | B | 21 | C | 36 | A |
| 7 | B | 22 | B | 37 | C |
| 8 | A,D | 23 | D | 38 | B |
| 9 | A | 24 | B | 39 | B |
| 10 | B | 25 | C | 40 | C |
| 11 | C | 26 | D | 41 | B |
| 12 | B | 27 | B | 42 | C |
| 13 | C | 28 | B | 43 | B |
| 14 | D | 29 | B | 44 | C |
| 15 | A | 30 | B | 45 | C |

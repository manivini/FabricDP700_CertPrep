# DP-700 Last Minute PySpark Concepts — Quick Refresh

These are the tricky concepts and common confusions captured during your study sessions.
Read this 30 minutes before the exam.

---

## 1. Engines vs Languages — Can't Mix Across Engines

| Spark notebook (one engine) | Can mix freely |
|---|---|
| PySpark + Spark SQL (`%%sql`) + Scala (`%%scala`) + R (`%%r`) | YES — all same Spark engine |
| PySpark + T-SQL | **NO** — different engines, different notebook types |
| PySpark + Pure Python | **NO** — different notebook types |

**T-SQL notebook** = SQL engine. **Spark notebook** = Spark engine. Can't combine in one notebook.

---

## 2. DeltaTable vs DataFrame — #1 Exam Trap

| Object | How you get it | Can MERGE? |
|--------|---------------|------------|
| **DeltaTable** | `DeltaTable.forName(spark, "table")` or `.forPath(spark, "path")` | **YES** |
| **DataFrame** | `spark.read.format("delta").load(...)` or `spark.table("name")` | **NO** |

- `forName` = by table name (managed table). `forPath` = by file path (unmanaged).
- MERGE always needs `.execute()` at the end — without it, nothing happens.
- `.alias("t")` and `.alias("s")` are just nicknames for use inside the merge condition string.

---

## 3. saveAsTable vs save vs start

| Method | Direction | Input | Where it writes |
|--------|-----------|-------|-----------------|
| `.load("path")` | READ | Path | N/A (reads data) |
| `.saveAsTable("name")` | WRITE (batch) | Table NAME | Tables area (managed, Delta only) |
| `.save("path")` | WRITE (batch) | Full PATH | Anywhere (any format if Files area) |
| `.start("path")` | WRITE (streaming) | Path | Streaming output destination |
| `.saveAsFile()` | **DOES NOT EXIST** | | |

- Tables area = **Delta only**. Files area = **any format** (CSV, Parquet, JSON, Delta).
- `.format("delta")` is optional for Tables area — Delta is the default.

---

## 4. Delta vs Parquet

**Delta = Parquet files + transaction log (_delta_log folder)**
- Same storage format underneath, but Delta adds ACID transactions, MERGE, time travel, schema enforcement.
- Fabric default format = **Delta** (not plain Parquet).

---

## 5. Session Sharing — 3 Different Features

| Feature | Where | Session sharing |
|---------|-------|----------------|
| **Session tags** | Pipeline notebook activities | Must configure — assign same tag string |
| **`notebookutils.notebook.run/runMultiple`** | Master notebook calling child notebooks | **Automatic** — inherits master's session |
| **High Concurrency mode** | Workspace Spark settings | Multiple **users** share one session (not notebooks) |

Session tags are **pipeline-only**. `notebookutils` automatically shares. High Concurrency is for **multi-user interactive** scenarios.

---

## 6. Streaming Syntax Pairs

| Batch | Streaming | 
|-------|-----------|
| `spark.read` | `spark.readStream` |
| `df.write` | `df.writeStream` |
| `.save()` / `.saveAsTable()` | `.start()` |
| No checkpoint | `checkpointLocation` is **MANDATORY** |

- `checkpointLocation` = bookmark that tracks progress. Without it, stream restarts from zero.
- `trigger(availableNow=True)` = process new data then **stop** (micro-batch, not continuous).

---

## 7. Output Modes for Streaming

| Mode | What | When to use |
|------|------|-------------|
| `append` | Only new rows | Landing raw data, no aggregations |
| `complete` | Rewrite everything | Windowed aggregations, need full result |
| `update` | Only changed rows | Aggregations, only want the delta |

---

## 8. Watermarks & Late Data

```python
.withWatermark("EventTime", "15 minutes")
```
- Accepts late data up to 15 min after window closes.
- Data beyond threshold = **dropped**.
- Use **event time** (from data) for windowing, NOT processing time.

---

## 9. Windows Are Computation, Not Storage

- Windows don't modify stored data — they're applied during queries or processing.
- Sliding windows produce overlapping **window result rows**, not duplicate events.
- The same raw event contributes to multiple sliding window calculations — this is **by design**, not a bug.

---

## 10. Lakehouse vs Warehouse

| | Lakehouse | Warehouse |
|---|---|---|
| Write from PySpark | **YES** | **NO** |
| Write from T-SQL | Read-only (SQL endpoint) | **Full read-write** |
| SQL endpoint | SELECT only | Full DML (INSERT, UPDATE, DELETE) |
| Stored procedures | No | Yes |
| Format | Delta | Delta |
| Best for | Data engineering (PySpark, big data) | SQL teams, BI serving layer, security |

Can't write to Warehouse from PySpark. Common pattern: write to Lakehouse, shortcut to Warehouse.

---

## 11. Mirrored DB vs Lakehouse

| | Mirrored DB | Lakehouse |
|---|---|---|
| How created | Automatically by mirroring setup | You create manually |
| Write access | **Read-only** | Full read-write |
| Auto-synced | Yes — continuously from source | No — you control what goes in |
| Both store | Delta Parquet in OneLake | Delta Parquet in OneLake |

---

## 12. notebookutils Key Points

- Available in Spark and Python notebooks. **NOT** in T-SQL notebooks.
- `run()` = sequential (waits). `runMultiple()` = parallel.
- `timeout=600` = total execution time limit (not idle timeout).
- `"CleanData"` in `run("CleanData")` = name of another notebook in the workspace.
- `credentials.getSecret()` = get secrets from Azure Key Vault securely.
- DAG with `runMultiple()` uses JSON; dependencies define execution order.

---

## 13. Parameter Cells

- Override values injected **AFTER** the parameter cell (not before, not replacing).
- The parameter cell keeps its defaults — a new cell overwrites them.
- Works in Spark and Python notebooks. T-SQL handles parameters differently.

---

## 14. Scheduling PySpark Code — 3 Ways

1. **Pipeline + Notebook Activity** — most control, error handling, dependencies
2. **Notebook built-in schedule** — click Schedule in toolbar, no pipeline needed
3. **`notebookutils.notebook.run()`** — from a parent notebook that's itself scheduled

---

## 15. Pipeline Activities for Running Code

| Activity | Runs | Engine |
|----------|------|--------|
| **Notebook** | Spark notebook | Spark |
| **Stored Procedure** | Saved SQL in Warehouse | SQL |
| **Script** | Inline T-SQL in pipeline | SQL |
| **KQL Script** | Inline KQL command | KQL |
| **Dataflow** | Power Query | Mashup |

---

## 16. Autoscaling

- Configured in workspace Spark settings. Applies to **all Spark languages** (PySpark, SQL, Scala, R).
- Controls min/max executor nodes. Different engines have different metering (Spark CUs, SQL CUs, KQL CUs).

---

## 17. Key PySpark Functions to Recognize

| Function | What it does |
|----------|-------------|
| `col("Name")` | Reference a column by name |
| `lit(" ")` | Create a literal/constant value |
| `upper()`, `concat()` | Transform text |
| `current_timestamp()` | Current system time |
| `.alias("NewName")` | Rename output column |
| `.filter()` / `.where()` | Same thing — filter rows |
| `.dropDuplicates(["col"])` | Remove duplicates on column |
| `.fillna({"col": val})` | Replace nulls |
| `.dropna(subset=["col"])` | Drop rows with null in specific column |
| `"anti"` join | Find rows in left NOT in right (detect deletes) |

---

## 18. Spark Structured Streaming vs KQL

| | Spark Structured Streaming | KQL / Eventhouse |
|---|---|---|
| Best for | Complex transformations, ML, Delta landing | Time-series, logs, real-time dashboards |
| Destination | Lakehouse (Delta) | KQL Database |
| Sub-second queries | No | Yes |
| Code/No-code | Pro-code (PySpark) | KQL queries |
| readStream from Delta | Polls delta log (not truly event-driven) | N/A |

---

## 19. Common Exam Traps

- `spark.read` for streaming = **WRONG** (must be `spark.readStream`)
- `df.write` for streaming = **WRONG** (must be `df.writeStream`)
- `spark.read.format("delta").load(...).merge(...)` = **WRONG** (DataFrame can't merge)
- `saveAsFile()` = **DOES NOT EXIST**
- `checkpointLocation` missing in streaming write = **WILL FAIL**
- `.execute()` missing after `.merge()` chain = **NOTHING HAPPENS**
- PySpark default sort = **ASCENDING**; KQL default sort = **DESCENDING**

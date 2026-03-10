# DP-700 Last Minute — Pillar 2: Ingest and Transform Data

Read this 30 minutes before the exam. Covers loading patterns, data stores,
transformation tools, streaming, and KQL/T-SQL/PySpark syntax.

---

## 1. Three Data Stores — When to Choose

| Signal | → Choose |
|--------|---------|
| Star schema, dimensional model, T-SQL team | **Warehouse** |
| PySpark, ML, big data, unstructured files | **Lakehouse** |
| Time-series, IoT, millions of events/sec, real-time | **Eventhouse** |

---

## 2. Write Operations — Who Can Write Where

| | Warehouse | Lakehouse | Eventhouse |
|---|---|---|---|
| **T-SQL** | ✅ Full DML | ❌ Read-only SQL endpoint | ❌ |
| **PySpark** | ❌ | ✅ | ❌ |
| **KQL** | ❌ | ❌ | ✅ (management commands) |
| **Eventstream** | ❌ | ✅ | ✅ |

---

## 3. Ingestion Tool Decision

| Signal | → Choose |
|--------|---------|
| "Fastest from ADLS Gen2" | **COPY INTO** (T-SQL) |
| "On-premise data" | **Pipeline** or **Dataflow Gen2** (on-prem gateway) |
| "Minimize development effort" | **Shortcuts**, **Mirroring**, or **Dataflow Gen2** |
| "Complex transformations" | **Notebook (PySpark)** |
| "Orchestrate multiple items" | **Data Pipeline** |
| "No-code transforms" | **Dataflow Gen2** |

---

## 4. Shortcuts vs Mirroring

| | Shortcuts | Mirroring |
|---|---|---|
| Copies data? | **No** (pointer) | **Yes** (continuous sync) |
| Sources | ADLS, S3, GCS, OneLake, Dataverse | Azure SQL, Cosmos, Snowflake, etc. |
| Best for | Virtualize without copying | Database replication |
| Read-only? | Source controls | Mirrored DB is read-only in Fabric |

---

## 5. Three Mirroring Types

| Type | Copies Data? | Source |
|------|-------------|--------|
| **Database Mirroring** | Yes (continuous sync) | Azure SQL, Cosmos, Snowflake, PostgreSQL |
| **Metadata Mirroring** | No (shortcuts to data) | Databricks Unity Catalog |
| **Open Mirroring** | Yes (via CDC files) | Any (custom implementation) |

Views are **NOT mirrored** (only tables).

---

## 6. Full vs Incremental Loading

| Method | How | Tool |
|--------|-----|------|
| **Full load** | Drop and replace / overwrite | All tools (COPY INTO, Pipeline, Notebook, Dataflow) |
| **Incremental (MERGE)** | Match on key → update existing, insert new | PySpark (DeltaTable.merge), Spark SQL MERGE |
| **Mirroring** | Automatic CDC — no code needed | Fabric mirroring |

MERGE in T-SQL warehouse → **coming soon** (not yet available).

---

## 7. PySpark — Key Syntax (from PYSPARK_LAST_MINUTE.md)

| Object | How to Get | Can MERGE? |
|--------|-----------|-----------|
| **DeltaTable** | `DeltaTable.forName(spark, "table")` | **Yes** |
| **DataFrame** | `spark.read.format("delta").load(...)` | **No** |

```python
# MERGE pattern
deltaTable.alias("t").merge(updatesDF.alias("s"), "t.ID = s.ID") \
    .whenMatchedUpdateAll() \
    .whenNotMatchedInsertAll() \
    .execute()    # ← MUST have .execute() or nothing happens!
```

---

## 8. T-SQL — Five Table Methods

| Method | Creates Table? | Inserts Data? |
|--------|---------------|--------------|
| `CREATE TABLE` | Yes | No |
| `COPY INTO` | No (must exist) | Yes — fastest for ADLS Gen2 |
| `INSERT INTO...SELECT` | No | Yes |
| `SELECT INTO` | Yes (new) | Yes |
| `CTAS` | Yes (new) | Yes |

---

## 9. T-SQL Primary Keys in Fabric

- **Cannot** use PK in `CREATE TABLE` → must `ALTER TABLE`
- Always **non-clustered** and **NOT ENFORCED** (duplicates allowed)
- **Identity columns NOT supported** → use `ROW_NUMBER()` workaround

---

## 10. SCD Decision Guide

| Scenario | → Type |
|----------|--------|
| Never changes | **Type 0** |
| Overwrite (no history) | **Type 1** |
| Full history tracking | **Type 2** |
| Current + previous only | **Type 3** |

SCD Type 2: Two steps — (1) close old record (ValidTo = now, IsCurrent = 0), (2) insert new version.

---

## 11. KQL — Key Syntax (from KQL_LAST_MINUTE.md)

| Operator | Does | Speed |
|----------|------|-------|
| `has` | Whole-term match | **Fast** (indexed) |
| `contains` | Substring match | **Slow** (not indexed) |
| `==` | Case-sensitive equality | **Fastest** |
| `=~` | Case-insensitive | Slower |
| `project` | Select columns | Use EARLY |
| `extend` | Add calculated column | Keeps all existing columns |
| `summarize...by` | GROUP BY equivalent | Aggregation left, grouping right of `by` |

Default sort: KQL = **descending**, PySpark = **ascending**, T-SQL = must declare.

---

## 12. KQL Management Commands (Dot Commands)

```kql
.show tables
.create table T (Col: type)
.ingest inline into table T <| data
.drop table T
.clear table T data          -- fails if OneLake availability ON
.create materialized-view ...
.create function ...
.show ingestion failures
```

---

## 13. Materialized Views

- Pre-computed `summarize` results stored as a table
- Auto-refreshes (no manual trigger)
- `backfill = true` → include history. `backfill = false` → new data only.
- Without `async` → large backfills **can timeout**
- `effectiveDateTime` → limits how far back to backfill

---

## 14. OneLake Availability (KQL)

- **NOT enabled by default**
- Data in BOTH native KQL format AND OneLake (Delta Parquet)
- Retention policy deletes **both** copies
- When ON: **cannot** rename tables, alter schemas, apply RLS, delete/truncate
- Does NOT backfill existing data (for exam purposes)

---

## 15. Eventstream — Sources → Transforms → Destinations

**Sources:** Event Hub, IoT Hub, CDC (Azure SQL, Cosmos), Kafka, custom endpoint, sample data
**Transforms:** Manage Fields (FIRST!), Filter, Aggregate, Group By, Expand, Join, Union
**Destinations:** KQL DB, Lakehouse, Custom endpoint, Another Eventstream, Activator

---

## 16. Five Window Types

| Window | Fixed? | Overlap? |
|--------|--------|----------|
| **Tumbling** | Yes | No |
| **Hopping** | Yes | Yes (hop size < window size) |
| **Sliding** | Yes | Yes (every event) — pair with filter! |
| **Session** | No (variable) | No |
| **Snapshot** | No (variable) | No |

---

## 17. Eventstream vs Spark Structured Streaming

| Signal | → Choose |
|--------|---------|
| "Minimize development effort" + streaming | **Eventstream** |
| "Complex transforms" + streaming | **Spark Structured Streaming** |
| "Migrate from Databricks" | **Spark Structured Streaming** |
| "Existing Spark code" | **Spark Structured Streaming** |

---

## 18. Streaming Architecture (Medallion in RTI)

```
Eventstream → Raw (Bronze) → [Update Policy] → Clean (Silver) → [Materialized View] → Agg (Gold)
```

- **Update Policy** = auto-trigger on ingestion (like T-SQL trigger, KQL-only)
- **Materialized View** = auto-refreshing pre-computed aggregation
- No pipeline needed — all automatic once set up

---

## 19. Dual-Destination Eventstream (Archival Pattern)

```
Eventstream → KQL DB (real-time, 30-day retention)
           → Lakehouse (archive, kept forever)
```

OneLake availability ≠ archival (retention policy deletes both copies).
Separate Lakehouse branch = true long-term storage.

---

## 20. Security Across Engines

| Security | Warehouse | Lakehouse SQL | Lakehouse Spark |
|----------|-----------|--------------|----------------|
| RLS | ✅ | ✅ | ❌ |
| OLS | ✅ | ✅ | ❌ (OneLake Data Access) |
| CLS | ✅ | ✅ | ❌ |
| DDM | ✅ | ✅ | ❌ |

---

## 21. TOP EXAM TRAPS — Pillar 2

| # | Trap / Trick | What They Want You to Pick Wrong | Correct Answer |
|---|-------------|--------------------------------|----------------|
| 1 | `spark.read.format("delta").load(...)` then `.merge()` | DataFrame supports merge | **WRONG** — only `DeltaTable` can merge (use `DeltaTable.forName()`) |
| 2 | MERGE chain without `.execute()` | Code looks complete | **Nothing happens** — `.execute()` is mandatory at the end |
| 3 | `saveAsFile("path")` | Looks like a valid PySpark method | **Does not exist** — use `.save("path")` or `.saveAsTable("name")` |
| 4 | Streaming write without `checkpointLocation` | Optional config | **Mandatory** — stream will fail without it |
| 5 | KQL: `contains` vs `has` | `contains` for exact word | `has` = whole-term (fast, indexed); `contains` = substring (**slow**) |
| 6 | INSERT/UPDATE via Lakehouse SQL endpoint | SQL endpoint supports writes | **Read-only** — writes only via PySpark or Spark SQL |
| 7 | COPY INTO from S3 bucket | COPY INTO works for any cloud | **ADLS Gen2 only** (and Azure Blob) — not S3 |
| 8 | Materialized view `backfill = false` | Auto-backfills recent data (7 days) | **No historical data at all** — only data ingested AFTER creation |
| 9 | Eventstream transform order | Any order works | **Manage Fields must be FIRST** (fix types before aggregation) |
| 10 | `countif()` filters out zero-match groups | Groups with 0 are excluded | **Groups with 0 still appear** — `countif` returns 0, doesn't filter |
| 11 | `spark.read` for streaming source | Looks correct for reading | **WRONG** — must use `spark.readStream` (and `df.writeStream` not `df.write`) |
| 12 | Default sort order differs by language | Same across all languages | KQL = **descending**, PySpark = **ascending**, T-SQL = must declare |
| 13 | OneLake Availability backfills existing data | Existing KQL data appears in OneLake | **Does NOT backfill** existing data (only new data after enabling) |
| 14 | OneLake Availability = long-term archival | Data preserved forever in OneLake | **No** — retention policy deletes BOTH KQL + OneLake copies. Use separate Lakehouse for archival |
| 15 | Create PK in `CREATE TABLE` (Fabric warehouse) | Standard SQL syntax works | **Cannot** — must use `ALTER TABLE`, always non-clustered + NOT ENFORCED |
| 16 | Identity columns for surrogate keys | `IDENTITY(1,1)` like SQL Server | **Not supported** in Fabric — use `ROW_NUMBER()` workaround |
| 17 | V-Order disable in Warehouse | Can toggle ON/OFF freely | **Irreversible** — once OFF, cannot re-enable for Warehouse |
| 18 | `email()` DDM on `.org` address | Preserves original domain | Always masks domain as **`.com`** — use `partial()` to keep real domain |
| 19 | Views mirrored from source database | All objects are mirrored | **Only tables** — views are NOT mirrored |
| 20 | Metadata mirroring copies data | All mirroring copies data | **No** — metadata mirroring creates shortcuts only (e.g., Databricks Unity Catalog) |
| 21 | Materialized view backfill without `async` | Always succeeds | **Can timeout** on large datasets — use `async` for large historical backfills |
| 22 | OneLake Availability ON → rename/alter table | Normal operations continue | **Cannot** rename tables, alter schemas, apply RLS, or delete/truncate |
| 23 | Cloned tables lose DDM/RLS | Must reapply security | Clones **inherit** DDM and RLS from original |
| 24 | `%run NotebookName` vs `notebookutils.notebook.run()` | Same behavior | `%run` = **shared context** (shares variables); `notebookutils.run()` = **separate context** |

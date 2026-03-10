# Performance Optimization — DP-700 Pillar 3 Revision Guide

## Exam Sub-topics Covered
- 3.3.1 Optimize a lakehouse table
- 3.3.2 Optimize a pipeline
- 3.3.3 Optimize a data warehouse
- 3.3.4 Optimize eventstreams and eventhouses
- 3.3.5 Optimize Spark performance
- 3.3.6 Optimize query performance

---

## A. Lakehouse / Delta Table Optimization (3.3.1)

### Three Core Maintenance Operations

| Operation | What It Does | When to Use |
|-----------|-------------|-------------|
| **OPTIMIZE** | Compacts small parquet files into larger, optimal files | After many small writes (append operations) |
| **V-ORDER** | Write-time optimization — groups similar values for faster reads | Gold/analytics layer (read-heavy) |
| **VACUUM** | Removes old unreferenced parquet files | Regularly — reclaim storage |

### OPTIMIZE (Compaction)
Solves the **small file problem** — many small parquet files = slow queries.

```python
# Spark SQL
spark.sql("OPTIMIZE my_table")

# With V-ORDER
spark.sql("OPTIMIZE my_table VORDER")
```

**Why small files happen:** Each append creates new parquet files. Frequent small appends
(e.g., streaming, hourly micro-batches) create hundreds of tiny files.

**Why it matters:** Spark reads files in parallel. Hundreds of tiny files = massive overhead
for each file open/read. Fewer, larger files = faster queries.

### V-ORDER (Vertical Ordering)
Microsoft's proprietary algorithm. Reorders data within parquet files for faster reads.

| Level | Default | Syntax |
|-------|---------|--------|
| **Session** | **ON** | `spark.conf.set("spark.sql.parquet.vorder.enabled", "false")` |
| **Table** | **OFF** | `TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true')` |
| **Cell/Writer** | Follows session | `.option("parquet.vorder.enabled", "true")` |

**Tradeoff:** ~15% slower writes, significantly faster reads.

**Strategy by layer:**

| Layer | V-ORDER | Why |
|-------|---------|-----|
| **Bronze (raw)** | OFF | Write-heavy, rarely queried directly |
| **Silver (cleaned)** | Depends | If queried regularly → ON; if just transitional → OFF |
| **Gold (analytics)** | **ON** | Read-heavy, feeds dashboards + semantic models |

### VACUUM (Cleanup)
Removes parquet files no longer referenced by the current Delta table version.

```python
# Spark SQL — keep last 200 hours of history
spark.sql("VACUUM my_table RETAIN 200 HOURS")

# Or via Delta API
from delta.tables import DeltaTable
dt = DeltaTable.forName(spark, "my_table")
dt.vacuum(retentionHours=200)
```

**Key rules:**
- Default retention: 7 days (168 hours)
- Maximum in UI: 30 days
- After vacuum → **time travel blocked** beyond the retention threshold
- If set too tight (e.g., 2 hours) → may get error/warning (active processes could be using those files)

### Partitioning
Split large tables into partitions based on a column:

```python
df.write.format("delta").partitionBy("Year").saveAsTable("Sales")
```

**Rules:**
- **Don't partition small datasets** → creates small file problem (worse, not better)
- Aim for **~1 GB per partition**
- Choose columns based on **how data is queried** (e.g., partition by date if queries always filter by date)
- Avoid high-cardinality columns (e.g., customer_id → millions of tiny partitions)

### UI-Based Table Maintenance
Right-click a Lakehouse table → **Maintenance** → toggle Optimize + V-Order + Vacuum.

**Problem:** Manual and ad-hoc. Doesn't scale.
**Better:** Automate in a **notebook** on a **pipeline schedule**.

---

## B. Pipeline Optimization (3.3.2)

### Copy Data Activity Settings

| Setting | What It Does | Default |
|---------|-------------|---------|
| **Intelligent Throughput** | CPU allocation (4–256) — higher = faster, costs more CUs | Auto |
| **Degree of Parallelism** | Number of parallel copy threads | 128 |
| **Fault Tolerance** | Skip incompatible rows/files instead of failing entirely | Off |
| **Staging** | Use intermediate storage for better performance | Off |
| **Logging** | Write detailed logs to Azure Blob | Off |

### Retry Settings
Available on Copy Data and Notebook activities:
```
Retry: 3
Retry Interval: 30 seconds
```
Useful for **transient errors** (temporary network/connection issues).

### Error Handling Pattern
```
[Copy Data] → On Success → [Transform]
     │
     └→ On Failure → [Teams Notification]
```
**Best practice:** Use parent-child architecture — handle all notifications in parent.

### Deactivated Activities
Right-click → Deactivate. Useful for debugging:
- Skip working activities
- Marks as **succeeded** by default → downstream on-success activities still run

---

## C. Data Warehouse Optimization (3.3.3)

### V-ORDER in Warehouse
- **ON by default** — good for the read-heavy analytics use case
- Can disable: `ALTER DATABASE CURRENT SET VORDER = OFF`
- **IRREVERSIBLE** — once off, can't turn back on
- Disable only for **write-heavy staging warehouses** where read speed doesn't matter

### Finding Optimization Candidates

| Tool | What It Shows | Access |
|------|-------------|--------|
| **Query Activity → Query Runs** | All queries, cancel long-running | Warehouse UI |
| **Query Activity → Long Running** | Queries sorted by median duration | Warehouse UI |
| **Query Activity → Frequently Run** | Queries sorted by run count | Warehouse UI |
| **Query Insights Schema** | `queryinsights.exec_requests_history` etc. | T-SQL queryable |
| **Capacity Metrics App** | CU consumption per warehouse | Power BI app |

### General Warehouse T-SQL Best Practices
- Avoid `SELECT *` — specify columns
- Use INNER JOIN when you don't need unmatched rows (faster than OUTER)
- Filter early with WHERE (reduce data before joins)
- Use appropriate data types (don't use `varchar(max)` when `varchar(50)` works)
- Primary key constraints (non-clustered, not enforced) help query planner optimize

---

## D. Eventstream & Eventhouse Optimization (3.3.4)

### KQL Query Optimization — The Golden Rule
**Filter and project as EARLY as possible.** Remove rows and columns before expensive operations.

**Bad:**
```kql
SensorData
| join kind=inner Metadata on SensorID
| where ingestion_time() > ago(1h)
| project SensorID, Value
```

**Good:**
```kql
SensorData
| where ingestion_time() > ago(1h)
| project SensorID, Value, Timestamp
| join kind=inner Metadata on SensorID
```

### KQL Performance Best Practices

| Do This | Not This | Why |
|---------|----------|-----|
| `has` | `contains` | `has` = indexed term match. `contains` = slow substring scan. |
| `==` (case sensitive) | `=~` (case insensitive) | Exact match uses index. |
| `has_cs` | `has` | Case-sensitive is even faster. |
| `project` early | `project` late | Fewer columns = less data through pipeline. |
| `where` early | `where` after join | Filter BEFORE expensive joins. |
| `ago(1h)` (narrow range) | Full table scan | KQL is time-indexed — use it. |
| Materialized views | Repeated heavy aggregations | Pre-computed = instant. |
| Appropriate retention policy | Unlimited retention | Less data = faster queries + lower cost. |
| Appropriate caching policy | Everything in hot cache | Tune hot/cold ratio for cost vs speed. |

### Eventstream Optimization
- Use **Manage Fields** to drop unneeded columns and fix types EARLY
- Split to multiple destinations if needed (one for real-time KQL, one for archive Lakehouse)
- Use **Group By windows** to reduce data volume before writing to KQL (if raw events aren't needed)

### Eventhouse Cost Optimization
- **Reduce caching policy** — less hot cache = cheaper
- **Set retention policy** — auto-delete old data
- **Review minimum consumption** setting
- Monitor via **Capacity Metrics App** (RTI is a heavy CU consumer)

---

## E. Spark Performance Optimization (3.3.5)

### When to Create Custom Pools

| Symptom | Solution |
|---------|---------|
| Starter pool nodes always maxed out | Larger custom pool |
| Multiple heavy jobs competing | Separate pools per workload |
| Data science / ML training needs | Custom pool with larger nodes |
| Need faster startup? | Keep starter pool (custom pools are slower to start) |

### Environment Configuration
- Set **appropriate node size** for the workload
- Enable **Native Execution Engine** for compatible queries (faster but not all functions supported)
- Pre-install libraries to avoid `pip install` overhead at runtime

### Session Optimization
- **Session tags** (pipeline) — share one Spark session across notebook activities
- **High concurrency** (interactive) — share session across multiple notebooks
- **%run** — run child notebook in same context (even shares variables)
- All reduce Spark session startup overhead

### Reserve Maximum Cores
- **ON:** Reserves max resources upfront → reliable for this job, blocks resources for others
- **OFF (default):** Optimistic planning → better sharing, might be slower under contention

### Code-Level Optimizations
- Avoid `collect()` on large datasets (brings all data to driver — can OOM)
- Use `repartition()` before write if partitions are uneven
- Cache only DataFrames used multiple times: `df.cache()`
- Prefer `spark.sql()` for complex joins (optimizer works better)
- Use Delta `MERGE` instead of full overwrite for incremental loads

---

## F. General Query Performance (3.3.6 — Cross-Engine)

### T-SQL (Warehouse)
- Avoid `SELECT *`
- Use appropriate JOINs (INNER fastest when unmatched rows not needed)
- Filter with WHERE before joins
- Check Query Activity tab for candidates
- V-ORDER on for read-heavy tables

### KQL (Eventhouse)
- `where` and `project` early
- `has` over `contains`
- Case-sensitive operators
- Materialized views for dashboards
- Narrow time ranges

### PySpark (Lakehouse)
- OPTIMIZE + V-ORDER for read-heavy tables
- VACUUM regularly for storage cleanup
- Partition large tables (~1 GB per partition)
- Cache frequently-used DataFrames
- Use appropriate write modes (append vs overwrite)

---

## G. Optimization by Layer (Medallion Architecture)

| Layer | Optimization Priority | Techniques |
|-------|----------------------|------------|
| **Bronze (raw)** | Fast writes | V-ORDER OFF, append mode, minimal transforms |
| **Silver (cleaned)** | Balanced | OPTIMIZE regularly, partition if large |
| **Gold (analytics)** | Fast reads | V-ORDER ON, OPTIMIZE, materialized views (KQL), appropriate indexes |

---

## H. Exam Decision Quick Reference

| If the question asks about... | Answer |
|------------------------------|--------|
| "Small file problem in Lakehouse" | **OPTIMIZE** (compaction) |
| "Speed up reads on gold layer" | **V-ORDER** (write-time optimization) |
| "Reclaim storage / remove old files" | **VACUUM** |
| "VACUUM and time travel conflict" | Vacuum removes files needed for time travel beyond retention |
| "Write-heavy staging warehouse" | Turn V-ORDER **OFF** |
| "V-ORDER off in warehouse is reversible?" | **No — irreversible** |
| "Pipeline Copy Data is slow" | Increase **Intelligent Throughput** + **parallelism** |
| "Pipeline fails on bad rows" | Enable **fault tolerance** (skip incompatible rows) |
| "KQL query is slow on large table" | Filter early (`where`), project early, use `has` not `contains` |
| "Dashboard queries slow on KQL" | **Materialized views** |
| "Reduce Eventhouse costs" | Lower **caching policy**, set **retention policy** |
| "Spark session startup is slow in pipeline" | Use **session tags** |
| "Optimize Spark for large concurrent workloads" | **Custom pools** + **environments** |
| "Don't partition small datasets" | Correct — creates small file problem |
| "Partition column choice" | Based on **query patterns** (e.g., date if queries filter by date) |

---

## I. Dataflow Gen2 Optimization

| Technique | What It Does |
|-----------|-------------|
| **Fast Copy** | Uses Copy Data infrastructure internally — faster ingestion |
| **Staging** | Write to staging store first → transform → write final (better for large data) |
| **One query per dataflow** | Split complex multi-table dataflows into separate ones |
| **Switch tool** | If still slow → consider Notebook or Pipeline (lower CU, more control) |

**CU consumption ranking (high to low):**
Dataflow Gen2 > Copy Job > Data Pipeline > Notebook (most efficient)

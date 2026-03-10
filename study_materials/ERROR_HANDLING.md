# Error Handling — DP-700 Pillar 3 Revision Guide

## Exam Sub-topics Covered
- 3.2.1 Identify and resolve pipeline errors
- 3.2.2 Identify and resolve dataflow errors
- 3.2.3 Identify and resolve notebook errors
- 3.2.4 Identify and resolve eventhouse errors
- 3.2.5 Identify and resolve eventstream errors
- 3.2.6 Identify and resolve T-SQL errors
- 3.2.7 Identify and resolve shortcut errors

---

## A. Pipeline Errors (3.2.1)

### Where to Look
1. **Monitoring Hub** → filter by pipelines → click failed run
2. **Activity Summary** → see which specific activity failed + error message
3. **Inputs/Outputs** → inspect exact data being passed between activities

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| Connection failure | Source database moved, credentials changed, gateway down | Update connection details in Copy Data activity |
| Dynamic expression error | `@item().propertyName` — property doesn't exist in data | Check **Inputs/Outputs** to see actual data structure |
| Type mismatch | Source column type changed, destination schema differs | Fix column mapping in Copy Data activity |
| Timeout | Large dataset, slow source | Increase timeout setting on activity |
| Activity in For Each fails | One iteration fails, kills the whole loop | Enable **fault tolerance** and/or **retry settings** |

### Resilience Settings

| Setting | Where | What It Does |
|---------|-------|-------------|
| **Retry** | Copy Data, Notebook activities | Retry N times with interval (e.g., 3 retries, 30s interval) |
| **Fault tolerance** | Copy Data → Settings tab | Skip incompatible rows/files instead of failing |
| **Timeout** | Per activity | Max execution time before failure |

### Error Notification Pattern
```
[Activity] → On Failure → [Office 365 / Teams Activity] — send alert
```

**Best practice:** Use **parent-child architecture** — handle all notifications in the
parent pipeline, not on every individual activity.

### Custom Logging
Use **Script activity** (T-SQL) or **KQL Script activity** to write error details to
a logging table for historical analysis.

---

## B. Dataflow Gen2 Errors (3.2.2)

### Where to Look
1. **Refresh icon** — warning icon next to timestamp means failure
2. **Right-click → Refresh History** — see all historic refreshes
3. **Click into failed refresh** → table-level breakdown showing which query/table failed
4. **Error message** — shown inline

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| "Type of column X doesn't match" | Column data type changed in source or destination schema | Fix data type mapping in Power Query / Manage Fields |
| "Cannot update the table" | Schema evolution issue | Check if destination table schema is locked |
| Connection timeout | Large dataset, slow source | Enable **staging** or **Fast Copy** for better performance |
| Mashup document error | M query logic issue | Check Power Query transformations |

### Optimization as Error Prevention
- **Fast Copy** — reduces ingestion failures on large datasets
- **Staging** — intermediate write reduces timeout risk
- **One query per dataflow** — isolates failures to specific queries

---

## C. Notebook / Spark Errors (3.2.3)

### Where to Look
1. **Monitoring Hub** → filter by notebooks → click failed run
2. **Monitor Run Series** → performance trends + **anomaly detection** (auto-flags unusual runs)
3. **Spark History Server** →
   - **Event Timeline** — visual timeline of all jobs (succeeded/failed)
   - **Graph tab** — query plan view (find bottlenecks)
   - **Diagnostics tab** — detect **data skew** and **time skew**

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| OutOfMemory (OOM) | Dataset too large for driver/executor memory | Increase node size (custom pool), repartition data, avoid `collect()` |
| Data skew | One partition has vastly more data than others | Repartition on a better column, use salting techniques |
| Time skew | Some tasks take much longer than others | Check for uneven partition sizes |
| Session timeout | Idle too long | Increase session timeout in workspace settings |
| Library import error | Package not installed | Add to Environment libraries or use inline `%pip install` |
| FileNotFoundError | Wrong path, file moved/deleted | Check Lakehouse file path, use `notebookutils.fs.ls()` to verify |
| Delta MERGE fails | Using DataFrame instead of DeltaTable | Use `DeltaTable.forName()` not `spark.read` |

### Skew Detection
The **Diagnostics tab** in Spark History Server shows:
- **Data skew** — one executor processing much more data than others → solution: repartition
- **Time skew** — one task taking much longer → solution: check partition sizes, look for large partitions

---

## D. Eventhouse / KQL Errors (3.2.4)

### Where to Look
1. **`.show ingestion failures`** — KQL management command for ingestion errors
2. **`.show queries`** — see running/recent queries
3. **Query Stats tab** — after running a query, check hot/cold cache usage
4. **Workspace Monitoring Eventhouse** — historical query/ingestion logs (costs extra CUs)

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| Ingestion failure (schema mismatch) | Incoming data columns don't match table schema | Fix eventstream **Manage Fields** types or update table schema |
| Query timeout | Unoptimized query on large data | Filter/project early, use materialized views, narrow time range |
| `.clear table` blocked | OneLake availability is ON for that table | Disable OneLake availability → clear → re-enable |
| Can't rename table | OneLake availability is ON | Disable OneLake availability → rename → re-enable |
| Can't alter schema | OneLake availability is ON | Disable OneLake availability → alter → re-enable |
| Capacity throttling | Too many CUs consumed by RTI workload | Optimize queries, reduce caching policy, review retention |
| Materialized view timeout | Large backfill without `async` | Use `async` keyword when creating materialized views |

### The OneLake Availability Error Pattern
Many KQL errors relate to OneLake availability blocking operations:

```
Error: "Cannot perform operation X on table Y"
→ Check: Is OneLake availability ON?
→ Fix: Disable OneLake availability → do the operation → re-enable
```

---

## E. Eventstream Errors (3.2.5)

### Where to Look
1. **Data Insights** tab (bottom panel, live mode) — 4 metrics
2. **Runtime Logs** (click destination card in live mode) — errors/warnings/info
3. **Node status** (live mode) — each node shows Active or error state

### Diagnostic Logic

```
Is data arriving?
  → Check Data Insights: incoming messages > 0?
    → YES: Source is fine. Check transformations/destinations.
    → NO: Source is down or disconnected.

Is data reaching the destination?
  → Check Data Insights: outgoing messages > 0?
    → YES: End-to-end is working.
    → NO: Something between source and destination is broken.
      → Check each node status in live mode.
      → Click the failing node → check Runtime Logs.
```

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| Output failure | Destination table schema mismatch | Check Manage Fields types, verify KQL table schema |
| No incoming messages | Source disconnected (Event Hub, IoT Hub down) | Check source connection, verify Event Hub is running |
| Aggregation columns unavailable | Data types are strings (not numeric) | Add **Manage Fields** node FIRST to cast types |
| Destination not active | KQL table doesn't exist yet | Create the table first, or let eventstream create it |

---

## F. T-SQL / Warehouse Errors (3.2.6)

### Where to Look
1. **Query Activity Tab** → Query Runs → scan for failed queries
2. **Query Activity Tab** → Long Running Queries → find slow candidates
3. **Query Insights Schema** → T-SQL queryable views for programmatic analysis
4. **Capacity Metrics App** → CU consumption spikes

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| `PRIMARY KEY` in CREATE TABLE | Not supported in Fabric — must use ALTER TABLE | Use `ALTER TABLE ADD CONSTRAINT ... NOT ENFORCED` |
| `IDENTITY(1,1)` column | Not supported in Fabric | Use `ROW_NUMBER()` workaround for surrogate keys |
| Cross-database query fails | Workspaces differ | Both must be in **same workspace** |
| "Cannot write to SQL endpoint" | Lakehouse SQL endpoint is read-only | Write via PySpark, not T-SQL |
| DDM not masking for Contributors | Expected behavior — Contributors see unmasked by default | Use `REVOKE UNMASK` if needed |
| V-ORDER off and want to re-enable | Irreversible for warehouse-level setting | Cannot re-enable — would need to recreate warehouse |

---

## G. Shortcut Errors (3.2.7)

### Common Errors & Resolutions

| Error | Cause | Resolution |
|-------|-------|------------|
| File not found / data not loading | External source connectivity issue (S3, GCS) | Check connection credentials, network rules |
| Cache expired — slow query | File not accessed for 24 hours, cache removed | Expected — will be re-fetched on next access |
| Large file not cached | File > 1 GB | Expected — files > 1 GB are never cached, always fetched from source |
| ADLS Gen2 shortcut not caching | Expected behavior | ADLS Gen2 doesn't use caching (already in Azure) |
| KQL table not available for shortcut | OneLake availability not enabled | Enable OneLake availability on KQL database/table |
| No shortcut sources showing | Missing permissions | Need "Read all Apache Spark" permission on source Lakehouse |

---

## H. Error Handling Across All Items — Quick Decision Guide

| Symptom | → Check Here First |
|---------|-------------------|
| Pipeline failed | Monitoring Hub → Activity Summary → error message |
| Dynamic expression wrong output | Activity Summary → **Inputs/Outputs** panel |
| Dataflow refresh failed | Right-click → **Refresh History** → table-level detail |
| Notebook failed | Monitoring Hub → **Spark History Server** → event timeline |
| Spark job slow/skewed | Spark History Server → **Diagnostics** tab (data skew/time skew) |
| Spark performance degraded over time | **Monitor Run Series** → anomaly detection |
| Events stopped flowing | Eventstream → **Data Insights** (incoming vs outgoing) |
| Eventstream destination failing | Click destination card → **Runtime Logs** |
| KQL ingestion errors | `.show ingestion failures` management command |
| KQL table operation blocked | OneLake availability is ON → disable first |
| Warehouse query slow | **Query Activity Tab** → Long Running Queries |
| Shortcut data not loading | Check source connectivity + file size (>1 GB = no cache) |
| Everything slow across workspace | **Capacity Metrics App** → check for throttling |

---

## I. Resilience Best Practices (Exam Patterns)

### "Build a resilient pipeline"
- Add **retry settings** on Copy Data and Notebook activities
- Enable **fault tolerance** (skip bad rows/files)
- Use **parent-child architecture** with centralized error handling
- Add **On Failure** notifications (Teams/email)

### "Monitor and alert on failures"
- Use **On Failure** dependency → **Office 365 / Teams** activity in pipeline
- Use **Activator** for streaming data condition alerts
- Use **Real-Time Hub** job events for cross-item monitoring

### "Identify optimization candidates"
- **Warehouse:** Query Activity Tab (long-running + frequent queries)
- **KQL:** `.show queries` + Workspace Monitoring Eventhouse query logs
- **Spark:** Monitor Run Series (anomaly detection, trends over time)
- **Capacity:** Capacity Metrics App (which items consume most CUs)

# DP-700 Last Minute — Pillar 3: Monitor and Optimize an Analytics Solution

Read this 30 minutes before the exam. Covers monitoring tools, error handling for
all item types, and performance optimization across all engines.

---

## 1. Three Monitoring Levels

| Level | Tool | What It Shows |
|-------|------|-------------|
| **Tenant** | Monitoring Hub | All item runs (pass/fail), clickthrough per item type |
| **Capacity** | Capacity Metrics App | CU consumption, throttling, burndown |
| **Workspace** | Workspace Monitoring Eventhouse (preview) | KQL logs, ingestion results — costs extra CUs |

---

## 2. Monitoring Hub — Clickthrough by Item Type

| Item | What You See When You Click In |
|------|-------------------------------|
| **Pipeline** | Activity summary, per-activity status, error messages, inputs/outputs |
| **Notebook** | Links to Monitor Run Series + Spark History Server |
| **Semantic Model** | Refresh details + failure reason |
| **Dataflow** | Table-level success/failure |

---

## 3. Capacity Metrics App — Throttling

| CU > 100% for... | Effect |
|-------------------|--------|
| ~10 minutes | Rejects **interactive** jobs (UI clicks) |
| Longer | Rejects **background** jobs (scheduled pipelines, refreshes) |

After throttling: **burndown** — overuse is "paid back" from future capacity allowance.

---

## 4. Spark Monitoring — Three Tools

| Tool | Use For |
|------|---------|
| **Monitoring Hub** | Did it pass or fail? |
| **Monitor Run Series** | Performance trends over time + **anomaly detection** |
| **Spark History Server** | Deep dive: event timeline, query plan (Graph tab), **data skew + time skew** (Diagnostics tab) |

---

## 5. Eventstream Monitoring

| Tool | Where | Use For |
|------|-------|---------|
| **Data Insights** | Bottom panel, live mode | Incoming vs outgoing messages (is data flowing?) |
| **Runtime Logs** | Click destination card, live mode | Error/warning details |
| **Node status** | Live mode | Which node is Active vs broken |

---

## 6. Warehouse Query Monitoring

| Tool | What |
|------|------|
| **Query Activity → Query Runs** | All queries, **cancel** long-running |
| **Query Activity → Long Running** | Sorted by median duration (optimization candidates) |
| **Query Activity → Frequently Run** | Sorted by run count |
| **Query Insights Schema** | T-SQL queryable: `queryinsights.exec_requests_history` |

---

## 7. Where to Look for Each Error

| Symptom | → Check |
|---------|---------|
| Pipeline failed | Monitoring Hub → Activity Summary |
| Dynamic expression wrong | Activity Summary → **Inputs/Outputs** |
| Dataflow refresh failed | Right-click → **Refresh History** → table detail |
| Notebook/Spark failed | Spark History Server → event timeline |
| Spark slow/skewed | Spark History Server → **Diagnostics** tab |
| Events stopped flowing | Eventstream → **Data Insights** |
| Eventstream destination failing | Click destination card → **Runtime Logs** |
| KQL ingestion errors | `.show ingestion failures` |
| KQL table operation blocked | OneLake availability ON → disable first |
| Warehouse query slow | **Query Activity Tab** |
| Everything slow | **Capacity Metrics App** (throttling?) |

---

## 8. Pipeline Resilience Settings

| Setting | Purpose |
|---------|---------|
| **Retry** (Copy Data, Notebook) | Retry N times with interval — for transient errors |
| **Fault tolerance** (Copy Data) | Skip bad rows/files instead of failing |
| **On Failure → Teams/Email** | Alert on error |
| **Parent-child architecture** | Centralize error handling in parent pipeline |

---

## 9. Lakehouse / Delta Optimization

| Operation | What | When |
|-----------|------|------|
| **OPTIMIZE** | Compact small files into larger ones | After many small writes (small file problem) |
| **V-ORDER** | Write-time optimization for faster reads | Gold/analytics layer |
| **VACUUM** | Remove old unreferenced parquet files | Regularly — reclaim storage |
| **Partitioning** | Split table by column | Large tables only (~1 GB per partition) |

---

## 10. V-ORDER Strategy by Layer

| Layer | V-ORDER | Why |
|-------|---------|-----|
| **Bronze** | OFF | Write-heavy |
| **Silver** | Depends | If queried → ON |
| **Gold** | **ON** | Read-heavy, feeds dashboards |

---

## 11. V-ORDER — Warehouse vs Lakehouse

| | Warehouse | Lakehouse |
|---|---|---|
| Default | **ON** | Session: ON, Table: OFF |
| Disable | `ALTER DATABASE SET VORDER = OFF` | Per session/table/cell |
| Reversible? | **NO — irreversible!** | Yes |

---

## 12. VACUUM Key Rules

- Removes old parquet files → frees storage
- After vacuum → **time travel blocked** beyond retention threshold
- Default retention: 7 days. Max in UI: 30 days.
- Don't set too tight (e.g., 2 hours) — active processes may be using those files

---

## 13. Partitioning Rules

- **Don't partition small datasets** → creates small file problem (worse, not better)
- Aim for **~1 GB per partition**
- Choose columns based on **query patterns** (filter columns)
- Avoid high-cardinality columns (millions of tiny partitions)

---

## 14. KQL Query Optimization — Golden Rule

**Filter and project EARLY.** Remove rows/columns before expensive joins.

```
Bad:  Table | join ... | where ... | project ...
Good: Table | where ... | project ... | join ...
```

| Do | Don't | Why |
|----|-------|-----|
| `has` | `contains` | Indexed term match vs slow substring |
| `==` | `=~` | Case-sensitive is faster |
| `where` early | `where` after join | Filter before expensive ops |
| `project` early | Include all columns | Less data through pipeline |
| Materialized views | Repeated heavy aggregations | Pre-computed = instant |
| `ago(1h)` narrow range | Full table scan | KQL is time-indexed |

---

## 15. Pipeline Copy Data Optimization

| Setting | What | Default |
|---------|------|---------|
| **Intelligent Throughput** | CPU allocation (4–256) | Auto |
| **Degree of Parallelism** | Parallel copy threads | 128 |
| **Fault Tolerance** | Skip bad rows/files | Off |
| **Staging** | Intermediate storage | Off |

---

## 16. Dataflow Gen2 Optimization

| Technique | Effect |
|-----------|--------|
| **Fast Copy** | Uses Copy Data infrastructure — faster |
| **Staging** | Better for large data/heavy transforms |
| **One query per dataflow** | Isolate failures, easier debugging |
| **Switch tool** | Notebook/Pipeline = lower CU, more control |

CU consumption ranking: Dataflow Gen2 > Copy Job > Pipeline > Notebook (most efficient).

---

## 17. Eventhouse Cost Optimization

- **Reduce caching policy** → less hot cache = cheaper
- **Set retention policy** → auto-delete old data
- **Review minimum consumption** setting
- RTI is a **heavy CU consumer** — monitor with Capacity Metrics App

---

## 18. Alerts — Three Methods

| Method | For | How |
|--------|-----|-----|
| **On Failure → Teams/Email** | Pipeline errors | Pipeline activity dependency |
| **Activator** | Streaming data conditions | Eventstream destination |
| **Real-Time Hub** | Job events, OneLake events | Configure trigger → pipeline/alert |

---

## 19. TOP EXAM TRAPS — Pillar 3

| # | Trap / Trick | What They Want You to Pick Wrong | Correct Answer |
|---|-------------|--------------------------------|----------------|
| 1 | V-ORDER OFF in Warehouse is reversible? | Can toggle ON/OFF freely | **Irreversible** — once OFF, cannot re-enable. Must recreate warehouse |
| 2 | Partition small datasets for performance | Partitioning always helps | **No** — creates small file problem (worse, not better). Only partition large tables (~1 GB/partition) |
| 3 | VACUUM then query old data via time travel | Time travel still works | **Blocked** — VACUUM removes files needed for time travel beyond retention threshold |
| 4 | Capacity Metrics App shows real-time data | Updates continuously | Updates **once per day** at midnight (can manually refresh) |
| 5 | Workspace Monitoring Eventhouse is free | Built-in like Query Activity | **Costs extra CUs** — it's a real Eventhouse consuming capacity |
| 6 | Find data skew in Spark | Monitoring Hub or Monitor Run Series | **Spark History Server → Diagnostics tab** (shows data skew + time skew) |
| 7 | Detect performance degradation over time (Spark) | Spark History Server | **Monitor Run Series** — has anomaly detection that auto-flags unusual runs |
| 8 | Find KQL ingestion errors | Monitoring Hub | **`.show ingestion failures`** — KQL management command (dot command) |
| 9 | Check Eventstream Runtime Logs | Open eventstream in edit mode | Only available in **live mode** (not edit mode) |
| 10 | OneLake availability ON → `.clear table` | Normal operation | **Blocked** — also blocks rename, alter schema, apply RLS, delete/truncate. Must disable first |
| 11 | `contains` vs `has` for KQL performance | `contains` is fine | `has` is **fast** (indexed term match); `contains` is **slow** (full substring scan) |
| 12 | Throttling rejects all jobs immediately | Background + interactive at same time | **Stage 1**: interactive jobs rejected first. **Stage 2**: then background jobs |
| 13 | Debug pipeline dynamic expressions | Look at error message only | Check **Inputs/Outputs** panel — shows exact JSON data flowing between activities |
| 14 | Dataflow Gen2 is CU-efficient | Low-code = low cost | **Highest CU consumer** of all data tools. Ranking: Dataflow Gen2 > Copy Job > Pipeline > Notebook |
| 15 | Deactivated pipeline activity = skipped | Downstream On Success won't run | Treated as **succeeded** — downstream On Success activities WILL run |
| 16 | Which Spark monitoring tool for trends? | Spark History Server | **Monitor Run Series** — shows duration + bytes over time, executor details |
| 17 | OPTIMIZE solves slow reads directly | Just run OPTIMIZE | OPTIMIZE = compaction (small file problem). For read speed, also need **V-ORDER** |
| 18 | Default VACUUM retention | 30 days | **7 days** (168 hours). Max in UI: 30 days |
| 19 | Pipeline retry for permanent errors | Retry will fix it | Retry only helps **transient** errors (network, timeout). For permanent errors, fix root cause |
| 20 | Materialized view without `async` on large data | Always succeeds | **Can timeout** — use `async` keyword for large historical backfills |
| 21 | Semantic model refresh monitoring from notebook | Not possible | `fabric.list_refresh_requests()` via **Semantic Link** returns DataFrame of all refresh runs |
| 22 | KQL `where` after `join` is fine | Order doesn't matter | Filter EARLY (`where` before `join`) — reduces data volume before expensive operations |
| 23 | Bronze layer should have V-ORDER ON | All layers benefit from V-ORDER | Bronze = write-heavy → V-ORDER **OFF**. Gold = read-heavy → V-ORDER **ON** |
| 24 | Custom Spark pool starts faster than starter pool | Custom = more control = faster | **Starter pool ~10s** (fast). Custom pool = **several minutes** (slower startup) |

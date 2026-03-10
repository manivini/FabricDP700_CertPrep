# DP-700 Last Minute KQL Concepts — Quick Refresh

These are the tricky concepts and common confusions captured during your study sessions.
Read this 30 minutes before the exam.

---

## 1. Eventhouse vs KQL Database vs Query Set

| Item | What It Is |
|------|-----------|
| **Eventhouse** | Logical container (folder) of KQL databases. Doesn't store data. |
| **KQL Database** | Actual data store. Tables, views, functions live here. |
| **KQL Query Set** | Saved KQL queries (like a notebook). Auto-created with Eventhouse. |

One Eventhouse → many KQL databases. One KQL database → many tables.

---

## 2. `has` vs `contains` — The #1 KQL Exam Trap

| Operator | Searches for | Indexed? | Speed |
|----------|-------------|----------|-------|
| `has` | Whole **terms** (words) | YES | **Fast** |
| `contains` | **Substrings** | NO | **Slow** |

**Example:** String = "Worlds End Place"
- `has "End"` → ✅ Match (End is a term)
- `has "en"` → ❌ No match (en is not a whole term)
- `contains "en"` → ✅ Match (en is a substring inside "End")
- `contains "End"` → ✅ Match

**Always prefer `has` over `contains`.** Only use `contains` when you need substring matching.

---

## 3. KQL Default Sort = DESCENDING (Opposite of PySpark!)

| Language | Default sort order |
|----------|--------------------|
| KQL | **Descending** (high to low) |
| PySpark | **Ascending** (low to high) |
| T-SQL | Unspecified (must declare `ASC` or `DESC`) |

In KQL, `| sort by Col` = descending. To go ascending: `| sort by Col asc`

---

## 4. OneLake Availability — 5 Key Facts

1. **NOT enabled by default** — you must turn it on manually
2. Data stored in **BOTH** native KQL format AND OneLake as Delta Parquet
3. **Does NOT backfill existing data** (for exam purposes — only new tables)
4. When ON: **cannot** rename tables, alter schemas, apply RLS, delete/truncate/purge
5. Retention policy from KQL database **also applies** to the Delta files in OneLake

---

## 5. Materialized Views — Backfill & Async

| Scenario | Result |
|----------|--------|
| `backfill = false` (default) | View only has data ingested AFTER creation |
| `backfill = true`, NO `async` | View waits for full backfill. **Can TIMEOUT on large data.** |
| `backfill = true`, WITH `async` | View available immediately. Backfill runs in background. |
| `effectiveDateTime` | Limits how far back to backfill (e.g., last 3 months) |

**Exam answer:** Without `async`, creating a materialized view **can fail or timeout** if
backfilling a very large historical dataset. → **TRUE**

---

## 6. Management Commands Start With `.` (Dot)

```kql
.show tables                                    -- List tables
.create table T (Col1: int, Col2: string)       -- Create table
.ingest inline into table T <| 1, "hello"       -- Insert data
.drop table T                                   -- Drop table
.create materialized-view ...                   -- Create mat view
.drop materialized-view MyView                  -- Drop mat view
.clear table T data                             -- Clear data (NOT drop)
.show materialized-views                        -- List all mat views
```

Regular KQL queries (select/filter/aggregate) do NOT start with dot.
Management commands (create/drop/alter/ingest) DO start with dot.

---

## 7. Retention vs Caching — Don't Confuse!

| Policy | Controls | Analogy |
|--------|----------|---------|
| **Retention** | When data is **deleted** forever | "Throw away after 30 days" |
| **Caching** | What's in fast **SSD storage** | "Keep last 7 days on the fast shelf" |

**Rule:** Cache period ≤ Retention period. Always.

---

## 8. Eventstream Operations

| Operation | When to Use |
|-----------|------------|
| **Manage Fields** | FIRST — fix data types, select columns |
| **Filter** | Remove unwanted events |
| **Group By** | Aggregate over time windows (tumbling, hopping, sliding, session, snapshot) |
| **Aggregate** | Recalculate on every single new event (aggressive) |
| **Expand** | Flatten arrays into rows |
| **Join** | Combine two streams on a key |
| **Union** | Stack two streams with same schema |

**If aggregation columns aren't available** → data types are wrong → add Manage Fields first.

---

## 9. Five Window Types

| Window | Fixed Length? | Overlap? | Use Case |
|--------|-------------|----------|----------|
| **Tumbling** | Yes | No | Simple periodic aggregation (every 1 min) |
| **Hopping** | Yes | Yes | Finer-grain analysis (60s window, 30s hop) |
| **Sliding** | Yes | Yes (every event) | Alert when condition met in any window |
| **Session** | No (variable) | No | User activity sessions, bursty IoT |
| **Snapshot** | No (variable) | No | Point-in-time aggregate of bursty data |

**Sliding + Filter** = common pattern. Without a filter, sliding produces massive output.

---

## 10. KQL Optimization Golden Rules

1. **`where` early** — filter rows before joins or aggregations
2. **`project` early** — drop unneeded columns before expensive operations
3. **`has` over `contains`** — term index vs substring scan
4. **`==` over `=~`** — case-sensitive is faster than case-insensitive
5. **Narrow time ranges** — `ago(1h)` beats full table scan
6. **Materialized views** — pre-compute repeated dashboard aggregations
7. **Cast to `todouble()`** — for division (avoid integer division returning 0)

---

## 11. When to Choose What (Decision Matrix)

| If the question mentions... | → Choose |
|----------------------------|----------|
| "Time-series", "IoT", "telemetry", "sensors" | **Eventhouse / KQL Database** |
| "Millions of events per second" | **Eventhouse** |
| "Real-time dashboard" | **Eventhouse + KQL Query Set** |
| "Geospatial analysis" | **Eventhouse** |
| "Star schema", "dimensional model" | **Warehouse** |
| "T-SQL team", "multi-table transactions" | **Warehouse** |
| "PySpark", "ML", "big data transformations" | **Lakehouse** |
| "Unstructured data (images, files)" | **Lakehouse Files area** |
| "Minimize development effort" + streaming | **Eventstream** |
| "Complex streaming transformations" | **Spark Structured Streaming** |
| "Migrate from Databricks" | **Spark Structured Streaming** |

---

## 12. Streaming Architecture — Medallion Pattern in RTI

```
Raw Table (Bronze)  →  [Update Policy]  →  Cleaned (Silver)
                                               ↓
                                       [Materialized View]
                                               ↓
                                       Aggregates (Gold)
                                               ↓
                                       Dashboard / Alerts
```

- **Update Policy** = auto-propagate from one table to another on ingestion
- **Materialized View** = pre-computed aggregation (Silver → Gold)
- Silver layer is typically **mirrored to OneLake** for cross-engine access

---

## 13. Eventhouse Monitoring & Errors

| Tool | What It Shows |
|------|-------------|
| **Capacity Metrics App** | CU consumption for RTI items |
| **Workspace Monitoring Eventhouse** | KQL query logs, ingestion results, command logs |
| **Eventstream Data Insights** | Incoming/outgoing messages and bytes |
| **Eventstream Runtime Logs** | Errors, warnings, info from the stream engine |
| **Query Stats tab** | Hot/cold cache usage for individual queries |

---

## 14. OneLake Availability Limitations (Memorize!)

When ON, you **CANNOT**:
- ❌ Rename tables
- ❌ Alter schemas
- ❌ Apply row-level security
- ❌ Delete / truncate / purge data
- ❌ Clear table data (`.clear table T data` fails)

**Fix:** Turn OFF OneLake availability → do the operation → turn it back ON.

---

## 15. KQL from Pipelines

| Pipeline Activity | What It Runs | Engine |
|-------------------|-------------|--------|
| **KQL Script** | Inline KQL commands | KQL |
| **Notebook** | Spark notebook | Spark |
| **Script** | Inline T-SQL | SQL |
| **Stored Procedure** | Saved T-SQL | SQL |

Use **KQL Script** activity to: ingest data inline, run management commands, log events.

---

## 16. Project vs Extend

| Operator | What It Does | Changes Column Count? |
|----------|-------------|----------------------|
| `project` | Select specific columns (drops others) | Reduces columns |
| `extend` | Add new calculated column (keeps all existing) | Adds column |
| `project-away` | Remove specific columns (keep the rest) | Reduces columns |

---

## 17. Summarize Aggregation Functions

| Function | What | Example |
|----------|------|---------|
| `count()` | Count rows | `summarize count()` |
| `countif(condition)` | Conditional count | `summarize countif(Status == "Error")` |
| `sum(Col)` | Sum | `summarize sum(Amount)` |
| `avg(Col)` | Average | `summarize avg(Temperature)` |
| `min(Col)` / `max(Col)` | Min/Max | `summarize min(Price)` |
| `dcount(Col)` | Distinct count | `summarize dcount(UserID)` |
| `percentile(Col, N)` | Nth percentile | `summarize percentile(Duration, 95)` |

---

## 18. Common Exam Traps

- OneLake availability is **NOT** enabled by default → must turn on manually
- `backfill = false` does NOT apply a "7-day look back" → it means NO historical data
- `has` matches **whole terms**, NOT substrings → use `contains` for substrings
- KQL default sort is **DESCENDING** (opposite of PySpark which is ASCENDING)
- `.clear table` fails when OneLake availability is ON
- Without `async`, large materialized view backfills **can timeout**
- `contains` is **slow** because it's NOT indexed — avoid on large tables
- Update policies and materialized views are **KQL-only** concepts (not T-SQL/PySpark)
- Caching period **cannot exceed** retention period
- Eventstream Manage Fields must be FIRST to fix data types before aggregation- Fabric Warehouse has **no triggers and no update policies** — those are KQL-only
- KQL functions are **read-only** — no data modification (no stored procedures in KQL)
- `countif()` does NOT filter rows — groups with 0 matches still appear (with count = 0)
- T-SQL `ORDER BY` defaults to ASC when direction is omitted (KQL defaults to DESC)
- `todouble()` and `toreal()` are identical — just aliases
- Manage Fields is a **visual UI** (like Power Query), not KQL code
- Eventstream **Aggregate** fires on every event; **Group By** fires per time window
- Eventstream transforms = in-flight (before storage); KQL queries = on stored data
- OneLake availability + retention policy = **Delta files in OneLake also get deleted**

---

## 19. SQL Server ↔ KQL Analogy (Session Clarification)

| SQL Server | KQL Equivalent |
|-----------|---------------|
| SQL Server instance | **Eventhouse** |
| SQL Database | **KQL Database** |
| Tables | **Tables** |
| Views | No regular views — only **Materialized Views** |
| Stored Procedures | **Functions** (read-only, parameterized) |
| SSMS query window | **KQL Query Set** |
| SQL Agent jobs | **Eventstream + Update Policies** |
| Triggers | **Update Policies** (auto-propagate on ingestion) |

---

## 20. OneLake Availability vs Dual-Destination Eventstream

| | OneLake Availability | Dual-Destination Eventstream |
|---|---|---|
| **Purpose** | Cross-engine access (Spark reads KQL data) | Long-term archival |
| **Data lifespan** | Deleted by retention policy (same as KQL) | Lakehouse copy lives forever |
| **Extra ingestion cost** | No — auto-replication | Yes — writing to two destinations |
| **Setup** | Toggle ON | Configure second branch in eventstream |
| **Need shortcut?** | Yes — to access from Lakehouse | No — data is already in Lakehouse |

---

## 21. Shortcuts — Cross-Item Access Layer

- OneLake is shared storage. **Shortcuts are how other items access that data.**
- Mirrored DB, KQL with OneLake avail, Warehouse tables — all write to OneLake but a Lakehouse won't see them automatically
- You must **create a shortcut** inside your Lakehouse pointing to that data
- Shortcuts work for: OneLake, ADLS Gen2, S3, Google Cloud, Dataverse

---

## 22. Materialized View Refresh — No Manual Trigger

- Refresh is **fully automatic and continuous** — no schedule, no manual trigger
- Architecture: [Stored results] + [Delta of new rows] merged at query time
- Background process periodically folds delta into stored results
- Not instant — small latency (seconds to minutes)
- Different from Power BI semantic model refresh (which requires schedule/manual)

---

## 23. View vs Materialized View

| | Regular View (T-SQL) | Materialized View (KQL) |
|---|---|---|
| Stores data? | No | **Yes** |
| Runs query every time? | **Yes** | No — reads pre-computed + small delta |
| Available in KQL? | **No** | **Yes** |
| Available in Warehouse? | Yes (`CREATE VIEW`) | No |
| Think of it as | Saved Google search | Auto-refreshing pivot table |

---

## 24. KQL Casting Functions

| Function | Converts to | Common use |
|----------|------------|------------|
| `todouble()` / `toreal()` | Decimal | Division (avoid integer truncation) |
| `toint()` | Integer | String → number |
| `tostring()` | String | Number → text for display |
| `todatetime()` | DateTime | Parse string timestamps |
| `totimespan()` | Duration | "01:30:00" → 1.5 hours |
| `tobool()` | Boolean | "true" → true |

---

## 25. Eventstream vs KQL — Where Transforms Happen

| | Eventstream | KQL |
|---|---|---|
| **When** | In-flight (before storage) | After data has landed |
| **How** | Visual UI nodes | Written KQL code |
| **Window aggregations** | Group By node (reduce before storage) | `summarize...by bin()` (flexible on stored data) |
| **Type casting** | Manage Fields dropdown | `todouble()`, `toint()`, etc. |
| **Raw data preserved?** | No (if you aggregate in-stream) | Yes (raw stays, query is separate) |

---

## 26. KQL Pipeline Integration

- **KQL Query Set** = interactive only, **cannot** be used in a pipeline
- **KQL Script activity** = inline KQL in pipeline — only way to run KQL from a pipeline
- To reuse complex logic: wrap in a `.create function`, call from KQL Script activity
- KQL has no stored procedures — functions are read-only (closest equivalent)

---

## 27. Eventhouse Storage Cost

- **Not free** — hot cache (SSD, expensive) + cold cache (cheaper)
- More expensive than Lakehouse/Warehouse (which are just OneLake storage)
- **Minimum consumption** setting controls baseline CU usage when idle
- RTI is a heavy CU consumer — monitor with Capacity Metrics App
- **Cost optimization:** reduce caching period, set retention policy, review minimum consumption

---

## 28. Real-Time Error Handling — Where to Look

| Symptom | Check Here |
|---------|-----------|
| Events stopped flowing | Eventstream **Runtime Logs** (click destination card, live mode) |
| Ingestion errors | `.show ingestion failures` in KQL |
| Queries slow | Query Stats tab + optimize (filter/project early) |
| Table operations blocked | OneLake availability — disable first |
| Everything slow | Capacity Metrics App — likely throttling |
| Historical query/ingestion logs | Workspace Monitoring Eventhouse (costs extra CUs) |
# Data Stores & Tools Decision Guide — DP-700 Exam

## What You Need to Know
A large portion of DP-700 questions ask you to **choose the right data store** or
**choose the right tool** for a given scenario. This guide maps exam signals to answers.

---

## A. The Three Main Data Stores

### Quick Summary

| | Lakehouse | Warehouse | Eventhouse |
|---|---|---|---|
| **Engine** | Spark (PySpark, Spark SQL) | T-SQL | KQL |
| **Write from** | PySpark | T-SQL | Eventstream, KQL ingestion |
| **Read from** | PySpark, SQL endpoint (read-only) | T-SQL | KQL, T-SQL (basic) |
| **Storage** | Delta Parquet in OneLake | Delta Parquet in OneLake | Native KQL + optional OneLake |
| **Data types** | Structured + Unstructured | Structured only | Semi-structured (JSON, logs) |
| **Best for** | Data engineering, ML, big data | BI serving, SQL teams, star schema | Real-time, IoT, time-series |

### Lakehouse
- **Two areas:** Tables (Delta only) and Files (any format: CSV, JSON, Parquet, images, video)
- SQL analytics endpoint is **read-only** — cannot INSERT/UPDATE/DELETE via T-SQL
- Write via PySpark notebooks
- Default semantic model auto-created
- Maintenance: VACUUM, OPTIMIZE, V-ORDER
- Used for **bronze/silver/gold layers** in medallion architecture

### Warehouse
- Feels like a **traditional SQL database** — schemas, tables, views, stored procedures
- Full T-SQL read-write
- Structured tabular data only — no raw files
- Typically used for **silver and gold layers** (BI serving)
- Supports: time travel (30 days), table cloning (zero-copy), cross-database queries
- More things tracked in **Git/Version Control** than Lakehouse

### Eventhouse / KQL Database
- Optimized for **real-time streaming** and **time-series analysis**
- Uses KQL (Kusto Query Language)
- Data NOT in OneLake by default — must enable OneLake availability
- Short-term retention (days/weeks/months, auto-deletes)
- Materialized views for dashboard performance
- Update policies for auto-propagation (Bronze → Silver)

---

## B. Data Store Decision Matrix (Exam Cheat Sheet)

### Choose by Signal Words in the Question

| If the question mentions... | → Choose |
|----------------------------|----------|
| Star schema, dimensional model, fact/dimension tables | **Warehouse** |
| T-SQL team, SQL developers, SQL background | **Warehouse** |
| Multi-table transactions | **Warehouse** |
| Stored procedures, views | **Warehouse** |
| BI serving layer, gold layer for reports | **Warehouse** |
| Time travel, table cloning | **Warehouse** |
| PySpark, Spark, data engineering | **Lakehouse** |
| Big data transformations, ML, data science | **Lakehouse** |
| Unstructured data (images, video, audio, PDF) | **Lakehouse (Files area)** |
| Medallion architecture (bronze/silver) | **Lakehouse** (or both) |
| Migrating from Databricks | **Lakehouse** |
| Time-series, IoT sensors, telemetry | **Eventhouse** |
| Millions of events per second | **Eventhouse** |
| Real-time dashboards, anomaly detection | **Eventhouse** |
| JSON logs, click streams, semi-structured events | **Eventhouse** |
| Geospatial analysis | **Eventhouse** |
| "Near real-time" analytics | **Eventhouse** |

### Choose by Data Type

| Data Type | → Store |
|-----------|---------|
| Structured (rows & columns) | **Warehouse** or **Lakehouse Tables** |
| Semi-structured (JSON, logs) | **Eventhouse** or **Lakehouse** |
| Unstructured (images, video, files) | **Lakehouse Files area** |
| Streaming events | **Eventhouse** (primary) or **Lakehouse** (via Spark Streaming) |

### Choose by Team Skill

| Team Skill | → Store |
|-----------|---------|
| T-SQL / SQL background | **Warehouse** |
| Python / PySpark | **Lakehouse** |
| KQL / Azure Data Explorer background | **Eventhouse** |
| No-code / Power Query | **Dataflow Gen2** → any store |

### Choose by Write Method

| Need to Write From | → Store |
|--------------------|---------|
| T-SQL (INSERT, UPDATE, DELETE, MERGE) | **Warehouse** |
| PySpark / Spark SQL | **Lakehouse** |
| Eventstream / streaming ingestion | **Eventhouse** |
| Data Pipeline (Copy Data) | **Lakehouse** or **Warehouse** |
| Dataflow Gen2 (Power Query) | **Lakehouse** or **Warehouse** |

---

## C. Data Transformation Tool Decision Matrix

### The Four Main Tools

| Tool | Code Level | Best For | Sources | Destinations |
|------|-----------|---------|---------|-------------|
| **Data Pipeline** | Low-code | Orchestration + ingestion | Many (external, on-prem via gateway) | Any Fabric store |
| **Dataflow Gen2** | No-code (Power Query) | Simple transforms, non-coders | Many (including on-prem via gateway) | Any Fabric store |
| **Notebook** | Pro-code (PySpark) | Complex transforms, ML, big data | Any | Lakehouse primarily |
| **T-SQL** | Pro-code (SQL) | SQL transforms, warehouse logic | Warehouse, Lakehouse SQL endpoint | Warehouse |

### Choose by Exam Signal

| If the question mentions... | → Choose |
|----------------------------|----------|
| "Minimize development effort" | **Dataflow Gen2** or **Data Pipeline** |
| "Low-code / no-code" | **Dataflow Gen2** |
| "On-premise data source" | **Data Pipeline** or **Dataflow Gen2** (on-prem data gateway) |
| "Complex transformations" | **Notebook (PySpark)** |
| "Existing Python/Spark code" | **Notebook** |
| "Migrating from Databricks" | **Notebook** |
| "REST API extraction" | **Data Pipeline** (basic) or **Notebook** (complex) |
| "Orchestrate multiple items" | **Data Pipeline** |
| "Trigger semantic model refresh" | **Data Pipeline** |
| "Schedule-based execution" | **Data Pipeline** |
| "SQL team needs to transform" | **T-SQL in Warehouse** |

### Pipeline vs Dataflow vs Notebook — Quick Decision

```
Is it orchestration / triggering other items?     → Data Pipeline
Is it simple transform + non-technical team?      → Dataflow Gen2
Is it complex transform / big data / ML?          → Notebook (PySpark)
Is it SQL-based warehouse logic?                  → T-SQL (in Warehouse or Script activity)
```

---

## D. Ingestion Methods — When to Use What

### Batch Ingestion

| Method | Speed | Code Level | Source Restrictions | Best For |
|--------|-------|-----------|--------------------|---------| 
| **COPY INTO** | Fastest | T-SQL | ADLS Gen2 only (CSV/Parquet) | Large file loads into Warehouse |
| **Data Pipeline (Copy Data)** | Fast | Low-code | Many sources | General ETL, on-prem data |
| **Dataflow Gen2** | Moderate | No-code | Many sources (incl on-prem) | Non-technical teams |
| **Notebook** | Flexible | Pro-code | Any | Complex ETL, big data |
| **Shortcuts** | Instant (no copy) | No-code | ADLS, S3, GCS, OneLake, Dataverse | Read without copying |
| **Mirroring** | Auto-sync | No-code | Azure SQL, Cosmos, Snowflake, etc. | Continuous replication |

### Streaming Ingestion

| Method | Code Level | Best For |
|--------|-----------|---------|
| **Eventstream** | No-code | Simple streaming, most scenarios |
| **Spark Structured Streaming** | Pro-code | Complex streaming transforms, existing Spark code |

---

## E. Shortcuts — Virtualize Without Copying

### What They Are
A pointer/reference to data in another location. Data stays at source — not copied.

### Supported Sources
- **Internal:** OneLake (other Lakehouses, Warehouses, KQL with OneLake availability)
- **External:** ADLS Gen2, Amazon S3, S3-compatible (Cloudflare R2), Google Cloud Storage, Dataverse, Apache Iceberg

### Shortcut Caching (Workspace Setting)
Only for **external** shortcuts (S3, GCS, S3-compatible). NOT for ADLS Gen2.

| Rule | Detail |
|------|--------|
| **24-hour rule** | Cache removed if not accessed for 24 hours |
| **1 GB max** | Files larger than 1 GB are never cached |
| **Auto-refresh** | Cache updates when source file changes |
| **Purpose** | Reduce **egress costs** from external cloud providers |

### When to Choose Shortcuts
- "Minimize data duplication"
- "Access external data without ETL"
- "Read ADLS Gen2 data from Lakehouse"
- "Virtual access to data"
- **NOT for:** data that needs transformation before use

---

## F. Mirroring — Continuous Replication

### Three Types

| Type | What | Data Copied? | Sources |
|------|------|-------------|---------|
| **Database Mirroring** | Full table replication → Delta Parquet | Yes (continuous sync) | Azure SQL, Cosmos DB, Snowflake, Azure SQL MI, PostgreSQL |
| **Metadata Mirroring** | Catalog sync only (uses shortcuts for data) | No | Azure Databricks Unity Catalog |
| **Open Mirroring** | Custom CDC → landing zone | Yes (via CDC files) | Any (custom implementation) |

### Key Facts
- Mirrored data → **Delta Parquet** in OneLake
- Mirrored database is **read-only** in Fabric
- **Views are NOT mirrored** (only tables)
- Gets a **SQL analytics endpoint** + **default semantic model** (like Lakehouse)
- Schema changes, inserts, updates, deletes all sync automatically
- "Automatically mirror future tables" setting available

### When to Choose Mirroring
- "Near real-time replica of external database"
- "Avoid traditional ETL for database replication"
- "Azure SQL data needs to be available in Fabric"
- "Minimize development effort" + external database
- **NOT for:** data that needs transformation, or sources not in the supported list

### Mirroring vs Shortcuts

| | Mirroring | Shortcuts |
|---|---|---|
| **Copies data?** | Yes (continuous sync) | No (pointer only) |
| **Latency** | Near real-time | Read-time (on-demand) |
| **Source types** | Specific databases (SQL, Cosmos, Snowflake) | Cloud storage (ADLS, S3, GCS) + OneLake |
| **Best for** | Database replication | File/table virtualization |

---

## G. OneLake — The Shared Layer

### Everything Writes to OneLake
- Lakehouse tables → OneLake (Delta Parquet) — automatic
- Warehouse tables → OneLake (Delta Parquet) — automatic
- KQL tables → OneLake — **only if OneLake availability is enabled**
- Mirrored databases → OneLake (Delta Parquet) — automatic
- Semantic models → OneLake — **only if OneLake integration is enabled**

### But Items Don't See Each Other Automatically
Each item has its own OneLake folder. To read another item's data:
- **Shortcut** — create inside your Lakehouse pointing to the other item's data
- **Cross-database query** — T-SQL three-part naming (same workspace only)
- **Direct path** — read OneLake path from a notebook

---

## H. The "Minimize Development Effort" Exam Pattern

When you see this phrase, rule out:
- ❌ Notebook (PySpark) — requires coding
- ❌ T-SQL scripts — requires coding
- ❌ Custom pipelines — requires design

Instead choose:
- ✅ **Shortcuts** — zero ETL, instant access
- ✅ **Mirroring** — zero ETL, auto-replication
- ✅ **Dataflow Gen2** — no-code Power Query
- ✅ **Eventstream** — no-code streaming
- ✅ **Copy Job** — simple copy, low-code

---

## I. Common Decision Traps

| Trap | Correct Answer |
|------|---------------|
| "Write to Warehouse from PySpark" | **Can't** — write to Lakehouse, then shortcut/cross-query |
| "Stored procedures in Lakehouse" | **Can't** — Warehouse only |
| "MERGE in Warehouse T-SQL" | **Coming soon** — currently use PySpark MERGE in Lakehouse |
| "On-premise data ingestion" | Pipeline or Dataflow Gen2 with **on-premise data gateway** |
| "Eventhouse for 5-year compliance data" | **Wrong** — Eventhouse is short-term retention. Use Lakehouse/Warehouse. |
| "KQL for star schema modeling" | **Wrong** — Warehouse for dimensional models |
| "Lakehouse SQL endpoint for INSERT" | **Read-only** — can't write via SQL endpoint |
| "Shortcut caching for ADLS Gen2" | **Not needed** — already in Azure, no egress. Caching is for S3/GCS. |

---

## J. End-to-End Architecture Patterns

### Pattern 1: Batch Medallion (Most Common)
```
External Sources → Data Pipeline (Copy Data) → Lakehouse Bronze
                                                    ↓ (PySpark Notebook)
                                               Lakehouse Silver
                                                    ↓ (PySpark Notebook)
                                               Lakehouse Gold
                                                    ↓ (Shortcut or cross-query)
                                               Warehouse (BI Serving)
                                                    ↓
                                               Semantic Model → Power BI
```

### Pattern 2: Real-Time + Batch
```
IoT Sensors → Eventstream → KQL Database (real-time dashboards)
                    └→ Lakehouse (long-term archive)
                              ↓
                         Warehouse (BI serving, historical reports)
```

### Pattern 3: Database Replication
```
Azure SQL (source of truth) → Mirroring → Mirrored DB in Fabric (read-only)
                                                ↓ (shortcut into Lakehouse)
                                           PySpark transforms
                                                ↓
                                           Warehouse (BI serving)
```

### Pattern 4: External Data Virtualization
```
ADLS Gen2 / S3 / GCS → Shortcuts into Lakehouse (no copy)
                              ↓
                         PySpark transforms → Gold tables
                              ↓
                         Semantic Model → Power BI
```

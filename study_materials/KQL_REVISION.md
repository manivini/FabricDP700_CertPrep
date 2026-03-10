# KQL & Real-Time Intelligence — DP-700 Exam Revision Guide

## What You Need to Know
The exam tests your ability to **read, write, and optimize** KQL queries, understand
Eventhouse architecture, and know when to choose KQL over T-SQL or PySpark.
KQL touches **6+ sub-topics** across all three exam pillars.

---

## A. Eventhouse & KQL Database Architecture

### What is an Eventhouse?
An Eventhouse is a **logical container (folder) of KQL databases**. It doesn't store data
itself — think of it as a project grouping. When you create an Eventhouse, Fabric
automatically creates one KQL database and one KQL query set inside it.

### What is a KQL Database?
The actual data store inside an Eventhouse. Optimized for:
- **Fast event ingestion** (millions of events/second)
- **High-speed analytics** on streaming data
- **Semi-structured data** support (JSON logs, IoT telemetry)

### When to Choose Eventhouse (Exam Decision Points)

**Choose Eventhouse when you see:**
- Time-series data, IoT sensors, telemetry, click streams
- Real-time dashboards, anomaly detection, operational monitoring
- Semi-structured or event-based data (JSON logs)
- "Millions of events per second"
- Geospatial analysis

**Don't choose Eventhouse when you see:**
- Star/snowflake schema, dimensional modeling → Warehouse
- Complex multi-table joins → Warehouse
- Multi-year historical archives → Lakehouse/Warehouse
- Strong ACID guarantees needed → Warehouse
- Unstructured data (images, video) → Lakehouse Files area

### Strengths vs Weaknesses

| Strengths | Weaknesses |
|-----------|------------|
| Optimized for real-time streaming & telemetry | Not for relational modeling (star/snowflake) |
| Low-latency analytics (near real-time) | Limited ACID guarantees |
| Handles semi-structured data (JSON) | Typically short-term data retention |
| Scales to millions of events/second | Limited complex multi-table joins |
| Real-time dashboards & anomaly detection | Requires learning KQL |

### Data Store Decision Summary (Exam Cheat Sheet)

| Signal in Question | → Choose |
|--------------------|----------|
| Time-series, geospatial, IoT, sensors | **Eventhouse / KQL Database** |
| Star schema, dimensional model, BI serving | **Warehouse** |
| Big data, PySpark transformations, ML | **Lakehouse** |
| Multi-table transactions needed | **Warehouse** |
| Semi-structured JSON event logs | **Eventhouse** |
| Unstructured (images, video, files) | **Lakehouse (Files area)** |

---

## B. Key Objects Inside a KQL Database

### Tables
Core storage units. More flexible than traditional DB tables — support semi-structured
data types. Data doesn't need to be entirely flat.

### Query Sets
A fabric item that organizes multiple saved KQL queries. Similar to a notebook.
Auto-created when you create an Eventhouse. Can live outside the Eventhouse in the
workspace too.

### Materialized Views
Pre-computed query results stored as managed tables. Ideal for dashboards where you
need fast aggregations without running heavy queries every time.
**Covered in detail in Section F.**

### Functions
Saved reusable pieces of KQL logic. Similar to stored procedures in T-SQL.
Accept parameters, return query results. **Covered in Section G.**

### Shortcuts
Query data stored in OneLake or external sources without duplicating it.
Great for reference/dimension data (e.g., IoT device metadata table).

Sources: OneLake, S3 buckets, Azure Blob, Dataverse, Google Cloud Storage.

---

## C. Policies (Exam Favorite)

### Retention Policy
Controls how long data is kept before **automatic deletion**.
- Helps manage storage costs and keep Eventhouse focused on fresh data.
- When OneLake availability is enabled, retention policy **also applies to the Delta
  files in OneLake**.

### Caching Policy
Controls how long data stays in the **hot cache** (fast SSD, expensive) vs **cold cache**
(slower, cheaper).

**Critical Rule:** Caching period **CANNOT exceed** retention period. (If data is deleted
after 30 days, you can't cache for 60 days — that makes no sense.)

| Policy | Controls | Affects |
|--------|----------|---------|
| **Retention** | When data is **deleted** | Storage costs, how far back you can query |
| **Caching** | What data is in **hot cache** (SSD) | Query performance vs cost |

**Exam trap:** Don't confuse the two. Retention = deletion. Caching = speed tier.

---

## D. OneLake Availability (Heavily Tested)

### What It Does
When enabled, Eventhouse data is stored **in BOTH**:
1. Native KQL engine format (optimized for fast KQL querying)
2. OneLake as **Delta Parquet** (open format, accessible by other Fabric engines)

This means Spark notebooks, Warehouses, Lakehouses, Power BI can all read the data
**without going through the KQL engine**.

### How to Enable
- **Database level:** Toggle in KQL database settings → applies to all tables
- **Table level:** Right-click individual table → turn on OneLake availability

### NOT Enabled by Default
You must manually turn it on. This is a common exam question — answer C on the
Aleksi quiz was "enabled by default" and it was **incorrect**.

### Critical Limitations When OneLake Availability Is ON

| You CANNOT do this | Why |
|--------------------|-----|
| Rename tables | Blocked |
| Alter schemas | Blocked |
| Apply row-level security | Blocked |
| Delete / truncate / purge data | Blocked |

**Workaround:** Disable OneLake availability → do the operation → re-enable.

### New Tables vs Existing Tables

**For the exam:** Assume OneLake availability **only works for new tables**.
It does NOT backfill existing data.

> Will's course: *"When you turn on OneLake integration for a KQL database, it's only
> going to work for new tables... It's not going to backfill any existing data."*

Aleksi showed a newer "apply to existing tables" setting, but Will says **assume it
does NOT apply to existing tables** if asked in the exam.

### Exam Question Pattern (From Aleksi's Quiz)
> **Q:** Which statement about OneLake availability is TRUE?
> **A (correct):** OneLake availability allows data to be stored both in the Eventhouse
> internal storage and in OneLake as Delta Parquet format.

---

## E. KQL Language — Core Syntax

### The Pipe Operator (|) — KQL's Defining Feature
Everything chains top-to-bottom with pipes. Data flows from one line to the next:

```kql
RawBikes                                    -- Start with a table
| where ingestion_time() > ago(24h)         -- Filter rows
| project BikePointID, NumBikes, NumEmpty   -- Select columns
| summarize count() by BikePointID          -- Aggregate
| sort by count_ desc                       -- Sort (default desc)
| top 10 by count_                          -- Limit rows
```

Each `|` pipes the output of the previous line into the next operation.

### Essential Operators

| Operator | Purpose | Example |
|----------|---------|---------|
| `count` | Count rows | `T \| count` |
| `take N` | Random sample of N rows | `T \| take 100` |
| `top N by Col` | Top N rows sorted by column | `T \| top 10 by ingestion_time() desc` |
| `project` | Select specific columns (like SELECT) | `T \| project Col1, Col2` |
| `extend` | Add a calculated column | `T \| extend NewCol = Col1 + Col2` |
| `sort by` | Order results (**default: DESCENDING**) | `T \| sort by Col asc` |
| `where` | Filter rows (like WHERE) | `T \| where Col == "value"` |
| `summarize` | Aggregate (like GROUP BY) | `T \| summarize count() by Col` |

**KEY DIFFERENCE from SQL:** KQL default sort is **DESCENDING**. PySpark default is ASCENDING.

### String Filtering (Common Exam Topic)

| Operator | Behavior | Performance | Indexed? |
|----------|----------|-------------|----------|
| `==` | Case-sensitive exact equality | **Fastest** | Yes |
| `=~` | Case-insensitive equality | Slower | Yes |
| `has` | Exact **whole-term** match | **Fast** | Yes (term index) |
| `!has` | Negated term match | Fast | Yes |
| `contains` | **Substring** match | **Slow** | No |
| `!contains` | Negated substring | Slow | No |
| `startswith` | Starts with string | Moderate | Partial |
| `endswith` | Ends with string | Moderate | Partial |
| `in` | Membership in list | Fast | `where Col in ("A", "B")` |
| `!in` | Not in list | Fast | `where Col !in ("A", "B")` |

#### `has` vs `contains` — The #1 KQL Exam Trap

KQL splits strings into **terms** (words separated by delimiters like spaces, dashes).

**Example string:** "Worlds End Place"
- Terms: `Worlds`, `End`, `Place`

```kql
// has = searches for whole TERMS (indexed, fast)
T | where Neighborhood has "End"        // ✅ Matches "Worlds End Place"
T | where Neighborhood has "en"         // ❌ NO match — "en" is not a whole term

// contains = searches for SUBSTRINGS (not indexed, slow)  
T | where Neighborhood contains "en"    // ✅ Matches — "en" is inside "End"
T | where Neighborhood contains "End"   // ✅ Also matches
```

**Rule of thumb:** Always prefer `has` over `contains` for performance.
Only use `contains` when you need substring matching.

### Numeric Filtering
```kql
T | where NumBikes == 0               // Exact value (note: == not =)
T | where NumEmpty > 30               // Greater than
T | where NumEmpty <= 5               // Less than or equal
T | where Latitude between (51.5 .. 51.6)  // Range with "between" and ".."
```

### DateTime Filtering (Time-Series = Core Use Case)

```kql
// Exact datetime
T | where ingestion_time() == datetime(2026-03-01 10:00:00)

// After a specific time
T | where ingestion_time() > datetime(2026-03-01)

// Last 24 hours
T | where ingestion_time() > ago(24h)

// Between relative times
T | where ingestion_time() between (ago(24h) .. now())

// Yesterday only
T | where ingestion_time() between (startofday(ago(1d)) .. endofday(ago(1d)))
```

**Key functions:** `ago(24h)`, `now()`, `startofday()`, `endofday()`, `ingestion_time()`

### Combining Filters
```kql
// AND — both conditions must be true
T | where Neighborhood == "Mile End" and NumBikes > 5

// OR — either condition
T | where Neighborhood == "Mile End" or NumBikes > 5

// IN — membership in a list
T | where Neighborhood in ("Mile End", "Sands End")

// NOT IN — exclusion
T | where Neighborhood !in ("Mile End", "Sands End")
```

---

## F. Summarize & Aggregations

### Basic Summarize
```kql
// Count all rows
T | summarize count()

// Count by group
T | summarize TotalEvents = count() by BikePointID

// Multiple aggregations
T | summarize TotalEvents = count(), MinBikes = min(NumBikes) by BikePointID

// Conditional count (count only when condition is true)
T | summarize EmptyCount = countif(NumBikes == 0) by BikePointID
```

### Time Bins (Histograms)
```kql
// How many events every 12 minutes?
T | summarize count() by bin(ingestion_time(), 12m)

// Per bike point, every 12 minutes
T | summarize count() by bin(ingestion_time(), 12m), BikePointID
```

### Building Complex Queries Iteratively
KQL excels at chaining operations step by step:
```kql
RawBikes
| summarize 
    TotalEvents = count(), 
    EmptyStations = countif(NumBikes == 0) 
    by BikePointID
| extend EmptyPct = round(todouble(EmptyStations) / todouble(TotalEvents) * 100, 1)
| where EmptyPct > 0
| sort by EmptyPct desc
```

**Note:** For division, cast to `todouble()` to avoid integer division returning 0.

---

## G. Management Commands (Dot Commands)

Management commands **modify** the database structure. They all start with `.` (dot).

### Show Tables
```kql
.show tables
```

### Create a Table
```kql
.create table Students (StudentID: guid, ExamScore: int, ExamCode: string)
```

### Inline Ingestion (Useful from Data Pipelines)
```kql
.ingest inline into table Students <|
guid1, 850, DP-700
guid2, 790, DP-700
guid3, 720, DP-700
```
**Real use case:** The **KQL Script** activity in a data pipeline can run this to write
log entries into a KQL table — useful for pipeline logging/audit trails.

### Drop Objects
```kql
.drop table Students
.drop materialized-view MyViewName
```

### Clear Table Data (Without Dropping the Table)
```kql
.clear table Students data
```
**Warning:** Cannot clear data when OneLake availability is ON for that table.
You must disable OneLake availability first.

---

## H. Materialized Views (Heavily Tested)

### What They Are
A materialized view stores the output of a `summarize` query as a managed table.
Instead of running a heavy aggregation every time, the system keeps results ready.

### How They Work in Real-Time
At creation time → materializes existing data into a table.
After creation → maintains a **delta** of changes. At query time, only the delta
needs computing. This is what makes them fast.

### Creation Syntax
```kql
.create async materialized-view with (
    backfill = true,
    effectiveDateTime = datetime(2024-12-01),
    docString = "Daily visits with backfill from Dec 2024"
) DailyVisits on table WebsiteVisits
{
    WebsiteVisits
    | summarize VisitCount = count() by VisitDay = startofday(VisitTimestamp)
}
```

### Key Properties

| Property | Effect | Default |
|----------|--------|---------|
| `backfill = true` | Include historical data in the view | `false` |
| `backfill = false` | Only data arriving AFTER creation | — |
| `effectiveDateTime` | How far back to backfill | All history |
| `async` | View available immediately while backfill runs in background | Not async |
| `docString` | Documentation string (best practice — always add one) | None |

### Exam-Critical: `async` and Timeouts

**Without `async`:** Fabric waits for the entire backfill to complete before the view
is usable. On large datasets, this **can timeout or fail**.

**With `async`:** View is created immediately. Backfill runs in background. You can
start querying right away (results will be partial until backfill finishes).

> **Aleksi's quiz answer:** "Without async, creating a materialized view can fail or
> time out if backfilling a very large historical data set." — **TRUE**

### Showing All Materialized Views
```kql
.show materialized-views
```
This returns info including the `docString`, which is why it's good practice to always set one.

---

## I. Functions

### Creating a Function
```kql
.create function GetDailyVisitsPerPage(PageName: string)
{
    WebsiteVisits
    | where Page == PageName
    | summarize VisitCount = count() by VisitDay = startofday(VisitTimestamp)
}
```

### Calling a Function
```kql
GetDailyVisitsPerPage("Homepage") | sort by VisitDay asc
GetDailyVisitsPerPage("Blog")     | sort by VisitDay asc
```

Functions are stored in the database and can be reused across all query sets.

---

## J. Ingestion Methods

Eventhouse supports flexible ingestion from many sources:

| Method | Notes |
|--------|-------|
| **Eventstream** | Primary real-time ingestion tool in Fabric |
| **Data Pipeline** | Using KQL Script activity for inline ingestion |
| **Local files** | Upload directly in KQL database UI |
| **OneLake storage** | Ingest from existing Delta tables |
| **Azure Blob / ADLS** | External cloud storage |
| **Amazon S3** | External cloud storage |
| **Dataflows Gen2** | Low-code ingestion |
| **Spark Structured Streaming** | Pro-code alternative to Eventstream |

---

## K. Eventstream (Data Ingestion for Real-Time)

### What Is It?
A no-code/low-code tool to ingest streaming data, optionally transform it, and write
to destinations — all within a visual directed acyclic graph (DAG).

### Sources
- Azure Event Hub, IoT Hub
- CDC databases (Azure SQL, Cosmos DB)
- Kafka, Google Pub/Sub, Amazon Kinesis
- Custom endpoints (direct device ingestion)
- Fabric events (OneLake events, workspace events)
- Sample data (for testing)

### Transformations (Operations)

| Operation | What It Does |
|-----------|-------------|
| **Manage Fields** | Select columns, change data types (DO THIS FIRST) |
| **Filter** | Filter events by condition |
| **Aggregate** | Aggregate on every new event (aggressive) |
| **Group By** | Aggregate over a time window |
| **Expand** | Expand arrays into separate rows |
| **Join** | Join two streams on a matching key |
| **Union** | Combine two streams vertically (same schema) |

**Critical:** Always put **Manage Fields** right after the source to fix data types.
If data comes in as strings, you can't aggregate on them!

### Destinations
- **KQL Database** (most common for real-time)
- **Lakehouse** (Delta tables)
- **Custom endpoint** (external applications)
- **Another Eventstream** (derived streams)
- **Activator** (condition-based alerting)

### Direct Ingestion
You can skip transformations entirely and write raw events straight into a KQL table.
This is called **direct ingestion** in the eventstream.

---

## L. Windowing Functions (Eventstream Group By)

### Why Windows Matter
In streaming, data arrives continuously. Unlike batch, there's no fixed dataset.
Windows define **time boundaries** for aggregation.

### Five Window Types

| Window | Length | Overlap | Key Feature |
|--------|--------|---------|-------------|
| **Tumbling** | Fixed | None | Simple, non-overlapping. Most basic. |
| **Hopping** | Fixed | Yes | Hop size < window size = overlap |
| **Sliding** | Fixed | Yes (every event) | Produces output at every possible position |
| **Session** | Variable | None | Groups by activity bursts — window ends when no events arrive |
| **Snapshot** | Variable | None | Single point-in-time aggregate of bursty data |

### Tumbling Window
Most basic. Fixed-size, non-overlapping. Example: average temp every 1 hour.
```
[Window 1: 00:00-01:00] [Window 2: 01:00-02:00] [Window 3: 02:00-03:00]
```
- Inclusive at the end, exclusive at the beginning
- Use `offset` to shift window boundaries

### Hopping Window
Like tumbling but windows overlap. Defined by: **window size** + **hop size**.
```
Example: 60-second window, 30-second hop:
[Window 1: 00:00-01:00]
         [Window 2: 00:30-01:30]
                  [Window 3: 01:00-02:00]
```
Gives you 2x more data points than tumbling.

### Sliding Window
Creates a window at **every possible interval**. Very compute-intensive.
Pair with a **filter** on the output to only emit when conditions are met.
```
Example: "Alert when more than 300 taxi rides happen in any 10-second window"
```

### Session Window
Variable-length. Groups events by **activity proximity** — window ends when there's
a gap (no events) for a specified timeout period.
Real-world: website sessions, user activity bursts.

### Snapshot Window
Point-in-time aggregate of bursty sensor data that all arrives at the same timestamp.

### Exam Tip
In the eventstream group by UI, you configure:
1. **Aggregation** (sum, count, avg, min, max)
2. **Group by column** (optional)
3. **Window type** (tumbling, hopping, sliding, session, snapshot)
4. **Duration** and **hop size** (for hopping)

---

## M. Streaming Architectures

### Pattern 1: Simple Ingestion
```
Sources → Eventstream → KQL Database → KQL Queries → Real-time Dashboard
                                                   → Power BI
                                                   → Activator (alerts)
```

### Pattern 2: Medallion in Real-Time Intelligence
```
Sources → Eventstream → Raw Table (Bronze)
                           ↓ [Update Policy]
                        Cleaned Table (Silver)
                           ↓ [Materialized View]
                        Deduped (Silver)
                           ↓ [Materialized View]
                        Aggregates/Latest Values (Gold)
                           ↓
                        Real-time Dashboard / Power BI
```

**Update Policy:** Automatically propagates changes from one KQL table to another.
Think of it as a trigger — when data lands in Bronze, it automatically cleans and
writes to Silver.

**Materialized Views:** Build progressive aggregations through Silver → Gold layers.

**OneLake mirroring:** Silver layer is typically mirrored to OneLake for cross-engine
access (Spark notebooks, ML, etc.).

### Eventstream vs Spark Structured Streaming

| | Eventstream | Spark Structured Streaming |
|---|---|---|
| Code level | No-code / low-code | Pro-code (PySpark) |
| Complex transformations | Basic (filter, group by) | Unlimited |
| Destinations | KQL DB, Lakehouse, Activator, custom endpoint | Lakehouse (Delta) |
| Best for | Simple streaming, non-coders | Complex transformations, ML, existing Spark code |
| Window functions | Built-in UI | Code-based (PySpark windowing) |
| Integration | Tighter with Fabric RTI | Standard Spark |

**Decision phrases in exam:**
- "Minimize development effort" + streaming → **Eventstream**
- "Complex transformation" + streaming → **Spark Structured Streaming**
- "Migrate from Databricks" + streaming → **Spark Structured Streaming**
- "Existing Spark code" → **Spark Structured Streaming**

---

## N. KQL Query Optimization (Pillar 3)

### The Golden Rule: Filter and Project EARLY

Push `where` and `project` operators as HIGH UP as possible to reduce data volume
before expensive operations like joins.

**Bad — join first, then filter:**
```kql
SensorReadings
| join kind=inner Metadata on SensorID
| where Timestamp > ago(1h)
| project SensorID, Value, Location
```

**Good — filter and project first, then join:**
```kql
SensorReadings
| where ingestion_time() > ago(1h)
| where SensorID between (100 .. 200)
| project SensorID, Value, Timestamp
| join kind=inner Metadata on SensorID
```

### Performance Best Practices

| Do This | Not This | Why |
|---------|----------|-----|
| `has` | `contains` | `has` uses term index, `contains` scans substrings |
| `==` (case-sensitive) | `=~` (case-insensitive) | Exact match is faster |
| `project` early | `project` late | Reduces data volume in pipeline |
| `where` early | `where` after join | Filter BEFORE expensive operations |
| Use materialized views | Re-run heavy aggregations | Pre-computed = instant |
| Narrow time ranges (`ago(1h)`) | Full table scans | KQL is time-indexed |

### Monitoring KQL Performance
- **Capacity Metrics App** — monitor CU consumption of Real-Time Intelligence
- **Workspace Monitoring Event House** — KQL query logs, ingestion results, command logs
- **Query stats** — after running a query, check the Stats tab for hot/cold cache usage
- **`.show queries`** — management command to see running/recent queries

---

## O. KQL vs T-SQL vs PySpark — Quick Comparison

| Feature | KQL | T-SQL | PySpark |
|---------|-----|-------|---------|
| Default sort order | **Descending** | Unspecified (must declare) | **Ascending** |
| Pipe operator | `\|` | N/A | `.` (method chaining) |
| Filter keyword | `where` | `WHERE` | `.filter()` / `.where()` |
| Select columns | `project` | `SELECT` | `.select()` |
| Add columns | `extend` | Computed column / AS | `.withColumn()` |
| Group by | `summarize ... by` | `GROUP BY` | `.groupBy().agg()` |
| Primary data store | KQL Database | Data Warehouse | Lakehouse |
| Best for | Real-time, time-series | BI serving, relational | Big data, ML, ETL |

---

## P. Pipeline Integration

### KQL Script Activity
A data pipeline can run KQL commands using the **KQL Script** activity.
Useful for:
- Inline ingestion (`.ingest inline into table ...`)
- Logging pipeline events to KQL tables
- Triggering management commands

### Triggering from Real-Time Hub
Event-based triggers in the Real-Time Hub can fire:
- Data pipelines
- Eventstreams  
- Activator alerts

Events include: OneLake file changes, workspace item events, job status changes.

---

## Q. Error Handling — Eventhouse (Sub-topic 3.2.4)

### Common Eventhouse Errors
| Error Type | Cause | Resolution |
|------------|-------|------------|
| Ingestion failure | Schema mismatch, bad data format | Check eventstream Manage Fields, fix data types |
| Query timeout | Unoptimized query on large data | Filter earlier, use materialized views |
| OneLake conflict | Operations blocked by OneLake availability | Disable OneLake availability, do operation, re-enable |
| Table clear blocked | OneLake availability is ON | Turn off OneLake availability first |
| Capacity throttling | Too many CUs consumed | Optimize queries, review retention/caching policies |

### Eventstream Runtime Logs
The eventstream has a **Runtime Logs** tab showing warnings, errors, and info.
Check this when events stop flowing or destinations show failures.

### Eventstream Data Insights
Shows 4 metrics: incoming messages, outgoing messages, incoming bytes, outgoing bytes.
Use this to verify data is actually flowing through the eventstream.

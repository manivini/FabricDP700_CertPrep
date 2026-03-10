# Monitoring Fabric Items — DP-700 Pillar 3 Revision Guide

## Exam Sub-topics Covered
- 3.1.1 Monitor data ingestion
- 3.1.2 Monitor data transformation
- 3.1.3 Monitor semantic model refresh
- 3.1.4 Configure alerts

---

## A. Monitoring Overview — Three Levels

```
Tenant Level → Monitoring Hub (all items you have access to)
    ↓
Capacity Level → Capacity Metrics App (CU consumption, throttling)
    ↓
Workspace Level → Workspace Monitoring Eventhouse (real-time KQL logs — preview)
    ↓
Item Level → Each item has its own clickthrough experience
```

---

## B. Monitoring Hub (Tenant Level)

### What It Is
Central place to track the **status of current and historic runs** of all Fabric items
you have access to, across your entire tenant.

### How to Access
Left sidebar in Fabric → **Monitor** (or click the three dots if hidden).

### What You See

| Column | Info |
|--------|------|
| Activity name | What ran |
| Status | Succeeded / Failed / In Progress / Cancelled |
| Item type | Pipeline, Notebook, Semantic Model, Dataflow, etc. |
| Start time | When it began |
| Submitted by | Who triggered it |
| Location / Workspace | Which workspace |

**Additional columns available:** End time, Duration, Capacity, Average duration.

### Clickthrough Experience — Different Per Item Type!
When you click into a specific run, the UI changes based on what the item is:

| Item Type | What You See When You Click In |
|-----------|-------------------------------|
| **Data Pipeline** | Activity summary: each activity's status, error messages, inputs/outputs |
| **Notebook / Spark Job** | Links to: Monitor Run Series, Spark History Server |
| **Semantic Model** | Refresh details: duration, reason for failure |
| **Dataflow Gen2** | Table-level success/failure breakdown |

**Exam key:** Know which monitoring tools are available for which item type.

---

## C. Capacity Metrics App (Capacity Level)

### What It Is
A **Power BI app** (semantic model + report) you install in your Fabric environment.
Connects to a specific Fabric capacity to show CU consumption.

### Key Facts

| Feature | Detail |
|---------|--------|
| **Updates** | Once per day at midnight (default). Can manually refresh. |
| **Two pages** | **Compute** (CU usage) and **Storage** (OneLake storage) |
| **Custom reports** | Yes — access the underlying semantic model |
| **Key chart** | CU percentage over time as % of total allowed for your SKU |
| **Filter** | By item type, by workspace |

### Throttling (CRITICAL for Exam)

When you exceed 100% CU usage for more than ~10 minutes:

| Stage | What Gets Rejected |
|-------|-------------------|
| **Stage 1** | **Interactive** jobs (users clicking in the UI) |
| **Stage 2** | **Background** jobs (scheduled pipelines, semantic model refreshes) |

### Overages and Burndown
After a throttling event, Fabric **steals from future capacity allowance** — you must
"pay back" the overuse. Visualized in a **burndown chart** on the Compute page.

### During the Exam
The documentation page for Capacity Metrics App has **example screenshots** of throttling
and burndown — you can access this during the exam via Microsoft Learn.

---

## D. Workspace Monitoring (Workspace Level — Preview)

### What It Is
Enable in Workspace Settings → creates a **dedicated monitoring Eventhouse** that
streams real-time logs into KQL tables.

### Log Tables Created

| Table | Content |
|-------|---------|
| **Query Logs** | Every KQL query: who, when, duration, success/fail |
| **Ingestion Results** | Ingestion operations: success/fail, row counts |
| **Command Logs** | Management commands run on KQL databases |
| **Data Operation Logs** | Data operations across monitored items |
| **Metrics** | Metrics about ingestions, materialized views, exports |

### Currently Supported Items
- Eventhouse / KQL Database
- GraphQL operations
- Mirrored databases
- Semantic models

**Not yet supported:** Pipelines, Notebooks, Dataflows, Warehouses, Lakehouses
(these have their own built-in monitoring tools).

### Cost Warning
This monitoring Eventhouse **costs extra CUs** — it's a real Eventhouse consuming
capacity. Unlike warehouse/Spark monitoring which is built-in and free.

---

## E. Per-Item Monitoring Detail

### Data Pipeline Monitoring

| Tool | What It Shows |
|------|-------------|
| **Monitoring Hub** | Run status (succeeded/failed), start time, duration |
| **Activity Summary** (clickthrough) | Per-activity status, error messages |
| **Inputs/Outputs** | Exact data being passed between activities (debug dynamic expressions) |

**Key use:** Inputs/Outputs is critical for debugging `@item()` and `@pipeline().parameters`
dynamic expressions — see the actual JSON data flowing between activities.

### Dataflow Gen2 Monitoring

| Tool | What It Shows |
|------|-------------|
| **Refresh icon** | Failed refresh shows warning icon next to date |
| **Refresh History** | Right-click → Refresh History → all historic refreshes |
| **Table-level detail** | Click into a refresh → see which specific table/query failed |
| **Error messages** | E.g., "type of column doesn't match" (schema/type mismatch) |

### Spark Notebook Monitoring (Three Tools)

| Tool | What It Shows | When to Use |
|------|-------------|-------------|
| **Monitoring Hub** | Run status, filter by notebooks | First check — did it pass/fail? |
| **Monitor Run Series** | Duration + bytes over time, executor details, **anomaly detection** | Track performance trends, spot degradation |
| **Spark History Server** | Event timeline, query plan (Graph tab), **data skew** + **time skew** diagnostics | Deep dive — debug specific job failures |

### Eventstream Monitoring

| Tool | What It Shows | When to Use |
|------|-------------|-------------|
| **Data Insights** (bottom tab, live mode) | 4 metrics: incoming/outgoing messages, incoming/outgoing bytes | Is data flowing? Compare in vs out. |
| **Runtime Logs** (click destination card, live mode) | Warnings, errors, info from streaming engine | Why is the destination failing? |
| **Node status** (live mode) | Each node shows "Active" or error state | Which node in the DAG is broken? |

### Semantic Model Refresh Monitoring

| Tool | What It Shows |
|------|-------------|
| **Monitoring Hub** | Refresh status, duration, failure reason |
| **Semantic Link (notebook)** | `fabric.list_refresh_requests()` returns DataFrame with all refresh runs |
| **Refresh History** (in model settings) | Historic refreshes with status |

### Warehouse Query Monitoring

| Tool | What It Shows |
|------|-------------|
| **Query Activity Tab** (3 subtabs) | Query Runs, Long-Running Queries, Frequently-Run Queries |
| **Query Insights Schema** (T-SQL) | `queryinsights.exec_requests_history`, etc. — queryable via T-SQL |
| **Capacity Metrics App** | CU consumption per warehouse |

---

## F. Configure Alerts (3.1.4)

### Pipeline-Based Alerts
```
[Activity] → On Failure → [Office 365 Outlook Activity] — send email
                        → [Teams Activity] — send Teams message
                        → [Web Activity] — call Slack webhook / custom API
```

### Activator (Real-Time Alerts)
- Eventstream destination for **condition-based monitoring** of streaming data
- "When temperature > 100°C → send Teams message"
- Actions: Email, Teams, Power Automate flows

### Real-Time Hub Triggers
- **Job events**: Pipeline succeeded/failed → trigger alert
- **OneLake events**: File changed → trigger pipeline or alert
- **Workspace item events**: Item created/modified → trigger alert
---

## G. Exam Decision Quick Reference

| If the question asks... | Answer |
|------------------------|--------|
| "Central place to monitor all item runs" | **Monitoring Hub** |
| "CU consumption for a capacity" | **Capacity Metrics App** |
| "Historical KQL query/ingestion logs" | **Workspace Monitoring Eventhouse** |
| "Pipeline run details + which activity failed" | **Monitoring Hub** → clickthrough → **Activity Summary** |
| "Debug dynamic expression data in pipeline" | **Inputs/Outputs** panel in activity summary |
| "Dataflow failed — which table?" | **Refresh History** → click failed refresh |
| "Spark performance over time" | **Monitor Run Series** |
| "Deep dive into Spark job (skew, query plan)" | **Spark History Server** |
| "Events stopped flowing in eventstream" | **Data Insights** (check incoming vs outgoing) |
| "Eventstream destination errors" | **Runtime Logs** (click destination card in live mode) |
| "Warehouse query taking too long?" | **Query Activity Tab** → Long Running Queries |
| "Find most frequent warehouse queries" | **Query Activity Tab** → Frequently Run Queries |
| "Cancel a long-running warehouse query" | **Query Activity Tab** → Query Runs → Cancel |
| "Throttling happening on capacity" | **Capacity Metrics App** → CU % chart + System Events |
| "Alert on streaming data condition" | **Activator** (eventstream destination) |
| "Alert on pipeline failure" | **On Failure** → Office 365 / Teams activity |

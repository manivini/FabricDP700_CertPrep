# Orchestration — DP-700 Pillar 1 Revision Guide

## Exam Sub-topics Covered
- 1.4.1 Choose between Dataflow Gen 2, a pipeline and a notebook
- 1.4.2 Design and implement schedules and event-based triggers
- 1.4.3 Implement orchestration patterns with notebooks and pipelines

---

## A. Data Pipeline — The Primary Orchestration Tool

### What It Does
A visual, low-code orchestration tool for triggering and coordinating Fabric items
and external services. Think of it as Azure Data Factory (ADF) inside Fabric.

### Key Activities

| Activity Type | Activities | Purpose |
|--------------|-----------|---------|
| **Data Movement** | Copy Data | Move data from source to destination (100+ connectors) |
| **Fabric Items** | Notebook, Stored Procedure, Script, KQL, Dataflow, Semantic Model Refresh | Trigger Fabric compute |
| **Orchestration** | Invoke Pipeline, For Each, If Condition, Switch, Wait, Until | Control flow logic |
| **Notifications** | Office 365 Outlook, Teams | Send alerts on success/failure |
| **External** | Azure Databricks, Azure Functions, Web/Webhook/REST | Trigger external services |

### Copy Data Activity — Deep Dive
The only **data movement** activity. Key features:

| Feature | Detail |
|---------|--------|
| **Sources** | 100+ connectors: cloud DBs, SaaS, REST APIs, on-prem (via gateway) |
| **Destinations** | Any Fabric store + external stores (e.g., Azure SQL) |
| **On-premise data** | Via **on-premises data gateway** |
| **REST APIs** | Supports GET/POST with basic pagination |
| **Performance** | Configurable: intelligent throughput (4–256 CPU), degree of parallelism (default 128) |
| **Fault tolerance** | Skip incompatible rows, skip files with invalid names |
| **Logging** | Write detailed logs to Azure Blob storage |
| **Staging** | Enable staging via workspace Lakehouse or external storage |

**Exam signal:** "On-premise data" → Data Pipeline (Copy Data) or Dataflow Gen2 (both use gateway).

### Condition Flags (Dependencies Between Activities)

| Flag | Color | Next Activity Runs When... |
|------|-------|---------------------------|
| **On Success** | Green ✅ | Previous activity **succeeded** |
| **On Failure** | Red ❌ | Previous activity **failed** |
| **On Skip** | Gray ⏭ | Previous activity was **skipped** (not executed) |
| **On Completion** | Blue 🔵 | Previous activity completed (success OR failure, but NOT skip) |

### Deactivated Activities
- Right-click → Deactivate: Activity won't execute
- Treated as **succeeded** by default (downstream on-success activities will run)
- Useful for debugging — skip working activities, focus on broken ones

### Pipeline Parameters vs Variables

| | Parameters | Variables |
|---|-----------|----------|
| **Defined** | Before pipeline runs | Inside pipeline |
| **Set by** | External caller (parent pipeline, trigger, REST API) | Set Variable activity |
| **Reference** | `@pipeline().parameters.paramName` | `@variables('varName')` |
| **Use case** | Input from outside | Intermediate values during execution |

---

## B. Orchestration Patterns

### Pattern 1: Metadata-Driven Pipeline
Store connection details in a metadata table → read with Lookup → iterate with For Each.

```
[Lookup Activity] → reads metadata table (25 rows = 25 data sources)
        ↓
[For Each Loop] → iterates through each row
        ↓
[Copy Data Activity] → uses dynamic content: @item().source, @item().destination
```

**Benefits:**
- Pipeline never changes — just update metadata table for new sources
- Scalable: 1 pipeline handles N data sources

**Dynamic content syntax:**
- `@item().propertyName` — current item in For Each loop
- `@pipeline().parameters.paramName` — pipeline parameter
- `@variables('varName')` — pipeline variable

### Pattern 2: Parent-Child Architecture
Wrap complex logic in a child pipeline → call from parent via Invoke Pipeline.

```
PARENT PIPELINE:
[Lookup] → [For Each] → [Invoke Pipeline (child)]
                              ↓ passes parameters

CHILD PIPELINE:
Declares parameters → uses @pipeline().parameters.paramName
[Copy Data] → [Transform] → [Script] → [Semantic Model Refresh]
```

**Benefits:**
- Cleaner design — separation of concerns
- Reusable child pipelines
- Centralized error handling/notifications in parent
- Child pipeline parameters receive values from parent's For Each loop

**Invoke Pipeline activity:**
- Use the **legacy** version if you need return values from child → parent

### Pattern 3: Error Handling with Notifications

```
[Copy Data] →──On Success──→ [Transform]
     │
     └──On Failure──→ [Office 365 / Teams notification]
```

**Best practice:** Don't add notifications to every activity. Use parent-child architecture
and handle all notifications in the parent pipeline.

---

## C. Notebook Orchestration

### notebookutils.notebook.run() — Sequential
```python
# Runs ONE notebook, WAITS for it to finish, then continues
result = notebookutils.notebook.run("CleanData", timeout=600, arguments={"source": "sales"})
```
- **Blocks** until the called notebook finishes
- Can pass parameters via `arguments` dict
- Execution context is **separate** (variables NOT shared)
- Uses the **same Spark session** as the calling notebook

### notebookutils.notebook.runMultiple() — Parallel or DAG
```python
# Simple parallel: runs all at once
notebookutils.notebook.runMultiple(["CleanSales", "CleanProducts", "CleanCustomers"])

# DAG: control execution order
dag = {
    "activities": [
        {"name": "nb1", "path": "Notebook1", "timeoutPerCellInSeconds": 90},
        {"name": "nb2", "path": "Notebook2", "retry": 1, "retryIntervalInSeconds": 10,
         "dependencies": ["nb1"]},
        {"name": "nb3", "path": "Notebook3", "dependencies": ["nb1"]},
        {"name": "nb4", "path": "Notebook4", "dependencies": ["nb2", "nb3"]}
    ],
    "timeoutInSeconds": 3600,
    "concurrency": 3
}
notebookutils.notebook.validateDag(dag)  # Always validate first!
notebookutils.notebook.runMultiple(dag)
```

### DAG Properties

| Property | Level | Purpose |
|----------|-------|---------|
| `name` | Activity | Unique identifier for this notebook in the DAG |
| `path` | Activity | Notebook name (in same workspace) |
| `timeoutPerCellInSeconds` | Activity | Max time per cell |
| `retry` | Activity | Number of retries on failure |
| `retryIntervalInSeconds` | Activity | Wait between retries |
| `dependencies` | Activity | List of activity names that must complete first |
| `timeoutInSeconds` | DAG | Total DAG execution timeout |
| `concurrency` | DAG | Max notebooks running simultaneously |

### %run Magic Command
```python
%run Notebook2
```
- Runs another notebook in the **same execution context** (shared variables/functions)
- Different from `notebookutils.notebook.run()` which has **separate** context

### Session Sharing Summary

| Method | Session Sharing |
|--------|----------------|
| `notebookutils.notebook.run/runMultiple` | **Automatic** — same Spark session |
| `%run` | **Same context** — even shares variables |
| Pipeline notebook activities (no session tag) | **Separate** sessions (each notebook = new session) |
| Pipeline notebook activities (WITH session tag) | **Shared** session (same tag = same session) |
| High Concurrency mode | Multiple **users** share interactive session |

---

## D. Triggers

### Schedule Triggers
| Setting | Detail |
|---------|--------|
| **Available for** | Data pipelines, notebooks, Dataflow Gen2 |
| **Granularity** | Minute to month |
| **Time zone** | Configurable (auto-adjusts for DST) |
| **Best practice** | Schedule data pipeline (not individual notebooks) — centralized control |

### Event-Based Triggers (Azure Blob Storage)
- Fires when a **new file is uploaded** to Azure Blob Storage
- Configure: select pipeline to run, select blob storage connection
- Pipeline starts automatically on file arrival

### Real-Time Hub Triggers (Preview)
| Event Type | Examples |
|-----------|---------|
| **Job events** | Job created, job succeeded, job failed |
| **OneLake events** | File/folder created/modified in OneLake |
| **Workspace item events** | Item created/modified in workspace |

Can trigger: **Data pipelines**, **Eventstreams**, **Activator alerts**

### Semantic Model Refresh Triggers
| Method | How |
|--------|-----|
| **Auto-refresh (Direct Lake)** | Automatically reflects OneLake changes — always current |
| **Scheduled refresh** | Configure in semantic model settings (traditional) |
| **Pipeline activity** | Semantic Model Refresh activity — best control, fits into orchestration |
| **Semantic Link** | `fabric.refresh_dataset()` from notebooks |

---

## E. Dataflow Gen2

### What It Is
No-code / low-code data transformation tool using **Power Query Online** (M language).

### Key Facts

| Feature | Detail |
|---------|--------|
| **Interface** | Visual Power Query: ribbon, queries pane, diagram view, data preview |
| **Language** | M (generated behind the scenes from visual editing) |
| **Sources** | 100+ connectors (more than data pipelines) |
| **Destinations** | Fabric Lakehouse, Fabric Warehouse, Fabric SQL DB, Azure SQL DB, Azure Data Explorer |
| **Write modes** | Append or Replace |
| **Schema limitation** | New tables written to **dbo** schema only |
| **On-premise data** | Supported via on-premises data gateway |
| **Scheduling** | Same as pipelines (minute to month) |
| **In pipelines** | Can be used as a pipeline activity |

### Optimization Tips
- **Fast Copy:** Enable for performance (uses Copy Data infrastructure under the hood)
- **Staging:** Enable for large data / many transforms (writes to staging warehouse)
- **One query per dataflow:** Split complex multi-table dataflows into separate ones
- **If still slow:** Consider switching to notebook or data pipeline

### Dataflow Gen2 vs Data Pipeline

| | Dataflow Gen2 | Data Pipeline |
|---|---|---|
| **Best for** | Transforms (filter, pivot, merge, type conversion) | Orchestration + data movement |
| **Code** | No-code (Power Query / M) | Low-code (visual + expressions) |
| **Can orchestrate other items?** | No | **Yes** (notebooks, scripts, refresh, etc.) |
| **On-prem data** | Yes (gateway) | Yes (gateway) |
| **Complex transforms** | Moderate | Basic (column rename, type, drop) |

---

## F. Choosing Between Pipeline, Dataflow, and Notebook (1.4.1)

### Decision Matrix

| Requirement | → Choose |
|-------------|---------|
| Orchestrate multiple Fabric items | **Data Pipeline** |
| Simple no-code transforms | **Dataflow Gen2** |
| Complex transforms / big data / ML | **Notebook (PySpark)** |
| On-premise data ingestion | **Pipeline** or **Dataflow** (both use gateway) |
| Schedule semantic model refresh | **Pipeline** (Semantic Model Refresh activity) |
| "Minimize development effort" | **Dataflow Gen2** or **Pipeline** (not notebook) |
| Existing Python/Spark code | **Notebook** |
| SQL team needs to transform | **T-SQL** (Script activity in pipeline or directly in warehouse) |
| REST API with complex pagination | **Notebook** |
| Trigger on file arrival | **Pipeline** with event-based trigger |

### The Combined Pattern (Most Common)
```
Data Pipeline (orchestration)
    ├→ Copy Data (ingestion from external)
    ├→ Notebook (complex transforms)
    ├→ Script (T-SQL warehouse logic)
    ├→ Dataflow Gen2 (simple transforms for non-technical team)
    └→ Semantic Model Refresh (final step)
```

---

## G. Exam Decision Quick Reference

| If the question asks about... | Answer |
|------------------------------|--------|
| "Orchestrate end-to-end ETL" | **Data Pipeline** |
| "Parent calls child pipeline" | **Invoke Pipeline** activity |
| "Dynamic expressions in pipeline" | `@item().prop`, `@pipeline().parameters.param` |
| "Run notebooks in parallel from master notebook" | `notebookutils.notebook.runMultiple()` with list or DAG |
| "Control notebook execution order" | DAG with `dependencies` property |
| "Validate DAG before running" | `notebookutils.notebook.validateDag(dag)` |
| "Multiple pipeline notebooks share Spark session" | **Session tags** |
| "Multiple interactive notebooks share session" | **High concurrency** |
| "Trigger pipeline on file upload (Azure Blob)" | **Event-based trigger** |
| "Trigger pipeline on OneLake file change" | **Real-Time Hub** trigger |
| "No-code transforms for Power Query users" | **Dataflow Gen2** |
| "Notify team on pipeline failure" | **Office 365 / Teams** activity on On Failure path |
| "Activity should run whether previous succeeded or failed" | **On Completion** flag |
| "Deactivated activity in pipeline" | Treated as **succeeded** by default |
| "Pipeline doesn't change when new data sources added" | **Metadata-driven** pattern (update metadata table, not pipeline) |

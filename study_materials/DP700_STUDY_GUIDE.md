# DP-700 Study Guide: Skills Measured
## Implementing Data Engineering Solutions Using Microsoft Fabric
### Source: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700
### Last Updated: January 26, 2026

---

## Exam Info
- **Score required:** 700 or greater to pass
- **Skills required:** SQL, PySpark, KQL
- **Note:** Most questions cover GA features; some Preview features if commonly used

---

## Audience Profile
As a candidate, you should have subject matter expertise with:
- Data loading patterns
- Data architectures
- Orchestration processes

Responsibilities:
- Ingesting and transforming data
- Securing and managing an analytics solution
- Monitoring and optimizing an analytics solution

---

## Skills at a Glance
- **Implement and manage an analytics solution (30-35%)**
- **Ingest and transform data (30-35%)**
- **Monitor and optimize an analytics solution (30-35%)**

---

## PILLAR 1: Implement and Manage an Analytics Solution (30-35%)

### Configure Microsoft Fabric Workspace Settings
- Configure Spark workspace settings
- Configure domain workspace settings
- Configure OneLake workspace settings
- Configure data workflow workspace settings

### Implement Lifecycle Management in Fabric
- Configure version control
- Implement database projects
- Create and configure deployment pipelines

### Configure Security and Governance
- Implement workspace-level access controls
- Implement item-level access controls
- Implement row-level, column-level, object-level, and folder/file-level access controls
- Implement dynamic data masking
- Apply sensitivity labels to items
- Endorse items
- Implement and use workspace logging
- Configure and implement OneLake security

### Orchestrate Processes
- Choose between Dataflow Gen 2, a pipeline and a notebook
- Design and implement schedules and event-based triggers
- Implement orchestration patterns with notebooks and pipelines, including parameters and dynamic expressions

---

## PILLAR 2: Ingest and Transform Data (30-35%)

### Design and Implement Loading Patterns
- Design and implement full and incremental data loads
- Prepare data for loading into a dimensional model
- Design and implement a loading pattern for streaming data

### Ingest and Transform Batch Data
- Choose an appropriate data store
- Choose between dataflows, notebooks, KQL, and T-SQL for data transformation
- Create and manage shortcuts to data
- Implement mirroring
- Ingest data by using pipelines
- Ingest data by using continuous integration from OneLake
- Transform data by using Power Query (M), PySpark, SQL, and KQL
- Denormalize data
- Group and aggregate data
- Handle duplicate, missing, and late-arriving data

### Ingest and Transform Streaming Data
- Choose an appropriate streaming engine
- Choose between native storage, mirrored storage, or shortcuts in Real-Time Intelligence
- Choose between accelerated shortcuts and non-accelerated shortcuts in Real-Time Intelligence
- Process data by using eventstreams
- Process data by using Spark structured streaming
- Process data by using KQL
- Create windowing functions

---

## PILLAR 3: Monitor and Optimize an Analytics Solution (30-35%)

### Monitor Fabric Items
- Monitor data ingestion
- Monitor data transformation
- Monitor semantic model refresh
- Configure alerts

### Identify and Resolve Errors
- Identify and resolve pipeline errors
- Identify and resolve dataflow errors
- Identify and resolve notebook errors
- Identify and resolve eventhouse errors
- Identify and resolve eventstream errors
- Identify and resolve T-SQL errors
- Identify and resolve Shortcut errors

### Optimize Performance
- Optimize a lakehouse table
- Optimize a pipeline
- Optimize a data warehouse
- Optimize eventstreams and eventhouses
- Optimize Spark performance
- Optimize query performance

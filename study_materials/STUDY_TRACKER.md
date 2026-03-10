# DP-700 Study Tracker
## Implementing Data Engineering Solutions Using Microsoft Fabric

**Candidate:** Manish Sadhwani
**Target Score:** 700+ (out of 1000)
**Exam Status:** Preparing

---

## Resources Available
| # | Resource | Type | Status |
|---|----------|------|--------|
| 1 | [DP-700 Study Guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700) | Official Guide | Saved locally |
| 2 | [Will's Full Course (6h)](https://www.youtube.com/watch?v=KiB4eAeFRsw) | YouTube | Transcript downloaded |
| 3 | [Aleksi's Playlist (31 videos)](https://www.youtube.com/playlist?list=PLlqsZd11LpUEaz9mgMR-mQgbvscTI0Q5x) | YouTube | 20/26 transcripts downloaded |
| 4 | [Reitse's Blog](https://sqlreitse.com/2024/10/29/mastering-the-dp-700-your-guide-to-microsoft-fabric-certification/) | Blog | Accessible, topic posts linkable |
| 5 | OneNote Notes | Personal | Export to study_materials/ folder |
| 6 | [Certiace Practice](https://certiace.com/) | Practice Exams | Bookmark |
| 7 | [MS Learn Fabric Docs](https://learn.microsoft.com/en-us/fabric/) | Documentation | Fetchable on demand |

---

## How to Use This Tracker
- Start each new Copilot chat by saying: "Read the study tracker at `study_materials/STUDY_TRACKER.md` and let's continue prep"
- After each session, I'll update this file with your progress
- Status legend: ⬜ Not started | 🟡 In progress | ✅ Passed quiz | 🔴 Needs reinforcement

---

## PILLAR 1: Implement and Manage an Analytics Solution (30–35%)
**Overall Confidence: MEDIUM** — Concepts known, details shaky. Self-studied prior to interactive prep.
**Pillar 1 Revision Material: READY** — WORKSPACE_SETTINGS.md, LIFECYCLE_MANAGEMENT.md, SECURITY_GOVERNANCE.md, ORCHESTRATION.md created. Quiz pending.

### 1.1 Configure Microsoft Fabric Workspace Settings
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 1.1.1 | Configure Spark workspace settings | 🟡 | Medium | Self-studied. WORKSPACE_SETTINGS.md ready — review + quiz pending. |
| 1.1.2 | Configure domain workspace settings | 🟡 | Medium | Self-studied. WORKSPACE_SETTINGS.md ready — review + quiz pending. |
| 1.1.3 | Configure OneLake workspace settings | 🟡 | Medium | Self-studied. WORKSPACE_SETTINGS.md ready — review + quiz pending. |
| 1.1.4 | Configure data workflow workspace settings | 🟡 | Medium | Self-studied. WORKSPACE_SETTINGS.md ready — review + quiz pending. |

### 1.2 Implement Lifecycle Management in Fabric
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 1.2.1 | Configure version control | 🟡 | Medium | Self-studied. Heavily tested per exam feedback. LIFECYCLE_MANAGEMENT.md ready. |
| 1.2.2 | Implement database projects | 🟡 | Medium | Self-studied. LIFECYCLE_MANAGEMENT.md ready. |
| 1.2.3 | Create and configure deployment pipelines | 🟡 | Medium | Self-studied. LIFECYCLE_MANAGEMENT.md ready. |

### 1.3 Configure Security and Governance
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 1.3.1 | Implement workspace-level access controls | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |
| 1.3.2 | Implement item-level access controls | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |
| 1.3.3 | Implement row-level, column-level, object-level, and folder/file-level access controls | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md + TSQL_REVISION.md ready. |
| 1.3.4 | Implement dynamic data masking | 🟡 | Medium | Self-studied. Heavily tested per exam feedback. SECURITY_GOVERNANCE.md + TSQL_REVISION.md ready. |
| 1.3.5 | Apply sensitivity labels to items | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |
| 1.3.6 | Endorse items | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |
| 1.3.7 | Implement and use workspace logging | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |
| 1.3.8 | Configure and implement OneLake security | 🟡 | Medium | Self-studied. SECURITY_GOVERNANCE.md ready. |

### 1.4 Orchestrate Processes
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 1.4.1 | Choose between Dataflow Gen 2, a pipeline and a notebook | 🟡 | Medium | Self-studied. ORCHESTRATION.md ready. |
| 1.4.2 | Design and implement schedules and event-based triggers | 🟡 | Medium | Self-studied. ORCHESTRATION.md ready. |
| 1.4.3 | Implement orchestration patterns with notebooks and pipelines (parameters, dynamic expressions) | 🟡 | Medium | Self-studied. ORCHESTRATION.md ready. |

---

## PILLAR 2: Ingest and Transform Data (30–35%)

### 2.1 Design and Implement Loading Patterns
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 2.1.1 | Design and implement full and incremental data loads | 🟡 | Medium | Quizzed 3/5. Knows concepts, needs to lock in PySpark MERGE syntax. |
| 2.1.2 | Prepare data for loading into a dimensional model | ⬜ | - | SCD session pending |
| 2.1.3 | Design and implement a loading pattern for streaming data | ⬜ | - | Streaming session pending |

### 2.2 Ingest and Transform Batch Data
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 2.2.1 | Choose an appropriate data store | 🟡 | Medium | DATA_STORES_GUIDE.md created. Review pending. |
| 2.2.2 | Choose between dataflows, notebooks, KQL, and T-SQL for data transformation | 🟡 | Medium | DATA_STORES_GUIDE.md section C covers tool decision matrix. Review pending. |
| 2.2.3 | Create and manage shortcuts to data | 🟡 | Medium | DATA_STORES_GUIDE.md section E covers shortcuts. Review pending. |
| 2.2.4 | Implement mirroring | 🟡 | Medium | DATA_STORES_GUIDE.md section F covers 3 mirroring types. Review pending. |
| 2.2.5 | Ingest data by using pipelines | ⬜ | - | |
| 2.2.6 | Ingest data by using continuous integration from OneLake | ⬜ | - | |
| 2.2.7 | Transform data by using Power Query (M), PySpark, SQL, and KQL | ✅ | High | PySpark quizzed 8/8. KQL quizzed 8/8. T-SQL quizzed 9/12. Weak: DDM partial mask counting, time travel vs clone recovery, MERGE INSERT syntax. |
| 2.2.8 | Denormalize data | ⬜ | - | |
| 2.2.9 | Group and aggregate data | ⬜ | - | |
| 2.2.10 | Handle duplicate, missing, and late-arriving data | ⬜ | - | |

### 2.3 Ingest and Transform Streaming Data
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 2.3.1 | Choose an appropriate streaming engine | ✅ | High | Eventstream vs Spark Structured Streaming decision matrix covered. Quizzed in Session 4. |
| 2.3.2 | Choose between native storage, mirrored storage, or shortcuts in Real-Time Intelligence | 🟡 | Medium | OneLake availability, shortcuts, mirroring concepts covered in KQL deep dive. |
| 2.3.3 | Choose between accelerated shortcuts and non-accelerated shortcuts in Real-Time Intelligence | ⬜ | - | |
| 2.3.4 | Process data by using eventstreams | ✅ | High | Eventstream sources, transformations, destinations, direct ingestion covered. Quizzed 8/8. |
| 2.3.5 | Process data by using Spark structured streaming | 🟡 | Medium | Covered conceptually in KQL session. readStream/writeStream syntax from PySpark session. |
| 2.3.6 | Process data by using KQL | ✅ | High | Full KQL syntax deep dive: operators, filtering, summarize, management commands, materialized views, functions. Quizzed 8/8. |
| 2.3.7 | Create windowing functions | ✅ | High | All 5 window types covered: tumbling, hopping, sliding, session, snapshot. |

---

## PILLAR 3: Monitor and Optimize an Analytics Solution (30–35%)
**Pillar 3 Revision Material: READY** — MONITORING.md, ERROR_HANDLING.md, OPTIMIZATION.md created. Quiz pending.

### 3.1 Monitor Fabric Items
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 3.1.1 | Monitor data ingestion | 🟡 | Medium | MONITORING.md ready — Monitoring Hub, Capacity Metrics App, Workspace Monitoring, per-item tools. Review + quiz pending. |
| 3.1.2 | Monitor data transformation | 🟡 | Medium | MONITORING.md ready — pipeline activity summary, dataflow refresh history, spark monitor run series. Review + quiz pending. |
| 3.1.3 | Monitor semantic model refresh | 🟡 | Medium | MONITORING.md ready — Monitoring Hub, Semantic Link, refresh history. Review + quiz pending. |
| 3.1.4 | Configure alerts | 🟡 | Medium | MONITORING.md ready — On-Failure notifications, Activator, Real-Time Hub triggers. Review + quiz pending. |

### 3.2 Identify and Resolve Errors
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 3.2.1 | Identify and resolve pipeline errors | 🟡 | Medium | ERROR_HANDLING.md ready — retry settings, fault tolerance, on-fail notifications, inputs/outputs debugging. Review + quiz pending. |
| 3.2.2 | Identify and resolve dataflow errors | 🟡 | Medium | ERROR_HANDLING.md ready — refresh history, table-level failures, type mismatches. Review + quiz pending. |
| 3.2.3 | Identify and resolve notebook errors | 🟡 | Medium | ERROR_HANDLING.md ready — Spark History Server, diagnostics (skew), monitor run series. Review + quiz pending. |
| 3.2.4 | Identify and resolve eventhouse errors | 🟡 | Medium | Covered in KQL session + ERROR_HANDLING.md: .show ingestion failures, Runtime Logs, OneLake conflicts. |
| 3.2.5 | Identify and resolve eventstream errors | 🟡 | Medium | Covered in KQL session + ERROR_HANDLING.md: Runtime Logs (live mode), Data Insights metrics. |
| 3.2.6 | Identify and resolve T-SQL errors | 🟡 | Medium | ERROR_HANDLING.md ready — Query Activity Tab, Query Insights schema, common Fabric T-SQL errors. Review + quiz pending. |
| 3.2.7 | Identify and resolve Shortcut errors | 🟡 | Medium | ERROR_HANDLING.md ready — cache expiry, >1GB files, connectivity, permissions. Review + quiz pending. |

### 3.3 Optimize Performance
| # | Sub-topic | Status | Confidence | Notes |
|---|-----------|--------|------------|-------|
| 3.3.1 | Optimize a lakehouse table | 🟡 | Medium | OPTIMIZATION.md ready — VACUUM, OPTIMIZE, V-ORDER, partitioning, small file problem. Review + quiz pending. |
| 3.3.2 | Optimize a pipeline | 🟡 | Medium | OPTIMIZATION.md ready — retry, fault tolerance, intelligent throughput, parallelism, staging. Review + quiz pending. |
| 3.3.3 | Optimize a data warehouse | 🟡 | Medium | OPTIMIZATION.md ready — V-ordering (irreversible), Query Activity Tab, Query Insights schema. Review + quiz pending. |
| 3.3.4 | Optimize eventstreams and eventhouses | 🟡 | Medium | Covered in KQL session + OPTIMIZATION.md: filter/project early, has vs contains, materialized views, retention/caching. |
| 3.3.5 | Optimize Spark performance | 🟡 | Medium | OPTIMIZATION.md ready — custom pools, environments, session tags, reserve max cores, code-level tips. Review + quiz pending. |
| 3.3.6 | Optimize query performance | 🟡 | Medium | OPTIMIZATION.md ready — cross-engine best practices (T-SQL, KQL, PySpark). Review + quiz pending. |

---

## Session Log
| Date | Session | Topics Covered | Quiz Score | Notes |
|------|---------|----------------|------------|-------|
| 2026-03-03 | Session 1 | Setup: transcripts, study guide, project structure | N/A | Downloaded Will's transcript (6h), 20 of Aleksi's videos, extracted OneNote notes |
| 2026-03-03 | Session 2 | Pillar 2: Loading Patterns (full/incremental/mirroring), PySpark deep dive | 3/5 (Loading) | PySpark revision file created. Weak: DeltaTable vs DataFrame syntax, on-prem ingestion patterns. Strong: mirroring concepts, watermark pattern. |
| 2026-03-04 | Session 3 | PySpark deep dive Q&A + quiz | 8/8 (PySpark) | Covered: notebooks, engines, notebookutils, read/write, Delta vs Parquet, MERGE, DeltaTable vs DataFrame, streaming, session tags, DAG orchestration, high concurrency, warehoue vs lakehouse, windowing, watermarks, data quality. Created PYSPARK_REVISION.md, PYSPARK_LAST_MINUTE.md, FINAL_MOCK_EXAM.md. |
| 2026-03-05/06 | Session 4 | KQL & Real-Time Intelligence deep dive + quiz | 8/8 (KQL) | Full KQL deep dive: Eventhouse architecture, OneLake availability, KQL syntax (operators, filtering, summarize, management commands), materialized views, functions, eventstream (sources/transforms/destinations/windows), streaming architectures (medallion, update policies), optimization (filter early, has vs contains), error handling. Created KQL_REVISION.md, KQL_LAST_MINUTE.md. Extensive Q&A on: query sets, shortcuts vs OneLake availability, dual-destination eventstream for archival, retention policy applies to OneLake Delta files, Manage Fields is visual UI not KQL code, eventstream vs KQL windows, update policies, Activator, Workspace Monitoring Eventhouse. |
| 2026-03-07/08 | Session 5 | T-SQL deep dive + cross-access architecture + quiz | 9/12 (T-SQL) | Full T-SQL revision: 21 sections (A-U) covering ingestion methods, PK constraints, surrogate keys, dimensional modeling, SCD types, RLS/OLS/CLS/DDM, cross-DB queries, time travel/cloning, V-Order, ranking, UNION, data types, views, stored procs, pipeline execution. Extensive cross-access testing: Spark SQL→Warehouse fails (REQUIRES_SINGLE_PART_NAMESPACE), %%tsql magic works, three-part naming across SQL endpoints, shortcut requirements, OneLake security preview (RLS/CLS in Spark). Built cross-access matrix (L1-L4) with confidence levels. Tested: bikestream shortcut, Lakehouse↔Warehouse↔Mirrored DB access. Updated TSQL_REVISION.md (21 sections), TSQL_LAST_MINUTE.md (19 sections + session discussion). Weak: DDM partial mask suffix counting, time travel vs clone for recovery, MERGE INSERT syntax trap. |

---

## Transcript Mapping
This maps exam topics to available transcript files for quick reference.

### Will's Course (single 6h video - covers all topics)
- `transcripts/will_course/DP-700_Exam_Full_Course_*_plain.txt`
- `transcripts/will_course/DP-700_Exam_Full_Course_*_timestamped.txt`

### Aleksi's Playlist (topic-specific videos)
| Video # | File Prefix | Covers Topics |
|---------|-------------|---------------|
| 01 | Course Intro | Overview |
| 02 | Scope, Skills & Essential Tools | Overview |
| 03 | Core Structure and Terminology | 1.1 |
| 04 | Programming Languages | 2.2.7 |
| 05 | Eventstream | 2.3.4 |
| 06 | Eventstream Windowing Functions | 2.3.7 |
| 07 | Data Pipelines | 1.4, 2.2.5 |
| 08 | Dataflow Gen2 | 1.4.1, 2.2.2 |
| 09 | Notebooks | 1.4, 2.2.2 |
| 10 | Configure Spark | 1.1.1 |
| 11 | Spark Structured Streaming | 2.3.5 |
| 12 | Lakehouse | 2.2.1, 3.3.1 |
| 13 | Warehouse | 2.2.1, 3.3.3 |
| 14 | Slowly Changing Dimensions | 2.1.2 |
| 15 | Eventhouse | 2.3.1, 3.3.4 |
| 16 | Mirroring | 2.2.4 |
| 17 | Roles and Access Levels | 1.3.1, 1.3.2 |
| 18 | Row, Column & Object-Level Security | 1.3.3 |
| 19 | Dynamic Data Masking | 1.3.4 |
| 20 | Governance | 1.3.5, 1.3.6 |
| 21* | Version Control | 1.2.1 |
| 22* | Deployment Pipelines | 1.2.3 |
| 23* | SQL Database Project | 1.2.2 |
| 24* | Choosing Data Stores & Tools | 2.2.1, 2.2.2 |
| 25* | Event Triggers & Alerts | 3.1.4 |
| 26* | Monitoring | 3.1 |

*\* Transcript not yet downloaded (rate-limited). Retry with: `python scripts/retry_failed.py`*

### Reitse's Blog Posts (fetchable on demand)
| Topic | Blog URL |
|-------|----------|
| Configure Spark workspace settings | https://sqlreitse.com/2024/11/05/dp-700-exam-training-configure-spark-workspace-settings/ |
| Configure domain workspace settings | https://sqlreitse.com/2024/11/15/dp-700-exam-training-configure-domain-workspace-settings/ |
| Configure OneLake workspace settings | https://sqlreitse.com/2024/11/19/dp-700-exam-training-configure-onelake-workspace-settings/ |
| Configure version control | https://sqlreitse.com/2024/11/29/dp-700-configure-version-control/ |
| Implement database projects | https://sqlreitse.com/2025/09/29/dp-700-training-implement-database-projects/ |
| Deployment pipelines | https://sqlreitse.com/2024/12/21/dp-700-training-create-and-configure-deployment-pipelines/ |
| Workspace-level access controls | https://sqlreitse.com/2025/03/14/dp-700-training-workspace-access-level-controls/ |
| Item-level access controls | https://sqlreitse.com/2025/04/18/dp-700-training-item-level-access/ |
| Dynamic data masking | https://sqlreitse.com/2025/03/04/dp-700-training-data-masking/ |
| Endorse items | https://sqlreitse.com/2025/01/27/dp-700-training-endorse-promote-and-certify-your-items/ |
| Choose appropriate data store | https://sqlreitse.com/2025/02/17/dp-700-training-choose-an-appropriate-data-store/ |
| Data transformation options | https://sqlreitse.com/2025/02/11/dp-700-training-data-transformation-options/ |
| Create and manage shortcuts | https://sqlreitse.com/2025/05/13/dp-700-training-create-and-manage-shortcuts-to-data/ |
| Process data using eventstreams | https://sqlreitse.com/2025/01/06/dp-700-training-exploring-event-streams/ |
| Process data using KQL | https://sqlreitse.com/2025/01/21/dp-700-certification-process-data-using-kql/ |
| Create windowing functions | https://sqlreitse.com/2025/01/10/dp-700-training-create-windowing-functions/ |
| Monitor Fabric items | https://sqlreitse.com/2025/04/22/dp-700-training-monitor-hub/ |
| Orchestration | https://sqlreitse.com/2025/12/01/dp-700-training-orchestration/ |
| Workspace logging | https://sqlreitse.com/2025/07/21/dp-700-training-workspace-logging/ |

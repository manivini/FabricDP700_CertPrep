# DP-700 Certification Prep — Microsoft Fabric Data Engineer Associate

A comprehensive, open-source study kit for the **DP-700: Implementing Data Engineering Solutions Using Microsoft Fabric** certification exam.

## What's Inside

### Study Materials (`study_materials/`)
Structured revision guides covering all three exam pillars:

| File | Pillar | Topics |
|------|--------|--------|
| **WORKSPACE_SETTINGS.md** | 1 | Spark pools, environments, domains, OneLake settings |
| **LIFECYCLE_MANAGEMENT.md** | 1 | Git integration, database projects, deployment pipelines |
| **SECURITY_GOVERNANCE.md** | 1 | Workspace roles, OLS/CLS/RLS/DDM, endorsement, sensitivity labels |
| **ORCHESTRATION.md** | 1 | Pipelines, notebooks, triggers, Dataflow Gen2 |
| **DATA_STORES_GUIDE.md** | 2 | Lakehouse vs Warehouse vs Eventhouse decision matrix |
| **PYSPARK_REVISION.md** | 2 | PySpark syntax, DeltaTable, streaming, notebook orchestration |
| **KQL_REVISION.md** | 2 | KQL operators, materialized views, eventstream, update policies |
| **TSQL_REVISION.md** | 2 | Fabric T-SQL differences, COPY INTO, SCD, security syntax |
| **MONITORING.md** | 3 | Monitoring Hub, Capacity Metrics App, per-item monitoring |
| **ERROR_HANDLING.md** | 3 | Error diagnosis for all item types |
| **OPTIMIZATION.md** | 3 | OPTIMIZE, V-ORDER, VACUUM, partitioning, KQL optimization |

### Last-Minute Cheat Sheets
Read these 30 minutes before the exam:

| File | Sections | Exam Traps |
|------|----------|------------|
| **PILLAR1_LAST_MINUTE.md** | 24 sections | 20 exam traps |
| **PILLAR2_LAST_MINUTE.md** | 21 sections | 24 exam traps |
| **PILLAR3_LAST_MINUTE.md** | 19 sections | 24 exam traps |

### Mock Exams
| File | Questions | Coverage |
|------|-----------|----------|
| **FINAL_MOCK_EXAM.md** | 54 questions | All 3 pillars with answer key |
| **MOCK_EXAM_2.md** | 50 questions | All 3 pillars with answer key |

### Utility Scripts (`scripts/`)
Python scripts used to download and process YouTube transcripts for study material creation.

## Exam Structure

| Pillar | Weight | Topics |
|--------|--------|--------|
| **1. Implement & Manage** | 30–35% | Workspace settings, lifecycle management, security, orchestration |
| **2. Ingest & Transform** | 30–35% | Loading patterns, data stores, PySpark, T-SQL, KQL, streaming |
| **3. Monitor & Optimize** | 30–35% | Monitoring tools, error handling, performance optimization |

## How to Use This Repo

1. **Start with** `STUDY_TRACKER.md` — overview of all topics and progress tracking
2. **Read revision guides** for each pillar (the detailed `.md` files)
3. **Review last-minute cheat sheets** — focus on the exam trap tables
4. **Take mock exams** — target 80%+ before booking the exam
5. **Re-read last-minute files** 30 minutes before the exam

## Key Exam Traps (Preview)

- CI/CD for Spark settings → **Environment** (not custom pool)
- Lakehouse SQL endpoint → **read-only** (can't INSERT/UPDATE)
- `email()` DDM mask → always shows **`.com`** (use `partial()` to preserve domain)
- OneLake Data Access Model → **one-way door** (cannot disable)
- V-ORDER OFF in Warehouse → **irreversible**
- `spark.read` for streaming → **WRONG** (must use `spark.readStream`)
- Default PySpark write mode → **errorifexists** (not overwrite)

See the full 68 exam traps across all three last-minute files.

## Resources Used

- [Official DP-700 Study Guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700)
- [Microsoft Fabric Documentation](https://learn.microsoft.com/en-us/fabric/)
- Will's Full DP-700 Course (YouTube)
- Aleksi's DP-700 Playlist (YouTube)
- [Reitse's Blog](https://sqlreitse.com/2024/10/29/mastering-the-dp-700-your-guide-to-microsoft-fabric-certification/)

## Disclaimer

This is a community study resource. Content is based on publicly available documentation and course materials. Always refer to [Microsoft's official documentation](https://learn.microsoft.com/en-us/fabric/) for the most up-to-date information.

## License

MIT — free to use, share, and modify. If this helps you pass, consider starring the repo!

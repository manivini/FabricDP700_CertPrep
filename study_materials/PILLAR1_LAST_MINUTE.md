# DP-700 Last Minute — Pillar 1: Implement & Manage an Analytics Solution

Read this 30 minutes before the exam. Covers workspace settings, lifecycle management,
security/governance, and orchestration.

---

## TOP EXAM TRAPS — Pillar 1

| # | Trap / Trick | What They Want You to Pick Wrong | Correct Answer |
|---|-------------|--------------------------------|----------------|
| 1 | CI/CD for Spark settings | Custom pool | **Environment** (Fabric item — tracks in git, deploys via pipelines) |
| 2 | Change starter pool node size | Any node size option | **Cannot change** — Medium nodes, locked |
| 3 | Domain Admin sees workspace data? | Yes (they manage the domain) | **No** — domain admin ≠ workspace access |
| 4 | Delegated tenant settings to domains | Many settings | **Only 2**: sensitivity labels + certification |
| 5 | Who can switch git branches? | Member or Contributor | **Admin only** — and it affects **everyone** in workspace |
| 6 | Lakehouse tables tracked in git? | Yes (tables are items) | **No** — nothing from Lakehouse Tables is tracked |
| 7 | Refresh schedule after deployment pipeline | Automatically transferred | **Lost** — must recreate via API or manually |
| 8 | Direct Lake model after deploy to Test | Auto-redirects to Test Lakehouse | **Wrong target** — needs **deployment rules** to redirect |
| 9 | OLS/CLS set but user sees all data | OLS/CLS is broken | User has workspace Viewer role or "Read all data" checkbox — **overrides** OLS/CLS |
| 10 | `email()` DDM mask on `.org` address | Shows `.org` | Always shows **`.com`** — use `partial()` to preserve real domain |
| 11 | Disable OneLake Data Access Model | Just turn it off | **One-way door** — cannot disable once enabled |
| 12 | On Completion condition flag | Runs on success, failure, AND skip | Runs on success OR failure, but **NOT skip** |
| 13 | Deactivated pipeline activity | Treated as failed/skipped | Treated as **succeeded** — downstream On Success activities will run |
| 14 | Dataflow Gen2 new table schema | User-chosen schema | Always writes to **dbo** schema only |
| 15 | Capacity Admin grants workspace access | Yes (they manage capacity) | **No** — Capacity Admin ≠ workspace access |
| 16 | Who can commit to git? | Admin only | Admin, Member, **and Contributor** (not Viewer) |
| 17 | Database project deploys data + schedules | Yes (full deployment) | **Structure only** — no data, no schedules, no security policies |
| 18 | Member vs Contributor distinction | Same permissions | Member can **share items + create warehouse/mirroring**; Contributor cannot |
| 19 | DENY vs GRANT priority | Last applied wins | **DENY always wins** (DENY > GRANT > default) |
| 20 | NULL values with DDM | Masked like other values | **Never masked** — NULLs always show as NULL |

---

## 1. Spark Settings — Three Levels

| Level | What | CI/CD? |
|-------|------|--------|
| **Starter Pool** | Default. Medium nodes, ~10s startup, can't change node size. | N/A |
| **Custom Pool** (workspace setting) | Change node size. Slower startup (minutes). | **No** |
| **Environment** (Fabric item) | Node size + Python libraries + Spark properties. | **Yes** |

**Exam rule:** CI/CD for Spark settings → **Environment**, not custom pool.

---

## 2. High Concurrency vs Session Tags

| Feature | Where | What |
|---------|-------|------|
| **High Concurrency** | Workspace Spark settings | Multiple **notebooks** share one session (same user, max 5) |
| **Session Tags** | Pipeline notebook activities | Multiple **pipeline notebooks** share one session (same tag) |

---

## 3. Reserve Maximum Cores

| Setting | Planning | Effect |
|---------|----------|--------|
| **OFF** (default) | Optimistic — minimum cores | Better sharing, might be slower |
| **ON** | Pessimistic — maximum cores | Stable for this job, blocks others |

---

## 4. Domains — Who Can Do What

| Role | Create Domains | Assign Workspaces | Grant Workspace Access |
|------|---------------|-------------------|----------------------|
| **Fabric Admin** | ✅ | ✅ (bulk) | ✅ |
| **Domain Admin** | ❌ | ✅ | **❌** |
| **Domain Contributor** | ❌ | Own workspace only | ❌ |

Domain Admin ≠ workspace access. Being domain admin doesn't let you see data.

---

## 5. Delegated Tenant Settings (Domains)

Only two settings can be delegated to domain level:
1. **Default sensitivity labels**
2. **Certification of items** (endorsement)

---

## 6. OneLake File Explorer — What Shows by Default

| Item | Shows? | How to Enable |
|------|--------|---------------|
| Lakehouse tables | ✅ Yes | Automatic |
| Warehouse tables | ✅ Yes | Automatic |
| KQL tables | ❌ No | Enable OneLake Availability |
| Semantic models | ❌ No | Tenant setting + per-model + must be import mode |

---

## 7. Shortcut Caching

- Only for: **S3, S3-compatible, Google Cloud Storage** (NOT ADLS Gen2)
- **24-hour rule**: cache removed if not accessed
- **1 GB max**: files >1 GB never cached

---

## 8. Git Integration — What Gets Tracked

| Tracked ✅ | NOT Tracked ❌ |
|-----------|---------------|
| Warehouse structure (CREATE TABLE/VIEW) | Lakehouse tables (nothing!) |
| Notebooks, Pipelines, Environments | Data (never committed) |
| SQL Project (auto-created) | Refresh schedules |
| | File data, environment resource files |

**Golden rule:** If not in git → won't get deployed.

---

## 9. Git Permissions

| Operation | Admin | Member | Contributor | Viewer |
|-----------|-------|--------|-------------|--------|
| Connect/switch git | ✅ | ❌ | ❌ | ❌ |
| Commit/Pull | ✅ | ✅ | ✅ | ❌ |
| Branch out to new workspace | ✅ | ✅* | ✅* | ❌ |

*Requires "create workspaces" tenant permission. Branch switch affects **everyone**.

---

## 10. Database Projects — The Workflow

```
Warehouse → git → clone locally → VS Code (SQL DB Projects extension) → edit → BUILD (DAC pack) → PUBLISH (via SQL connection string) → Fabric
```

DAC pack = portable artifact for automated CI/CD via Azure Pipelines.

---

## 11. Deployment Pipelines

- 2–10 stages. Manual deploy (API available for automation).
- **Deployment rules**: needed for Direct Lake semantic models (redirect connections per stage)
- **Item pairing**: deployed items stay paired even if renamed. Subsequent deploys overwrite (no duplicates).
- **If not in git → won't be deployed** (refresh schedules, data, files)

---

## 12. Workspace Roles — Key Distinctions

| | Admin | Member | Contributor | Viewer |
|---|---|---|---|---|
| Delete workspace | ✅ | ❌ | ❌ | ❌ |
| Add admins | ✅ | ❌ | ❌ | ❌ |
| Add people/share items | ✅ | ✅ | ❌ | ❌ |
| Create/edit items | ✅ | ✅ | ✅ | ❌ |
| View/read | ✅ | ✅ | ✅ | ✅ |

---

## 13. Item-Level Sharing — Prerequisites for OLS/CLS

Share warehouse/lakehouse with **NO boxes ticked** = read permission only (front door, no data).
Then use `GRANT SELECT` for granular access.

If user has workspace Viewer role or "Read all data" checkbox → OLS/CLS is **overridden**.

---

## 14. Four Security Types — Syntax Cheat Sheet

```sql
-- RLS: 3 steps (schema + function + policy)
CREATE SECURITY POLICY ... ADD FILTER PREDICATE fn(col) ON table WITH (STATE = ON)

-- OLS: GRANT on table
GRANT SELECT ON table TO role

-- CLS: GRANT with columns
GRANT SELECT ON table (col1, col2) TO role

-- DDM: 4 functions
default()  |  email()  |  random(start,end)  |  partial(prefix,"padding",suffix)
```

---

## 15. DDM Traps

- `email()` always masks domain as `.com` → use `partial()` to preserve original domain
- DDM only masks **display** — NOT a security feature alone. Combine with RLS/CLS.
- NULL values are **never** masked
- Contributors/Members/Admins see **unmasked** data by default
- Cloned tables **inherit** DDM

---

## 16. Endorsement Levels

| Level | Who Can Apply | Key Phrase |
|-------|--------------|-----------|
| **Promoted** | Any user with write permission | "Recommended for use" |
| **Certified** | Users specified by Fabric admin | "Meets organizational quality standards" |
| **Master Data** | Users specified by Fabric admin | "Core source of truth" — data stores only |

One endorsement per item. An item can have a certified TAG + master data ENDORSEMENT simultaneously.

---

## 17. Sensitivity Labels

- Created in **Microsoft Purview** (not Fabric)
- Fabric admin enables in admin portal
- Can enforce encryption, watermarks, export restrictions
- Optional: **downstream inheritance** (labeled Lakehouse → report inherits label)

---

## 18. OneLake Data Access Model (Lakehouse Spark Security)

- Role-based access for tables AND files in Lakehouse
- Enable in Lakehouse UI → **one-way door** (cannot disable!)
- Replaces OLS/CLS for Spark endpoint (which doesn't support T-SQL security)

---

## 19. Orchestration — Pipeline Condition Flags

| Flag | Runs When |
|------|-----------|
| **On Success** ✅ | Previous succeeded |
| **On Failure** ❌ | Previous failed |
| **On Skip** ⏭ | Previous was skipped |
| **On Completion** 🔵 | Previous completed (success OR failure, NOT skip) |

Deactivated activities = treated as **succeeded** by default.

---

## 20. Metadata-Driven Pipeline Pattern

```
Lookup (reads metadata table) → For Each → Copy Data (@item().source, @item().destination)
```
Pipeline never changes — just update metadata table for new sources.

---

## 21. Parent-Child Pipeline

- Parent: Lookup → For Each → **Invoke Pipeline** (child)
- Child: Declares parameters, uses `@pipeline().parameters.paramName`
- Centralize error handling/notifications in parent

---

## 22. Notebook Orchestration

| Method | Context | Session |
|--------|---------|---------|
| `notebookutils.notebook.run()` | **Separate** context | Same Spark session |
| `notebookutils.notebook.runMultiple()` | Separate context | Same Spark session |
| `%run NotebookName` | **Shared** context (shares variables!) | Same session |

DAG: `dependencies` property controls order. Always `validateDag()` first.

---

## 23. Triggers

| Type | Fires On |
|------|----------|
| **Schedule** | Time-based (minute to month) |
| **Event (Blob Storage)** | New file in Azure Blob |
| **Real-Time Hub** | Job events, OneLake events, workspace item events |
| **Direct Lake auto-refresh** | OneLake changes reflected automatically |
| **Semantic model scheduled refresh** | Traditional refresh schedule |
| **Pipeline Semantic Model Refresh activity** | Best control — fits orchestration |

---

## 24. Dataflow Gen2 Quick Facts

- No-code (Power Query / M language)
- 100+ sources, 5 destinations (Lakehouse, Warehouse, SQL DB, Azure SQL, ADX)
- New tables → **dbo** schema only
- **Fast Copy** + **Staging** for optimization
- Highest CU consumer of all data tools

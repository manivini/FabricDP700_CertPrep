# Workspace Settings — DP-700 Pillar 1 Revision Guide

## Exam Sub-topics Covered
- 1.1.1 Configure Spark workspace settings
- 1.1.2 Configure domain workspace settings
- 1.1.3 Configure OneLake workspace settings
- 1.1.4 Configure data workflow workspace settings

---

## A. Spark Workspace Settings

### Starter Pool (Default)
Every workspace gets a starter pool automatically. Key facts:

| Setting | Value |
|---------|-------|
| **Startup time** | ~10 seconds (fast — Microsoft keeps compute running 24/7) |
| **Node size** | **Medium** (locked — cannot change) |
| **Node family** | Memory optimized (locked) |
| **Auto-scale** | ON by default (1–10 nodes, depends on capacity SKU) |
| **Dynamic executor allocation** | ON by default |
| **Cost** | Only when you run code (not idle) |

**Exam trap:** You **cannot** change node size on the starter pool. If a question asks
about changing node size → custom pool or environment.

### Custom Spark Pools
Created in Workspace Settings → Spark Settings → Pool tab.

| Setting | Value |
|---------|-------|
| **Startup time** | Several minutes (slower than starter pool) |
| **Node size** | Configurable (Small / Medium / Large / XL) |
| **Node family** | Memory optimized (same) |
| **Auto-scale** | Configurable range |
| **CI/CD support** | **NO** — workspace-level custom pools cannot be deployed via git/deployment pipelines |

**When to create custom pools:**
- Very large datasets that need bigger nodes
- Multiple concurrent users competing for resources
- High variance in job sizes (separate pools for big vs small jobs)
- Data science / ML model training (GPU not yet available, but larger compute helpful)

### Environments (The CI/CD-Friendly Option)
An Environment is a **Fabric item** (like a notebook or pipeline) that packages Spark settings.

| Feature | Custom Pool (Workspace Setting) | Environment (Fabric Item) |
|---------|-------------------------------|--------------------------|
| Change node size | Yes | Yes |
| Pre-install Python libraries | No | **Yes** (from PyPI or custom .whl) |
| Git / Version Control | **No** | **Yes** |
| Deployment Pipelines | **No** | **Yes** |
| Spark properties | Limited | **Yes** (individual properties) |
| Cross-workspace | N/A | **No** (must duplicate via deployment) |
| Native Execution Engine | No | **Yes** (toggle per environment) |
| Set as workspace default | Yes | Yes |
| Attach to individual notebooks | N/A | Yes (per-notebook) |

**Exam key point:** If a question mentions CI/CD + Spark settings → **Environment**, not custom pool.

### Three Levels of Spark Configuration

```
Level 1: Capacity Settings (Admin Portal)
   ├→ Allow/disallow custom pool creation for workspaces
   ├→ Enable/disable starter pool
   └→ If disabled here → workspace admins see options grayed out

Level 2: Workspace Settings
   ├→ Custom pool (workspace default)
   ├→ Environment (workspace default)
   ├→ High concurrency settings
   └→ Reserve maximum cores

Level 3: Item Level (per notebook/job)
   ├→ Attach specific environment
   └→ Override settings within code (if "customize compute" is enabled)
```

### High Concurrency
Allows **multiple notebooks to share the same Spark session** (same user).

**Conditions for session sharing:**
- Same user
- Same default Lakehouse
- Same Spark compute configuration
- Same environment-level libraries (inline pip installs are OK)
- Maximum **5 notebooks** per shared session

**Pipeline session sharing:** Use **session tags** — notebooks with the same tag string
share a Spark session within a pipeline run.

### Reserve Maximum Cores Setting

| Setting | Planning | Effect |
|---------|----------|--------|
| **OFF** (default) | Optimistic — reserves minimum cores needed | Better for sharing; jobs might be slower |
| **ON** | Pessimistic — reserves maximum cores | Stable for this job; blocks resources for others |

### Other Settings

| Setting | Default | What It Does |
|---------|---------|-------------|
| **Session timeout** | 20 minutes | When idle Spark sessions are terminated |
| **Customize compute for items** | Off | Allow users to change Spark settings per notebook |
| **Native Execution Engine** | Off | Accelerated query execution (enable per environment) |

---

## B. Domain Workspace Settings

### What Are Domains?
A logical grouping of workspaces by business area (Sales, Finance, HR, etc.).
Created in the **Admin Portal → Domains tab**.

### Domain Hierarchy
```
Fabric Tenant
  └── Domain: Sales
        ├── Subdomain: APAC Sales
        ├── Subdomain: EMEA Sales
        └── Subdomain: Americas Sales
              ├── Workspace: Sales-Dev
              ├── Workspace: Sales-Test
              └── Workspace: Sales-Prod
```

Subdomains **inherit admins** from the parent domain (no separate subdomain admins).

### Domain Roles

| Role | Can Do | Cannot Do |
|------|--------|-----------|
| **Fabric Admin** | Create/delete domains, appoint domain admins, view ALL domains | N/A — can do everything |
| **Domain Admin** | Add/remove contributors, assign/remove workspaces, edit domain metadata | Create/delete domains, grant workspace access |
| **Domain Contributor** | Assign their own workspace to a domain | Edit domain settings, manage contributors, access admin portal |

**Key exam point:** Domain Admin does **NOT** grant workspace-level access. Being a domain admin
doesn't mean you can see the data inside workspaces.

### Assigning Workspaces to Domains
Three methods:
1. **By workspace name** — manual, one at a time
2. **By workspace admin** — all workspaces where a person is admin
3. **By capacity** — all workspaces on a specific capacity (bulk)

*Methods 2 and 3 are bulk assignment — done by Fabric Admin or Domain Admin.*

### Delegated Tenant Settings
Fabric admin can delegate certain tenant-level settings down to the domain level:
- **Default sensitivity labels** — set per domain
- **Certification of items** (endorsement) — set per domain

These are the only two currently delegatable settings.

---

## C. OneLake Workspace Settings

### OneLake File Explorer
Desktop app (like OneDrive) for browsing OneLake files/folders locally.

| Item Type | Visible by Default? | How to Enable |
|-----------|-------------------|---------------|
| Lakehouse tables | **Yes** | Automatic |
| Warehouse tables | **Yes** | Automatic |
| KQL database tables | **No** | Enable OneLake Availability (per database/table) |
| Semantic models | **No** | Tenant setting + per-model setting; requires import mode |

**Tenant setting:** Must be enabled by Fabric admin to allow users to use OneLake File Explorer.

### Shortcut Caching (Workspace Setting)
Reduces egress fees from external cloud providers by caching files in OneLake.

| Rule | Detail |
|------|--------|
| **Applies to** | AWS S3, S3-compatible (Cloudflare R2), Google Cloud Storage |
| **NOT needed for** | ADLS Gen2 (already in Azure — no egress) |
| **24-hour rule** | Cache removed if not accessed for 24 hours |
| **1 GB max** | Files > 1 GB are never cached |
| **Auto-refresh** | Cache updates when source file changes |
| **Invisible** | Users don't know/control whether they're hitting cache or source |

### Apache Airflow Jobs
Managed Apache Airflow service in Fabric for orchestration.

| Feature | Detail |
|---------|--------|
| **What it is** | Run Python DAGs (directed acyclic graphs) on managed infrastructure |
| **Configurable** | Compute node size, autoscaling, number of nodes |
| **Compute** | Separate from Spark pools (different infrastructure) |
| **Probable exam scope** | Settings only — unlikely to test Airflow DAG code |

---

## D. Exam Decision Quick Reference

| If the question asks about... | Answer |
|------------------------------|--------|
| "Change Spark node size" | **Custom pool** or **Environment** (not starter pool) |
| "CI/CD for Spark settings" | **Environment** (not custom pool) |
| "Pre-install Python libraries" | **Environment** |
| "Fastest Spark startup" | **Starter pool** (~10 seconds) |
| "Multiple notebooks sharing a session" | **High concurrency** (interactive) or **Session tags** (pipeline) |
| "Capacity admin disabled custom pools" | Settings grayed out at workspace level |
| "Group workspaces by business area" | **Domains** |
| "Domain admin can see workspace data?" | **No** — domain admin ≠ workspace access |
| "Delegate endorsement settings" | **Delegated tenant settings** at domain level |
| "Reduce S3 egress costs" | **Shortcut caching** (workspace setting) |
| "KQL data not showing in OneLake File Explorer" | Enable **OneLake Availability** |

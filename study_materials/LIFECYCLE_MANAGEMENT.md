# Lifecycle Management — DP-700 Pillar 1 Revision Guide

## Exam Sub-topics Covered
- 1.2.1 Configure version control
- 1.2.2 Implement database projects
- 1.2.3 Create and configure deployment pipelines

---

## A. Version Control (Git Integration)

### Setup — Three Levels

#### Level 1: Tenant Admin Settings (Admin Portal)
| Setting | Purpose | Required? |
|---------|---------|-----------|
| "Users can synchronize workspace items with git repositories" | **Essential** — enables git for the whole tenant | **Yes — always** |
| "Users can export to git repos in other geographical locations" | Multi-geo support (DevOps in different region than Fabric capacity) | If needed |
| "Users can sync workspace items with GitHub repositories" | Enable GitHub (default is Azure DevOps only) | If using GitHub |
| "Create workspaces" | Needed for "Branch out to new workspace" feature | If using feature branches |

#### Level 2: Azure DevOps / GitHub Setup
**Azure DevOps:** Organization → Project → Repo → Branch (+ add users to project)
**GitHub:** Display name + Personal Access Token + Repository URL

#### Level 3: Workspace Settings
Connect workspace to git: **Organization → Project → Repo → Branch → (optional) Git Folder**

Only **workspace admins** can connect/disconnect/update git connections.

### Permissions for Git Operations

| Operation | Admin | Member | Contributor | Viewer |
|-----------|-------|--------|-------------|--------|
| Connect/remove/update git repo | ✅ | ❌ | ❌ | ❌ |
| Switch branch (affects EVERYONE) | ✅ | ❌ | ❌ | ❌ |
| Check out a new branch | ✅ | ❌ | ❌ | ❌ |
| Commit changes | ✅ | ✅ | ✅ | ❌ |
| Pull remote updates | ✅ | ✅ | ✅ | ❌ |
| Branch out to new workspace | ✅ | ✅* | ✅* | ❌ |

*Requires "create workspaces" tenant permission.

**Critical:** Switching branches changes the workspace for **everyone** — it's not per-user.

### What Gets Checked Into Git (and What Doesn't)

| Item | Tracked? | Notes |
|------|----------|-------|
| **Data Warehouse structure** | ✅ | CREATE TABLE, CREATE VIEW statements, SQL project |
| **Notebooks** | ✅ | Code cells, metadata |
| **Data Pipelines** | ✅ | Pipeline JSON definition |
| **Environments** | ✅ | Spark settings, library configs |
| **Lakehouse tables** | ❌ | **Nothing** gets tracked — tables not in git |
| **Lakehouse files** | ❌ | File data never committed |
| **Refresh schedules** | ❌ | Must recreate manually or via API |
| **Any data (rows)** | ❌ | Never committed |
| **Environment resource files** | ❌ | Physical files not tracked |

### The Golden Rule
**If it doesn't get checked into version control, it won't get deployed.**

This means:
- Lakehouse tables → not in git → not deployed (use notebook with CREATE TABLE as workaround)
- Refresh schedules → not in git → not deployed (use `create item schedule` REST API)
- Data → never committed, never deployed

### Branching Out to a New Workspace
- Copies **everything** from current branch into a **new workspace** on a new branch
- Used for **feature branch development**: develop in feature branch → submit PR → merge to main
- **All or nothing** — can't branch out individual items
- Requires "create workspaces" tenant permission

### Source Control UI
- **Source Control button** in workspace shows uncommitted changes count
- **Changes panel**: Shows new/modified/deleted items with status icons
- **Updates panel**: Shows remote changes not yet pulled into workspace
- **Branches tab**: Check out new branch, switch branch, branch out

---

## B. Database Projects

### What They Are
A method for deploying structural changes to a **Fabric Data Warehouse** using VS Code.
(Also available for Fabric SQL Database — preview.)

### The Workflow

```
Step 1: Warehouse structure committed to Azure DevOps via git integration
                    ↓
Step 2: Clone the repo locally
                    ↓
Step 3: Open in VS Code with "SQL Database Projects" extension
                    ↓
Step 4: Make changes (add tables, views, schemas)
                    ↓
Step 5: BUILD → creates a DAC pack file (.dacpac)
                    ↓
Step 6: PUBLISH → deploy DAC pack to Fabric via SQL connection string
```

### Key Concepts

| Concept | What It Is |
|---------|-----------|
| **SQL Database Project** | A folder structure representing your data warehouse (schemas, tables as .sql files) |
| **DAC pack (.dacpac)** | A portable artifact/package representing the database — can be used in automated CI/CD |
| **SQL connection string** | How you publish back to Fabric — get from warehouse settings in Fabric UI |
| **VS Code extension** | "SQL Database Projects" — required for build/publish workflow |

### Getting the SQL Project
Three ways:
1. **Auto-created** when you commit a warehouse to git (recommended)
2. Right-click warehouse in Fabric → "Download SQL Database Project"
3. Click the download button in warehouse toolbar

### Why This Matters for CI/CD
The DAC pack can be:
- Built automatically in an **Azure DevOps pipeline**
- Published automatically back to Fabric
- Used for **automated deployment** across Dev → Test → Prod

### What Gets Deployed
- Table structures (CREATE TABLE)
- Views (CREATE VIEW)
- Schemas
- **NOT**: Data, refresh schedules, security policies

---

## C. Deployment Pipelines

### What They Are
A Fabric feature for copying/promoting items between stages (usually Dev → Test → Prod).

### Key Configuration

| Setting | Detail |
|---------|--------|
| **Number of stages** | 2 to 10 |
| **Stage names** | Customizable (Dev/Test/Prod is just convention) |
| **One workspace per stage** | Each stage connects to a separate workspace |
| **Manual process** | Deploy button in UI (but API available for automation) |

### Deployment Rules
Change parameters between environments automatically during deployment:

**Why needed:** A Direct Lake semantic model in Dev points at Dev Lakehouse.
When deployed to Test, it should point at Test Lakehouse — not still read from Dev.

| Semantic Model Type | Deployment Rules Needed? |
|--------------------|-------------------------|
| **Direct Lake** | **Yes** — must create rules to redirect connections |
| **Import mode** | **No** — auto-binding handles connection updates |

### Item Pairing
- Deployed items have an **under-the-hood connection** between stages
- Even if renamed in target stage, **pairing is maintained**
- Subsequent deployments **overwrite** the paired item (not create duplicates)
- Visible in new UI: Source Stage Item + Selected Stage Item both populated → paired

### The New Deployment Pipeline UI
- Select **target stage first** (unintuitive — works backward)
- Compare source items vs target items
- Status: "Different from source," "Only in source," etc.
- Deploy selected items from source to target

### What Gets Deployed (and What Doesn't)

| Deployed | NOT Deployed |
|----------|-------------|
| Notebook code | Data |
| Pipeline definitions | Refresh schedules |
| Warehouse structure | Lakehouse tables (empty shell only) |
| Environment settings | File data |
| Semantic model definition | Security policies (per-environment) |

### Automation Options
- **REST API** for deployment pipelines
- **PowerShell scripts** calling the API
- **Azure DevOps pipelines** triggering deployment
- Can combine with database projects for warehouse-specific deployments

---

## D. Exam Decision Quick Reference

| If the question asks about... | Answer |
|------------------------------|--------|
| "Set up git for the first time" | Enable tenant setting → set up DevOps repo → connect workspace |
| "Lakehouse tables not in version control" | Expected — use notebook with CREATE TABLE as workaround |
| "Refresh schedule lost after deployment" | Expected — recreate via API or manually |
| "Deploy warehouse changes via CI/CD" | **Database projects** + DAC pack |
| "Move items from Dev to Test" | **Deployment pipeline** |
| "Direct Lake semantic model points to wrong Lakehouse after deploy" | Need **deployment rules** |
| "Who can switch branches?" | **Admin only** (affects all users) |
| "Who can commit changes?" | Admin, Member, Contributor (not Viewer) |
| "Feature branch development in Fabric" | **Branch out to new workspace** |
| "Automated deployment to production" | Deployment pipeline API or database project via Azure Pipelines |

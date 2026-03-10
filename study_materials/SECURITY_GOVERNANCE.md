# Security & Governance — DP-700 Pillar 1 Revision Guide

## Exam Sub-topics Covered
- 1.3.1 Implement workspace-level access controls
- 1.3.2 Implement item-level access controls
- 1.3.3 Implement row-level, column-level, object-level, and folder/file-level access controls
- 1.3.4 Implement dynamic data masking
- 1.3.5 Apply sensitivity labels to items
- 1.3.6 Endorse items
- 1.3.7 Implement and use workspace logging
- 1.3.8 Configure and implement OneLake security

---

## A. The Security Hierarchy

```
Tenant Level (Fabric Admin)
    ↓
Capacity Level (Capacity Admin)
    ↓
Domain Level (Domain Admin)
    ↓
Workspace Level (Workspace Roles: Admin, Member, Contributor, Viewer)
    ↓
Item Level (Share individual warehouses, lakehouses, etc.)
    ↓
Object / File Level (table-level GRANT SELECT, OneLake Data Access)
    ↓
Column Level (GRANT SELECT with column list)
    ↓
Row Level (Filter function + Security Policy)
    ↓
Display Level (Dynamic Data Masking — masks display only)
```

**Critical rule:** Higher-level permissions **override** lower-level restrictions.
If someone is a workspace Viewer → they can query all tables → OLS/CLS is useless.

---

## B. Admin Hierarchy

| Role | Scope | Key Powers |
|------|-------|-----------|
| **Global Administrator** (Entra ID) | All Microsoft services | Keys to the kingdom |
| **Fabric Administrator** | Entire Fabric tenant | Admin portal, can promote self to any workspace |
| **Capacity Administrator** | Specific capacity | Workload settings, workspace assignment. **Does NOT grant workspace access.** |
| **Domain Administrator** | Specific domain | Manage domain contributors/workspaces. **Does NOT grant workspace access.** |
| **Workspace Admin** | Specific workspace | Full control over workspace items |

---

## C. Workspace-Level Roles (1.3.1)

### Permissions Table

| Capability | Admin | Member | Contributor | Viewer |
|---|---|---|---|---|
| Delete workspace | ✅ | ❌ | ❌ | ❌ |
| Add/remove admins | ✅ | ❌ | ❌ | ❌ |
| Add people / assign roles | ✅ | ✅ | ❌ | ❌ |
| Share items at item level | ✅ | ✅ | ❌ | ❌ |
| Allow others to reshare | ✅ | ✅ | ❌ | ❌ |
| Create/edit/delete items | ✅ | ✅ | ✅ | ❌ |
| Create warehouse/mirroring items | ✅ | ✅ | ❌ | ❌ |
| View/read all content | ✅ | ✅ | ✅ | ✅ |
| Connect to SQL endpoints | ✅ | ✅ | ✅ | ✅ |
| View execution outputs | ✅ | ✅ | ✅ | ✅ |
| Execute notebooks/pipelines | ✅ | ✅ | ✅ | ❌ |

### Key Distinctions
- **Admin vs Member:** Admin can add other admins and delete workspace. Member cannot.
- **Member vs Contributor:** Member can share items and add people. Contributor cannot. Contributor also cannot create warehouse or mirroring items.
- **Viewer:** Can see everything but cannot execute or modify anything.

### How to Assign
- Workspace → Manage Access → add user/group → select role
- Can assign to: individual users, Microsoft 365 groups, Entra ID security groups

---

## D. Item-Level Sharing (1.3.2)

When you share an item (warehouse or lakehouse) with someone, you choose additional permissions:

### Lakehouse Sharing Permissions

| Permission Checkbox | What It Grants |
|-------------------|----------------|
| **No boxes ticked** | Can open Lakehouse, connect to SQL endpoint, read default semantic model. **Cannot read any data.** |
| **Read all SQL endpoint data** | Read all tables/views via T-SQL (like db_datareader) |
| **Read all Apache Spark & subscribe to events** | Access raw files via Spark, **required for creating shortcuts** |
| **Build reports on default semantic model** | Connect from Power BI Desktop/Service |

### Warehouse Sharing Permissions

| Permission Checkbox | What It Grants |
|-------------------|----------------|
| **No boxes ticked** | Can connect. **Cannot see any data.** This is the prerequisite for OLS/CLS. |
| **Read all data using SQL** | Read all tables via T-SQL |
| **Read all OneLake data** | Access underlying OneLake files via Spark |
| **Build reports on default semantic model** | Power BI access |

### The "Read Permission Only" Prerequisite
For OLS and CLS to work, the user must have **no boxes ticked** — just the base read permission (front door access, no data). Then you add granular access via GRANT SELECT.

### Where Shared Items Appear
Item-level shared items do NOT appear in the user's workspace panel.
They access them via the **OneLake Catalog** (formerly OneLake Data Hub).

---

## E. Granular Security — OLS, CLS, RLS (1.3.3)

### Security per Engine

| Security Type | Warehouse (T-SQL) | Lakehouse SQL Endpoint | Lakehouse Spark Endpoint |
|--------------|-------------------|----------------------|--------------------------|
| **OLS** (table) | ✅ `GRANT SELECT ON table` | ✅ | ❌ (use OneLake Data Access) |
| **CLS** (column) | ✅ `GRANT SELECT ON table(cols)` | ✅ | ❌ |
| **RLS** (row) | ✅ Function + Policy | ✅ | ❌ |

**Critical:** Security is **per-engine**. Setting RLS on the Warehouse does NOT protect
the same data accessed via Spark. Each engine needs its own security configuration.

### Object-Level Security (OLS)
Control access to entire tables, views, or schemas:

```sql
-- Grant table access to a role
GRANT SELECT ON sales.Orders TO sales_reps

-- Grant table access to individual user
GRANT SELECT ON sales.Orders TO [user@company.com]

-- Grant entire schema (includes future tables in that schema)
GRANT SELECT ON SCHEMA::marketing TO marketing_team

-- Deny specific table (overrides grant)
DENY SELECT ON marketing.Budget TO marketing_team

-- Revoke (removes previous grant/deny, returns to default)
REVOKE SELECT ON hr.Salaries FROM analytics_team
```

**Priority:** DENY > GRANT > default (no access)

### Column-Level Security (CLS)
Hide specific columns while showing the rest:

```sql
-- Only these two columns are visible
GRANT SELECT ON sales.Details (customer_id, created_date) TO sales_reps

-- Deny a specific column
DENY SELECT (salary) ON hr.Employees TO general_users
```

### Row-Level Security (RLS)
Filter rows dynamically per logged-in user — 3-step process:

```sql
-- Step 1: Security schema (optional but good practice)
CREATE SCHEMA security

-- Step 2: Table-valued function
CREATE FUNCTION security.fn_FilterByUser(@SalesRep nvarchar(100))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN SELECT 1 AS result WHERE @SalesRep = USER_NAME()

-- Step 3: Security policy
CREATE SECURITY POLICY security.SalesPolicy
ADD FILTER PREDICATE security.fn_FilterByUser(SalesRep)
    ON sales.Orders
WITH (STATE = ON)
```

### OneLake Data Access Model (Lakehouse Spark Endpoint)
Role-based access for Lakehouse tables AND files — the Spark equivalent of OLS:

- Enable in Lakehouse UI → **one-way door** (cannot disable once enabled!)
- Create roles → select tables/folders → add users/groups
- Applies across **all compute engines** (Spark, T-SQL, Power BI)
- Still in **preview** but expected in DP-700 scope

---

## F. Dynamic Data Masking (1.3.4)

### Four Mask Functions

| Mask | Keyword | Use For | Masked Output |
|------|---------|---------|---------------|
| **Default** | `default()` | Any type | Strings→XXXX, Numbers→0, Dates→1900-01-01 |
| **Email** | `email()` | Email addresses | `jXXX@XXXX.com` (always .com) |
| **Random** | `random(start, end)` | Numeric | Random number in range |
| **Partial** | `partial(prefix, padding, suffix)` | Custom | Show N chars start + padding + N chars end |

### Apply to New Table
```sql
CREATE TABLE dbo.Employees (
    Name varchar(100) MASKED WITH (FUNCTION = 'default()'),
    Email varchar(100) MASKED WITH (FUNCTION = 'email()'),
    Salary int MASKED WITH (FUNCTION = 'random(10000, 100000)'),
    Phone varchar(20) MASKED WITH (FUNCTION = 'partial(4, "XXXX", 0)')
)
```

### Apply to Existing Table
```sql
ALTER TABLE dbo.Employees ALTER COLUMN Phone ADD MASKED WITH (FUNCTION = 'partial(4, "XXXX", 0)')
```

### Remove a Mask
```sql
ALTER TABLE dbo.Employees ALTER COLUMN Phone DROP MASKED
```

### Who Sees Masked vs Unmasked Data
- **Admin, Member, Contributor:** See **unmasked** data by default
- **Viewer / shared users:** See **masked** data
- `GRANT UNMASK ON table TO user` — allows specific user to see unmasked
- **NULL values are NEVER masked** (they show as NULL)

### CRITICAL WARNING
DDM only masks the **display** — underlying data is unchanged. Users can **infer** real
data by probing with WHERE clauses. **Always combine DDM with RLS/CLS.**

### Exam Trap: email() vs partial() for Emails
- `email()` ALWAYS masks domain as `.com` — if original is `.org`, it changes to `.com`
- If you need to preserve the domain → use `partial()` instead

### DDM + Table Cloning
Cloned tables **inherit DDM** from the original. No need to reapply masks.

---

## G. Sensitivity Labels (1.3.5)

### What They Are
Labels that classify and protect Fabric items (e.g., "Confidential," "Public," "Highly Restricted").

### Key Facts
- Created and managed in **Microsoft Purview** (NOT inside Fabric)
- Fabric admin must enable the feature in Admin Portal
- Requires specific licenses (Microsoft Purview Information Protection)
- Can enforce: encryption, watermarks, usage restrictions (especially on exports)
- Applied via: top toolbar OR item settings
- **Downstream inheritance:** Optional — if a labeled Lakehouse feeds a report, the report can inherit the label

---

## H. Endorsement (1.3.6)

### Three Endorsement Levels

| Level | Who Can Apply | Applies To | Meaning |
|-------|--------------|------------|---------|
| **Promoted** | Any user with write permission on the item | All Fabric items (except PBI dashboards) | "Recommended for use" |
| **Certified** | Only users specified by Fabric admin (Admin Portal) | All Fabric items (except PBI dashboards) | "Meets organizational quality standards" |
| **Master Data** | Only users specified by Fabric admin | **Data stores only** (Lakehouses, Warehouses, semantic models) — NOT pipelines/dataflows | "Core single source of truth" |

### Rules
- An item can have **only ONE endorsement** at a time
- Admin Portal: Customize documentation URL, enable "make certified content discoverable"
- "Discoverable" = users can SEE certified items but must request access

### Exam Trap (From Aleksi's Quiz)
You **can** apply a "certified" **tag** and a "master data" **endorsement** simultaneously —
because tags and endorsements are different things.

---

## I. Workspace Logging (1.3.7)

### Workspace Monitoring Eventhouse
- Enable in Workspace Settings → creates a monitoring Eventhouse
- Streams logs in real time into KQL tables
- **Costs extra CUs** (it's a real Eventhouse consuming capacity)

### Log Tables Available
| Table | Content |
|-------|---------|
| KQL Query Logs | Every KQL query — who, when, duration, success/fail |
| Ingestion Results | Ingestion operations — success/fail, row counts |
| Command Logs | Management commands run on KQL databases |
| Data Operation Logs | Data operations across monitored items |

### Currently Supported Items
- Event house / KQL database
- GraphQL operations
- Mirrored databases
- Semantic models

---

## J. Exam Decision Quick Reference

| If the question asks about... | Answer |
|------------------------------|--------|
| "Least privilege" | Share at item level with read-only → GRANT specific tables/columns |
| "User needs ONE table in warehouse" | Share warehouse (no boxes) → `GRANT SELECT ON table` |
| "Hide salary column" | CLS: `GRANT SELECT ON table(visible_cols) TO role` |
| "Each sales rep sees own data" | RLS: function + security policy |
| "Mask phone numbers" | DDM: `partial(N, "XXXX", 0)` |
| "Mask emails preserving domain" | DDM: `partial()` NOT `email()` (email always shows .com) |
| "Lakehouse file-level security" | **OneLake Data Access Model** |
| "Core source of organizational data" | **Master Data** endorsement |
| "Meets quality standards" | **Certified** endorsement |
| "Who can certify items?" | Users specified by **Fabric admin in Admin Portal** |
| "Labels for compliance" | **Sensitivity labels** (managed in Purview) |
| "Historical query audit logs" | **Workspace Monitoring Eventhouse** |
| "OLS not working — user sees all tables" | User has workspace role or "read all data" → overrides OLS |
| "RLS on Spark endpoint" | **Not supported** — use OneLake Data Access Model |

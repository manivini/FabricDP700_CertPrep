# DP-700 Last Minute T-SQL Concepts — Quick Refresh

These are the tricky concepts and Fabric-specific T-SQL differences.
Read this 30 minutes before the exam.

---

## 1. Primary Keys in Fabric — DIFFERENT from SQL Server!

- **Cannot** specify PK during `CREATE TABLE` — must use `ALTER TABLE`
- Always **non-clustered** and **NOT ENFORCED**
- Duplicates are allowed — PK is for query optimization + documentation only
- **Identity columns are NOT supported** — use ROW_NUMBER() workaround

```sql
ALTER TABLE dbo.Products
ADD CONSTRAINT PK_Products PRIMARY KEY NONCLUSTERED (ProductID) NOT ENFORCED
```

---

## 2. Five Table Creation / Ingestion Methods

| Method | Creates Table? | Inserts Data? | Key Point |
|--------|---------------|--------------|-----------|
| `CREATE TABLE` | Yes | No | Bare structure only |
| `COPY INTO` | No (table must exist) | Yes | **Fastest** for Azure Blob / ADLS Gen2 files (CSV, Parquet only) |
| `INSERT INTO...SELECT` | No | Yes | Table to table |
| `SELECT INTO` | **Yes** (new table) | Yes | Like CTAS but older syntax |
| `CREATE TABLE AS SELECT` (CTAS) | **Yes** (new table) | Yes | One-step create + populate |

All five are **full load** methods — none are incremental.

---

## 3. Surrogate Key Pattern (Memorize This)

```sql
DECLARE @max_key int;
SET @max_key = ISNULL((SELECT MAX(SurrogateKey) FROM dbo.Dim), 0);

INSERT INTO dbo.Dim (SurrogateKey, NaturalKey, ...)
SELECT @max_key + ROW_NUMBER() OVER (ORDER BY NaturalKey), NaturalKey, ...
FROM staging.Updates;
```

Why: Identity columns don't exist in Fabric → this is the workaround.

---

## 4. SCD Type Decision Guide

| Scenario | → Type |
|----------|--------|
| "Never changes" | **Type 0** |
| "Overwrite with current value" / "no history needed" | **Type 1** |
| "Track full history" / "historical reporting" | **Type 2** |
| "Current + previous value only" | **Type 3** |

---

## 5. SCD Type 2 — Two-Step Update (Memorize!)

```sql
-- Step 1: Close old record
UPDATE DimCustomer SET ValidTo = GETDATE(), IsCurrent = 0
WHERE CustomerID = 103 AND IsCurrent = 1

-- Step 2: Insert new version
INSERT INTO DimCustomer (SurrogateKey, CustomerID, Name, ValidFrom, ValidTo, IsCurrent)
VALUES (NewKey, 103, 'Jane Johnson', GETDATE(), '9999-12-31', 1)
```

Key rules:
- ValidTo of old = ValidFrom of new (must match)
- Same natural key, different surrogate keys
- IsCurrent = 1 for latest, 0 for historical

---

## 6. Security — The 4 Types (Memorize Syntax!)

### Row-Level Security (RLS) — 3 steps
```sql
CREATE SCHEMA security
CREATE FUNCTION security.fn_filter(@rep nvarchar(100)) RETURNS TABLE
WITH SCHEMABINDING AS RETURN SELECT 1 WHERE @rep = USER_NAME()
CREATE SECURITY POLICY security.pol ADD FILTER PREDICATE
security.fn_filter(SalesRep) ON sales.Orders WITH (STATE = ON)
```

### Object-Level Security (OLS) — GRANT SELECT on table
```sql
GRANT SELECT ON sales.Orders TO sales_reps
GRANT SELECT ON sales.Orders TO [user@company.com]
```

### Column-Level Security (CLS) — GRANT SELECT with columns
```sql
GRANT SELECT ON sales.Details (customer_id, created_date) TO sales_reps
```

### Dynamic Data Masking (DDM) — 4 functions
```sql
-- Default:  MASKED WITH (FUNCTION = 'default()')
-- Email:    MASKED WITH (FUNCTION = 'email()')
-- Random:   MASKED WITH (FUNCTION = 'random(10000, 100000)')
-- Partial:  MASKED WITH (FUNCTION = 'partial(4, "XXXX", 0)')
```

---

## 7. DDM Partial Mask — How It Works

`partial(prefix, padding, suffix)`:
- prefix = number of visible chars at START
- padding = replacement string in the MIDDLE
- suffix = number of visible chars at END

| Input | Mask | Output |
|-------|------|--------|
| "John Smith" | `partial(1, "XXXX", 0)` | `JXXXX` |
| "+1-555-1234" | `partial(4, "XXXX", 0)` | `+1-5XXXX` |

---

## 8. DDM Warning — NOT a Security Feature!

DDM only masks the **display**. Underlying data is unchanged. Users can **probe with WHERE clauses** to infer real values. **ALWAYS combine DDM with RLS/CLS.**

---

## 9. Security Prerequisite — READ PERMISSION ONLY

For OLS and CLS to work, the user must have item-level **read permission only** (no boxes ticked when sharing). If they have:
- Workspace Viewer role → sees ALL tables → OLS/CLS overridden
- "Read all data using SQL" checkbox → sees ALL data → OLS/CLS overridden

**Exam phrase:** "Least privilege" = share with read-only, then GRANT specific tables/columns.

---

## 10. Where Each Security Type Works

| Security | Warehouse T-SQL | Lakehouse SQL endpoint | Lakehouse Spark |
|----------|----------------|----------------------|----------------|
| **RLS** | ✅ | ✅ | ❌ |
| **OLS** | ✅ (GRANT SELECT) | ✅ | ❌ (use OneLake Data Access) |
| **CLS** | ✅ | ✅ | ❌ |
| **DDM** | ✅ | ✅ | ❌ |

Spark endpoint uses **OneLake Data Access Model** (role-based folder/table access) instead.

---

## 11. V-Ordering

- **ON by default** in Fabric (Warehouse AND Lakehouse)
- ~15% write penalty, significant read speedup
- `ALTER DATABASE CURRENT SET VORDER = OFF` — **IRREVERSIBLE** for Warehouse
- Turn OFF for write-heavy bronze/staging; keep ON for read-heavy gold/analytics

---

## 12. Cross-Database Queries

```sql
SELECT * FROM OtherWarehouse.dbo.Customers
```

- Both must be in **same workspace**
- Use **three-part naming**: `[ItemName].[Schema].[Table]`
- Can query Lakehouse SQL endpoint from Warehouse (read-only)

---

## 13. Time Travel & Table Cloning

```sql
-- Time travel (up to 30 days)
SELECT * FROM Products OPTION (FOR TIMESTAMP AS OF '2026-03-01T00:00:00')

-- Clone current
CREATE TABLE Products_Clone AS CLONE OF Products

-- Clone from point in time
CREATE TABLE Products_Backup AS CLONE OF Products AT ('2026-03-05T00:00:00')
```

- Clones are **zero-copy** (metadata only, minimal storage)
- Clones **inherit RLS and DDM**
- Same workspace only

---

## 14. COPY INTO vs Other Methods

| If question mentions... | → Use |
|------------------------|------|
| "Fastest ingestion from ADLS Gen2" | **COPY INTO** |
| "Create + populate in one step" | **CTAS** |
| "Table already exists, add rows from another table" | **INSERT INTO...SELECT** |
| "On-premise data" | **Data Pipeline** or **Dataflow Gen2** (via gateway) |
| "No-code / low-code" | **Dataflow Gen2** |
| "Complex transformations" | **Notebook (PySpark)** |

---

## 15. Warehouse vs Lakehouse — Write Operations

| Operation | Warehouse | Lakehouse |
|-----------|-----------|-----------|
| Write from T-SQL | **Yes** (full DML) | **No** (SQL endpoint is read-only) |
| Write from PySpark | **No** | **Yes** |
| CREATE VIEW | **Yes** | **No** |
| Stored Procedures | **Yes** | **No** |
| MERGE (incremental) | Coming soon | **Yes** (via Spark SQL / Delta) |

Common pattern: PySpark writes to Lakehouse → shortcut or cross-query from Warehouse.

---

## 16. Cross-Access Matrix — How Data Stores Connect (Same Workspace)

> **Key Rule: Shortcuts can ONLY be created inside a Lakehouse or KQL Database. NOT inside a Warehouse or Mirrored DB.**

### L1) Warehouse — Who Can Connect To It

| Connection | How | Read | Write | Same WS Only? | Confidence |
|---|---|---|---|---|---|
| **Native SQL Query Editor** | T-SQL in Fabric UI | Yes | Yes | N/A | 📄 |
| **Native Visual Query Editor** | Drag-and-drop in UI | Yes | No | N/A | 📄 |
| **Python Notebook (%%tsql magic)** | `%%tsql -artifact WH -type Warehouse` | Yes | Yes (T-SQL DML) | N/A | ✅ Tested |
| **Lakehouse SQL endpoint** | Three-part naming (click +Warehouse in explorer) | Yes | No (read-only endpoint) | Yes | ✅ Tested |
| **Mirrored DB SQL endpoint** | Three-part naming | Yes | No (read-only endpoint) | Yes | 📄 |
| **Other Warehouse** | Three-part naming | Yes | Yes (INSERT INTO...SELECT) | Yes | 📄 |
| **KQL DB** | Shortcut into KQL DB → `external_table()` | Yes | No | Yes | 📄 |
| **Eventhouse endpoint (Preview)** | KQL or SQL via EH endpoint | Yes | No | 📄 TBD | 📄 Preview |
| **External tools** | SSMS, Power BI, ODBC, JDBC, dbt, OLE DB, ADS — SQL connection string + Entra ID | Yes | Yes (via T-SQL) | No (external) | 📄 |

### L2) Lakehouse SQL Analytics Endpoint — Who Can Connect To It

| Connection | How | Read | Write | Same WS Only? | Confidence |
|---|---|---|---|---|---|
| **Native SQL Query Editor** | T-SQL in Fabric UI | Yes | No (read-only) | N/A | 📄 |
| **Native Visual Query Editor** | Drag-and-drop in UI | Yes | No (read-only) | N/A | 📄 |
| **Python Notebook (%%tsql magic)** | `%%tsql -artifact LH -type Lakehouse` | Yes | No (read-only) | N/A | 📄 |
| **Warehouse** | Three-part naming | Yes | No (read-only) | Yes | ✅ Tested |
| **Other Lakehouse SQL endpoint** | Three-part naming (click +Warehouse in explorer) | Yes | No (read-only) | Yes | ✅ Tested |
| **Mirrored DB SQL endpoint** | Three-part naming | Yes | No (read-only) | Yes | ✅ Tested |
| **KQL DB** | Shortcut into KQL DB → `external_table()` | Yes | No | Yes | 📄 |
| **PySpark Notebook (Spark SQL)** | Native — attach Lakehouse, `spark.sql()` | Yes | Yes (`df.write`, `CREATE TABLE`) | Yes (same WS Lakehouses only) | 📄 |
| **Eventhouse endpoint (Preview)** | KQL or SQL via EH endpoint | Yes | No | 📄 TBD | 📄 Preview |
| **External tools** | SSMS, Power BI, ODBC, JDBC, dbt — SQL connection string + Entra ID | Yes | No (read-only) | No (external) | 📄 |

**Key difference from Warehouse:** Read-only via all SQL paths. Writing requires **PySpark** (separate from the SQL analytics endpoint).

### L3) Mirrored DB — Who Can Connect To It

| Connection | How | Read | Write | Same WS Only? | Confidence |
|---|---|---|---|---|---|
| **Native SQL Analytics Endpoint** | T-SQL in Fabric UI | Yes | No (read-only replica) | N/A | 📄 |
| **Native Visual Query Editor** | Drag-and-drop in UI | Yes | No | N/A | 📄 |
| **Python Notebook (%%tsql magic)** | `%%tsql -artifact MDB -type ...` | Yes | No | N/A | 📄 |
| **Warehouse** | Three-part naming | Yes | No | Yes | 📄 |
| **Lakehouse SQL endpoint** | Three-part naming | Yes | No | Yes | ✅ Tested |
| **Other Mirrored DB SQL endpoint** | Three-part naming | Yes | No | Yes | 📄 |
| **KQL DB** | Shortcut into KQL DB → `external_table()` | Yes | No | Yes | 📄 |
| **PySpark Notebook** | Shortcut into Lakehouse first → then Spark reads it | Yes | No | Yes | 📄 Documented (MS docs: shortcut required) |
| **Eventhouse endpoint (Preview)** | KQL or SQL via EH endpoint | Yes | No | 📄 TBD | 📄 Preview |
| **External tools** | SSMS, Power BI, ODBC, JDBC — SQL connection string + Entra ID | Yes | No (read-only) | No (external) | 📄 |

**Key difference:** Read-only everywhere — it's a CDC replica. PySpark access requires **shortcut into Lakehouse first** (explicitly documented by MS).

### L4) Eventhouse (KQL DB) — Who Can Connect To It

| Connection | How | Read | Write | Same WS Only? | Confidence |
|---|---|---|---|---|---|
| **Native KQL Queryset** | KQL queries in Fabric UI | Yes | Yes (`.ingest`, `.set-or-append`) | N/A | 📄 |
| **Notebook inside KQL DB** | Pre-populated Kusto URI + snippets | Yes | Yes (write snippets) | N/A | 📄 |
| **PySpark Notebook (Kusto Spark connector)** | `format("com.microsoft.kusto.spark.synapse.datasource")` with Query URI | Yes | Yes (`data.write...mode("Append").save()`) | No — uses Query URI (cross-WS) | 📄 Documented |
| **PySpark Notebook (%%kql / Kqlmagic)** | `%%kql` magic cells with KQL syntax | Yes | No (query only) | No — uses Query URI | 📄 Documented |
| **Lakehouse SQL endpoint** | OneLake avail ON → shortcut into LH → three-part naming | Yes | No | Yes (shortcut + three-part naming) | ✅ Tested (bikestream) |
| **Warehouse** | OneLake avail ON → shortcut into LH → three-part naming | Yes | No | Yes (shortcut + three-part naming) | 📄 |
| **Eventhouse endpoint (Preview)** | KQL or SQL via EH endpoint | Yes | No | 📄 TBD | 📄 Preview |
| **External tools** | Kusto connection string, Power BI, Azure Data Explorer UI | Yes | Yes (via ingestion) | No (external) | 📄 |

**Key differences:** No SQL endpoint → T-SQL three-part naming can't reach it directly. Kusto Spark connector works **cross-workspace** (uses URI). SQL-based items need the **double hop**: OneLake availability ON → shortcut into Lakehouse → three-part naming.

### PySpark Notebook — What It Can See Natively vs Via Shortcuts

| Target | Native (Spark catalog)? | Needs shortcut into Lakehouse? | Alternative? |
|---|---|---|---|
| **Other Lakehouses (same WS)** | Yes — attach in explorer | No | — |
| **Warehouse (same WS)** | No | Yes | %%tsql magic |
| **Mirrored DB (same WS)** | No | Yes (📄 MS docs: explicitly required) | %%tsql magic |
| **Eventhouse (same WS)** | No | Yes (OneLake avail ON) | Kusto Spark connector (no shortcut needed) |
| **Anything cross-workspace** | No | Yes | Kusto Spark connector for Eventhouse only |

✅ Tested: Spark SQL → Warehouse fails with `REQUIRES_SINGLE_PART_NAMESPACE`

### Cross-Workspace Access Summary

| Method | Works cross-workspace? |
|---|---|
| Three-part naming (T-SQL) | **No** — same workspace only |
| OneLake shortcuts | **Yes** — Lakehouse and KQL DB support shortcuts |
| Pipeline / Dataflow Gen2 | **Yes** — can copy data cross-workspace |
| Kusto Spark connector | **Yes** — uses Query URI (not workspace-bound) |
| %%tsql magic | Not tested cross-workspace |

### Workspace vs Capacity — Key Distinction

| Concern | Boundary |
|---|---|
| Security / access control | **Workspace** |
| Compute isolation / performance | **Capacity** |
| Cost allocation / chargeback | **Capacity** |
| Cross-region shortcuts | Work but have **latency + egress costs + data residency risk** |

Capacity has **zero impact** on data access. Two workspaces on the same capacity are just as isolated as two workspaces on different capacities.

**Legend:** ✅ = Tested this session | 📄 = MS documentation | 📄 Preview = Preview feature

---

## 17. Monitoring Warehouse Queries

| Tool | What It Shows |
|------|-------------|
| **Query Activity tab** | Query runs, long-running queries, frequently-run queries |
| **Query Insights schema** | T-SQL queryable: `queryinsights.exec_requests_history` |
| **Capacity Metrics App** | CU consumption per warehouse |

---

## 18. Common Exam Traps

- `CREATE TABLE` with `PRIMARY KEY` → **ERROR** in Fabric (use ALTER TABLE)
- `IDENTITY(1,1)` column → **NOT SUPPORTED** (use ROW_NUMBER)
- DDM alone as security → **WRONG** (must combine with RLS/CLS)
- OLS with workspace Viewer role → **OVERRIDDEN** (need read-only item permission)
- `ALTER DATABASE SET VORDER = OFF` → **IRREVERSIBLE**
- Lakehouse SQL endpoint → **READ ONLY** (no INSERT/UPDATE/DELETE)
- Cross-database query across workspaces → **NOT SUPPORTED** (same workspace only)
- Table clone across workspaces → **NOT SUPPORTED**
- Cloned tables → **inherit RLS and DDM** from original
- COPY INTO from S3 or Lakehouse files → **NOT SUPPORTED** (Azure Blob Storage and ADLS Gen2 only)
- MERGE syntax → `MERGE` not `MERGE INTO` (T-SQL); `INSERT` not `INSERT INTO` inside MERGE
- T-SQL `UPDATE SET *` / `INSERT *` → **NOT SUPPORTED** (must list columns explicitly — wildcards are Spark SQL only)
- `SELECT INTO` on existing table → **FAILS** (table must not exist)
- Time travel → **read only** (can't directly INSERT from a time-travel query). Use **CLONE AT** to materialize, then INSERT back
- DDM partial mask `partial(prefix, pad, suffix)` → count suffix chars from the **END** of the string carefully
- Spark SQL → Warehouse → **FAILS** (`REQUIRES_SINGLE_PART_NAMESPACE`). Use `%%tsql` magic instead
- PySpark only natively sees **Lakehouses** — Warehouse/Mirrored DB/Eventhouse need shortcuts or `%%tsql`
- OneLake security (Preview) now supports **RLS + CLS in PySpark** — but T-SQL RLS/CLS does NOT apply to Spark
- Shortcuts can only be created inside **Lakehouse** or **KQL Database** — NOT Warehouse or Mirrored DB
- V-Order: Warehouse = ON by default (irreversible OFF). Lakehouse new workspaces = **OFF by default** (reversible)
- V-Order is a **file-level** optimization (not engine or storage level)
- Time travel: Warehouse = 30 days fixed. Lakehouse SQL endpoint = **NOT SUPPORTED**. Lakehouse PySpark = via Delta versioning
- Table cloning is built on top of time travel — if time travel expired, clone AT timestamp **fails**
- Clones are safe from normal DML (DELETE/TRUNCATE/DROP) but NOT safe from VACUUM
- Fabric auto-manages partitioning and statistics — no manual index or partition creation in Warehouse
- `CONVERT(type, value, style)` — style 126 = ISO 8601 format for datetime. `CAST` has no style parameter
- Schemas (dbo, staging, security, silver) are **parallel namespaces**, not nested folders
- `WITH SCHEMABINDING` on RLS functions → **mandatory** (security policy engine requires it)
- Security policy `STATE = ON` → active filtering. `STATE = OFF` → policy exists but disabled
- OLS/CLS are invisible permissions (check via `sys.database_permissions`), not visible objects in the UI
- UNION requires **same column count**. INSERT INTO does **not** — you specify which columns to fill
- LEFT JOIN in dimensional modeling → fact table on the **left** (keep all fact rows)

---

## 19. Session 5 Discussion Topics (Not in Original Guide)

### Cross-Access Architecture
- Three-part naming works for **reading** across all SQL endpoints in same workspace
- Shortcut is needed for **cross-workspace** access or **PySpark → non-Lakehouse** items
- Warehouse does NOT support shortcuts — use three-part naming or COPY INTO
- Capacity boundary has **zero impact** on security/access — only affects compute billing and performance isolation
- Cross-region shortcuts work but have **latency + egress costs + data residency risk**

### Mirroring
- All mirrored DBs (SQL, Snowflake, Oracle, Unity Catalog) land as **Delta Parquet** in OneLake
- All mirrored DBs get their own **SQL analytics endpoint** automatically
- Mirrored data is **read-only** in Fabric — can't write back to source
- PySpark access to mirrored DB requires **shortcut into Lakehouse** (📄 MS docs)
- Unity Catalog mirroring is **metadata-based** (shortcuts under the hood, not data copy)

### OneLake Security Model (Preview)
- Now supports **table-level + RLS + CLS** at the storage layer
- **Enforced in Spark notebooks** — query is blocked if user can't see all rows/columns via direct file access
- Supported engines: Lakehouse, Spark notebooks, DirectLake OneLake mode (Preview)
- NOT yet supported: Eventhouse, Warehouse external tables

### Incremental Load Pattern (T-SQL)
- MERGE rolling out in Fabric T-SQL — use UPDATE + INSERT workaround until available
- Composite keys: match on **full composite key** (e.g., CustomerID + Timestamp), not just one column
- MERGE syntax differences: T-SQL = `MERGE` (no INTO), Spark SQL = `MERGE INTO`

### TRUNCATE vs DROP
- TRUNCATE = empties table, **keeps structure + permissions + security**
- DROP = deletes everything (structure gone, must recreate)
- Pipeline pattern: TRUNCATE + INSERT INTO (not DROP + CREATE + INSERT)

### Stored Procedures & Pipeline Execution
- Script Activity → runs any T-SQL inline
- Stored Procedure Activity → calls a named stored procedure with parameters
- Security (GRANT, RLS, DDM) persists as **database metadata** — set once, survives restarts

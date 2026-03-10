# T-SQL & Fabric Data Warehouse — DP-700 Exam Revision Guide

## What You Need to Know
The exam expects you to **read, write, and debug** T-SQL for the Fabric Data Warehouse.
You need solid fundamentals (SELECT, WHERE, GROUP BY, JOINs, INSERT, UPDATE, DELETE)
PLUS Fabric-specific patterns: table creation methods, primary keys, surrogate keys,
SCD implementation, granular security, and dynamic data masking.

---

## A. Table Creation & Ingestion Methods

### Five Ways to Create / Populate Tables

| Method | What It Does | Syntax |
|--------|-------------|--------|
| **CREATE TABLE** | Create empty table structure | `CREATE TABLE dbo.Products (ID int, Name varchar(50))` |
| **COPY INTO** | Fastest ingestion from Azure Blob / ADLS Gen2 (CSV/Parquet) | `COPY INTO dbo.Contacts FROM 'https://...blob.core.windows.net/file.csv' WITH (FILE_TYPE = 'CSV', FIRSTROW = 2)` |
| **INSERT INTO...SELECT** | Insert data from one table to another | `INSERT INTO silver.Contacts SELECT * FROM dbo.Contacts` |
| **SELECT INTO** | Create a NEW table from a query result | `SELECT * INTO silver.Contacts_copy FROM dbo.Contacts` |
| **CTAS** | Create Table As Select — creation + ingestion in one step | `CREATE TABLE silver.Contacts_ctas AS SELECT * FROM dbo.Contacts` |

**All five are full-load methods** — not incremental. For incremental, use MERGE (currently
being added to Fabric T-SQL, already available in Spark).

**INSERT INTO...SELECT cross-database note:**
- Can read from a **Lakehouse SQL endpoint** in the same workspace (three-part naming)
- Cannot reference tables from a **different workspace** (no four-part naming or linked servers)
- Cannot INSERT INTO a Lakehouse — its SQL endpoint is **read-only**

### COPY INTO — Key Details
- Works from **Azure Blob Storage** and **ADLS Gen2** (not Lakehouse files, not S3/GCS)
- One of the **fastest** methods for loading large files
- Supports CSV and Parquet file formats
- Recently added `DATE_FORMAT` property for date columns
- Supports **trusted workspace access** (protected storage accounts)

```sql
COPY INTO dbo.Contacts
FROM 'https://myaccount.blob.core.windows.net/data/contacts.csv'
WITH (
    FILE_TYPE = 'CSV',
    FIRSTROW = 2          -- skip header row
)
```

---

## B. Primary Key Constraints

### Fabric-Specific Rules (Different from SQL Server!)

1. **Cannot** specify primary key during `CREATE TABLE` — must use `ALTER TABLE`
2. Always **non-clustered**
3. Always **not enforced** — duplicate values ARE ALLOWED

```sql
-- Step 1: Create the table (no PK here)
CREATE TABLE dbo.Products (
    ProductID int,
    ProductName varchar(100),
    Price decimal(10,2)
)

-- Step 2: Add PK constraint separately
ALTER TABLE dbo.Products
ADD CONSTRAINT PK_Products
PRIMARY KEY NONCLUSTERED (ProductID) NOT ENFORCED
```

### Why "Not Enforced"?
- This is an **OLAP** (analytics) environment, not OLTP
- The constraint helps with **query optimization** and **documentation**
- It does NOT prevent duplicate inserts — you must handle uniqueness yourself
- You can verify with: `SELECT * FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS`

### Identity Columns
**Not supported** in Fabric Data Warehouse. Use surrogate key workaround instead.

---

## C. Surrogate Key Generation

Since identity columns don't exist in Fabric, use `ROW_NUMBER()`:

```sql
-- Step 1: Find the current maximum surrogate key
DECLARE @max_key int;
SET @max_key = (
    SELECT ISNULL(MAX(ProductSurrogateKey), 0)
    FROM dbo.Products
);

-- Step 2: Insert new rows with generated surrogate keys
INSERT INTO dbo.Products (ProductSurrogateKey, ProductID, ProductName)
SELECT
    @max_key + ROW_NUMBER() OVER (ORDER BY ProductID) AS ProductSurrogateKey,
    ProductID,
    ProductName
FROM staging.UpdatedProducts;
```

### Why Surrogate Keys Matter
- Natural keys from source systems can **change** or have **duplicates** (especially in SCD Type 2)
- Surrogate keys are **generated in your analytics environment**, independent of source
- Essential for reliable **star schema joins** between fact and dimension tables

---

## D. Dimensional Modeling in T-SQL

### The Loading Process
1. **Load dimensions first** → generate surrogate keys
2. **Construct fact table** → join dimensions to weave surrogate keys in
3. **Replace natural keys** with surrogate keys in fact table
4. **Load fact table** into final schema

### Joins — Know the Output Differences

| Join Type | What It Returns | Null Handling |
|-----------|----------------|---------------|
| **INNER JOIN** | Only rows with matches in BOTH tables | No nulls from join |
| **LEFT JOIN** | All rows from left + matches from right | Nulls where right has no match |
| **RIGHT JOIN** | All rows from right + matches from left | Nulls where left has no match |
| **FULL OUTER JOIN** | Everything from both tables | Nulls on both sides where no match |

**Exam focus:** Know the implications on output row count and null handling.
A LEFT JOIN can produce MORE rows than the left table if there are multiple matches on the right.

### Referential Integrity Violations
When a foreign key value doesn't exist in the dimension:
- **INNER JOIN** → row disappears from output
- **LEFT JOIN** → row appears with NULLs for dimension columns
- **FULL OUTER JOIN** → shows orphan rows from both sides

---

## E. Slowly Changing Dimensions (SCD)

### SCD Type 0 — No Changes
- Data never changes after initial load.
- Use for: date dimensions, birth dates, static reference data.

### SCD Type 1 — Overwrite (No History)
```sql
-- Simply overwrite the old value
UPDATE dbo.DimProduct
SET Price = 1099
WHERE ProductID = 1
```
- **Loses history** — can't report on what the price was before.
- Use when: historical values don't matter (e.g., fixing a typo).

### SCD Type 2 — Full History Tracking (Exam Favorite)

Table structure needs extra columns:
```sql
CREATE TABLE dbo.DimCustomer_SCD2 (
    CustomerSurrogateKey int,      -- surrogate key (unique per version)
    CustomerID int,                 -- natural key (same across versions)
    CustomerName varchar(100),
    CustomerAddress varchar(200),
    ValidFrom datetime,
    ValidTo datetime,
    IsCurrent bit                   -- 1 = current, 0 = historical
)
```

Update process (two steps):
```sql
-- Step 1: Close the old record
UPDATE dbo.DimCustomer_SCD2
SET ValidTo = GETDATE(),
    IsCurrent = 0
WHERE CustomerID = 103
  AND IsCurrent = 1

-- Step 2: Insert the new version
INSERT INTO dbo.DimCustomer_SCD2
    (CustomerSurrogateKey, CustomerID, CustomerName, CustomerAddress, ValidFrom, ValidTo, IsCurrent)
VALUES
    (NEXT_KEY, 103, 'Jane Johnson', '123 New Street', GETDATE(), '9999-12-31', 1)
```

### Key SCD Type 2 Rules:
- **ValidTo** of old record = **ValidFrom** of new record (must match)
- **ValidTo = '9999-12-31'** (or NULL) means the record is current
- Same **CustomerID** appears multiple times — that's the whole point
- **Surrogate key** is unique per version — use it for fact table joins
- Enables **historical reporting** and **trend analysis**

### SCD Type 3 — Previous Value Column
```sql
-- Add a previous_price column
UPDATE dbo.DimProduct
SET PreviousPrice = CurrentPrice,
    CurrentPrice = 1099
WHERE ProductID = 1
```
- Tracks **only the last change**, not full history.
- Use when: you only need current vs previous (e.g., price comparison).

### Exam Decision Guide for SCDs

| Scenario | → Choose |
|----------|----------|
| "Never changes" / static reference data | **SCD Type 0** |
| "Only current value matters" / "fix a typo" | **SCD Type 1** |
| "Need full history" / "track changes over time" / "historical reporting" | **SCD Type 2** |
| "Need current AND previous value only" / "compare before vs after" | **SCD Type 3** |

---

## F. Row-Level Security (RLS)

Three-step process:

```sql
-- Step 1: Create a security schema (optional but good practice)
CREATE SCHEMA security

-- Step 2: Create a table-valued function that filters by logged-in user
CREATE FUNCTION security.fn_FilterByUser(@SalesRep nvarchar(100))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS result
    WHERE @SalesRep = USER_NAME()

-- Step 3: Create a security policy that applies the function to a table
CREATE SECURITY POLICY security.SalesPolicy
ADD FILTER PREDICATE security.fn_FilterByUser(SalesRep)
    ON sales.Orders
WITH (STATE = ON)
```

### How It Works
- When any user queries `sales.Orders`, the function runs automatically
- It compares the `SalesRep` column to `USER_NAME()` (the logged-in user)
- Each user only sees their own rows — automatically, transparently

### Where RLS Works
| Endpoint | RLS Supported? |
|----------|---------------|
| Warehouse (T-SQL) | **Yes** |
| Lakehouse SQL endpoint (T-SQL) | **Yes** |
| Lakehouse Spark endpoint (PySpark) | **No** |

---

## G. Object-Level Security (OLS)

Sharing individual tables with users:

```sql
-- Grant access to a specific table via a database role
GRANT SELECT ON sales.Orders TO sales_reps

-- Or grant to an individual user
GRANT SELECT ON sales.Orders TO [user@company.com]
```

### Critical Prerequisite
The user must have **read permission ONLY** on the data warehouse — NO boxes ticked
when sharing at the item level. If they have "Read all data using SQL" permission,
OLS is **overridden** and they see everything.

```
Item-level share: ☐ Read all data using SQL    ← DON'T tick this
                  ☐ Read all OneLake data       ← DON'T tick this
                  ☐ Build reports               ← DON'T tick this
= Read permission only (front door access, no data)
```

Then use `GRANT SELECT` to give access table by table.

---

## H. Column-Level Security (CLS)

Same prerequisite as OLS (read permission only), but specify columns:

```sql
-- Only show customer_id and account_creation_date to sales_reps
GRANT SELECT ON sales.CustomerDetails (customer_id, account_creation_date)
    TO sales_reps
```

Everything else in that table is invisible to members of `sales_reps`.

---

## I. Dynamic Data Masking (DDM)

### Four Mask Types

| Mask | Keyword | Use For | Example Output |
|------|---------|---------|----------------|
| **Default** | `default()` | Any data type (strings, dates, numbers) | `XXXX` or `0` or `1900-01-01` |
| **Email** | `email()` | Email addresses | `jXXX@XXXX.com` |
| **Random** | `random(start, end)` | Numeric columns | Random number in range |
| **Partial** | `partial(prefix, padding, suffix)` | Custom: phone, SSN, etc. | `123-XXXX` |

### Apply During Table Creation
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
ALTER TABLE dbo.Employees
ALTER COLUMN Phone ADD MASKED WITH (FUNCTION = 'partial(4, "XXXX", 0)')
```

### Partial Mask — How prefix/padding/suffix Works
`partial(prefix_count, padding_string, suffix_count)`

| Input | Mask | Output |
|-------|------|--------|
| "John Smith" | `partial(1, "XXXX", 0)` | `JXXXX` |
| "+1-555-1234" | `partial(4, "XXXX", 0)` | `+1-5XXXX` |
| "john@gmail.com" | `partial(2, "XXX", 3)` | `joXXX.com` |

### CRITICAL WARNING
DDM only masks the **display**. The underlying data is NOT encrypted. Users can **infer**
the real data by running WHERE queries:
```sql
-- Attacker can probe: "Is salary between 50000 and 60000?"
SELECT * FROM Employees WHERE Salary BETWEEN 50000 AND 60000
-- Returns rows even though display shows random numbers!
```

**DDM must ALWAYS be combined with RLS/CLS. Never use it alone as a security feature.**

---

## J. Cross-Database Queries

Query tables across warehouses/lakehouses within the **same workspace**:

```sql
-- Three-part naming: [DataStore].[Schema].[Table]
SELECT w.CustomerID, l.OrderAmount
FROM MyWarehouse.dbo.Customers w
JOIN MyLakehouse.dbo.Orders l
    ON w.CustomerID = l.CustomerID
```

### Rules:
- Both must be in the **same workspace**
- Use three-part naming: `[ItemName].[Schema].[Table]`
- Can query Lakehouse SQL endpoint from Warehouse (read-only on Lakehouse side)

---

## K. Time Travel & Table Cloning

### Time Travel (up to 30 days)
```sql
SELECT * FROM dbo.Products
OPTION (FOR TIMESTAMP AS OF '2026-03-01T00:00:00')
```

### Table Cloning (zero-copy)
```sql
-- Clone current state
CREATE TABLE dbo.Products_Clone AS CLONE OF dbo.Products

-- Clone from a point in time (combine with time travel)
CREATE TABLE dbo.Products_Yesterday
AS CLONE OF dbo.Products AT ('2026-03-05T00:00:00')
```

### Key Facts:
- Clones are **zero-copy** (metadata only) — minimal storage cost
- Clones **inherit RLS and DDM** from the original table
- Limited to **same workspace**
- Great for: testing, creating snapshots, safe experimentation

---

## L. V-Ordering (Optimization)

V-order is Microsoft's proprietary write optimization for Delta Parquet files.
Makes reads significantly faster (especially for Direct Lake semantic models).

### Key Facts:
- **Enabled by default** in Fabric Data Warehouse
- ~15% write penalty, but significant read speedup
- Can **disable at warehouse level** (irreversible!):
  ```sql
  ALTER DATABASE CURRENT SET VORDER = OFF
  ```
- Cannot disable per-table — it's all-or-nothing for the warehouse

### When to Disable V-Order:
- **Raw/staging warehouses** that are write-heavy but rarely read directly
- Bronze layer where write speed matters more than read speed
- Keep it ON for gold/analytics warehouses where read speed matters

---

## M. Data Warehouse vs Lakehouse vs Eventhouse

| Feature | Warehouse | Lakehouse | Eventhouse |
|---------|-----------|-----------|------------|
| **Language** | T-SQL (full read-write) | PySpark + SQL endpoint (read-only T-SQL) | KQL |
| **Data types** | Structured (tables only) | Structured + unstructured (files area) | Semi-structured (JSON, logs) |
| **Write from T-SQL** | **Yes** | **No** (SQL endpoint is read-only) | No |
| **Write from PySpark** | **No** | **Yes** | No |
| **Best for** | BI serving, star schema, SQL teams | Data engineering, ML, big data | Real-time, IoT, time-series |
| **Stored procedures** | **Yes** | No | No (functions are read-only) |
| **Views** | **Yes** (`CREATE VIEW`) | No | Materialized Views only |
| **RLS** | Yes (function + policy) | SQL endpoint only | Not when OneLake availability ON |
| **DDM** | Yes | SQL endpoint only | No |
| **Multi-table transactions** | **Yes** | No | No |
| **Time travel** | Yes (30 days) | Yes (via Delta) | No |
| **Table cloning** | Yes (zero-copy) | No | No |
| **Storage format** | Delta Parquet in OneLake | Delta Parquet in OneLake | Native KQL + optional Delta (OneLake avail) |
| **Git/CI-CD** | SQL Project, most changes tracked | Limited — tables not tracked | No |

---

## N. Query Optimization

### Warehouse-Specific Optimizations

| Technique | What It Does |
|-----------|-------------|
| **V-ordering** | Enable on read-heavy warehouses (default ON) |
| **Statistics** | Auto-created; help query planner make good decisions |
| **Query Activity tab** | UI for monitoring: query runs, long-running queries, frequently-run queries |
| **Query Insights schema** | T-SQL queryable views: `queryinsights.exec_requests_history`, `long_running_queries`, `frequently_run_queries` |

### Query Activity Tab (3 Subtabs)
| Tab | Purpose |
|-----|---------|
| **Query Runs** | List of all queries — can cancel long-running ones |
| **Long Running Queries** | Grouped by query text, sorted by median duration |
| **Frequently Run Queries** | Grouped by query text, sorted by run count |

### General T-SQL Best Practices
- Avoid `SELECT *` — specify columns explicitly
- Use appropriate JOINs (INNER is fastest when you don't need unmatched rows)
- Filter early with WHERE (reduce data before joins)
- Use the Query Activity tab and Query Insights schema to find optimization candidates

---

## O. Security Summary — The Hierarchy

```
Workspace Level → Item Level → Object/Column/Row Level
   (broadest)                        (most granular)
```

| Level | How | Who Can Set It |
|-------|-----|---------------|
| **Workspace roles** | Admin, Member, Contributor, Viewer | Workspace admin |
| **Item sharing** | Share individual warehouse/lakehouse | Admin, Member, Contributor |
| **OLS** (table) | `GRANT SELECT ON table TO role` | Must have read-only item permission |
| **CLS** (column) | `GRANT SELECT ON table(col1, col2) TO role` | Must have read-only item permission |
| **RLS** (row) | Filter function + security policy | Must have table access first |
| **DDM** (display) | `MASKED WITH (FUNCTION = '...')` | On top of other security |

### The Principle of Least Privilege
If an exam question says *"ensure the solution follows least privilege"*:
- **Don't** give workspace-level roles
- **Do** share at item level with read-only permission
- **Then** add OLS/CLS/RLS as needed

If user has workspace Viewer role → they can see ALL tables → OLS/CLS is useless.

---

## P. Ranking Functions

Four window functions for assigning ranks/numbers to rows:

```sql
SELECT
    ProductName,
    Category,
    Price,
    ROW_NUMBER() OVER (ORDER BY Price DESC) AS RowNum,
    RANK()       OVER (ORDER BY Price DESC) AS RankVal,
    DENSE_RANK() OVER (ORDER BY Price DESC) AS DenseRankVal,
    NTILE(4)     OVER (ORDER BY Price DESC) AS Quartile
FROM dbo.Products
```

| Function | Ties | Gaps | Use Case |
|----------|------|------|----------|
| **ROW_NUMBER()** | No ties — each row gets a unique number | No gaps | Surrogate keys, pagination, deduplication |
| **RANK()** | Ties get same rank | Gaps after ties (1,2,2,4) | Competition-style ranking |
| **DENSE_RANK()** | Ties get same rank | No gaps (1,2,2,3) | Top-N within groups |
| **NTILE(n)** | Divides rows into n equal groups | N/A | Percentiles, quartiles |

### PARTITION BY — Ranking Within Groups
```sql
-- Rank products within each category
ROW_NUMBER() OVER (PARTITION BY Category ORDER BY Price DESC)
```
- **PARTITION BY** resets the counter for each group
- Without it, ranking is across the entire result set

### Deduplication Pattern (Exam Favorite)
```sql
-- Keep only the latest record per CustomerID
WITH ranked AS (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY ModifiedDate DESC) AS rn
    FROM staging.Customers
)
SELECT * FROM ranked WHERE rn = 1
```

---

## Q. UNION and UNION ALL

| Operator | Duplicates | Performance | Use Case |
|----------|-----------|-------------|----------|
| **UNION** | Removes duplicates | Slower (sorts + deduplicates) | When you need distinct rows |
| **UNION ALL** | Keeps duplicates | Faster (no dedup overhead) | Combining data where dupes are acceptable or impossible |

```sql
-- UNION ALL: combine two sales tables (faster)
SELECT CustomerID, OrderDate, Amount FROM dbo.Sales_2024
UNION ALL
SELECT CustomerID, OrderDate, Amount FROM dbo.Sales_2025

-- UNION: combine and deduplicate
SELECT Region FROM dbo.Warehouse_A
UNION
SELECT Region FROM dbo.Warehouse_B
```

### Rules:
- Both sides must have the **same number of columns**
- Column **data types must be compatible** (by position, not by name)
- Column names come from the **first** SELECT statement
- **Exam tip:** If the question says "minimize compute" or "best performance" → UNION ALL

---

## R. T-SQL Data Types in Fabric Data Warehouse

### Supported Numeric Types
| Type | Range/Precision |
|------|----------------|
| `int` | -2.1B to 2.1B |
| `bigint` | Very large integers |
| `smallint` | -32,768 to 32,767 |
| `tinyint` | 0 to 255 |
| `decimal(p,s)` / `numeric(p,s)` | Fixed precision (e.g., `decimal(10,2)` for money) |
| `float` / `real` | Approximate floating point |
| `bit` | 0 or 1 (boolean) |

### Supported String Types
| Type | Detail |
|------|--------|
| `varchar(n)` / `varchar(max)` | Variable-length (use this in Fabric) |
| `nvarchar(n)` / `nvarchar(max)` | Unicode variable-length |
| `char(n)` | Fixed-length |

### Supported Date/Time Types
| Type | Detail |
|------|--------|
| `date` | Date only |
| `time` | Time only |
| `datetime` | Date + time |
| `datetime2` | Higher precision datetime |

### NOT Supported in Fabric Data Warehouse
- `IDENTITY` columns (use ROW_NUMBER workaround)
- `money` / `smallmoney` (use `decimal` instead)
- `xml`, `geometry`, `geography` (traditional SQL Server types)
- User-defined types

---

## S. Creating Views

Views are **supported in Warehouse only** (not Lakehouse SQL endpoint).

```sql
-- Simple view
CREATE VIEW dbo.vw_ActiveCustomers
AS
SELECT CustomerID, CustomerName, Email
FROM dbo.Customers
WHERE IsActive = 1

-- View joining across data stores (same workspace)
CREATE VIEW dbo.vw_CustomerOrders
AS
SELECT c.CustomerName, o.OrderDate, o.Amount
FROM dbo.Customers c
JOIN MyLakehouse.dbo.Orders o ON c.CustomerID = o.CustomerID
```

### Key Facts:
- Views don't store data — they're saved queries
- Can reference other warehouses/lakehouses via three-part naming (same workspace)
- Views are **tracked in Git/version control** (unlike Lakehouse tables)
- Useful for: abstracting complexity, enforcing security (grant access to view instead of table)
- **Cannot create indexed/materialized views** in Fabric Warehouse

---

## T. Stored Procedures

Stored procedures are **supported in Warehouse only**.

```sql
CREATE PROCEDURE dbo.RefreshSilverCustomers
AS
BEGIN
    TRUNCATE TABLE silver.Customers;

    INSERT INTO silver.Customers (CustomerID, CustomerName, Region)
    SELECT CustomerID, CustomerName, Region
    FROM bronze.Customers
    WHERE IsValid = 1;
END
```

### With Parameters:
```sql
CREATE PROCEDURE dbo.LoadByRegion
    @Region varchar(50)
AS
BEGIN
    INSERT INTO silver.RegionalSales
    SELECT * FROM bronze.Sales
    WHERE Region = @Region;
END
```

### Key Facts:
- Encapsulate reusable T-SQL logic
- Can be called from a **Pipeline** (Stored Procedure activity or Script activity)
- Can be parameterized with input values
- **Tracked in Git/version control**
- No output parameters or return values in Fabric (simplified vs SQL Server)

---

## U. Running Warehouse Queries from a Pipeline

Two main pipeline activities for executing T-SQL against a Warehouse:

### 1. Script Activity
```
Pipeline → Script Activity → executes T-SQL statement(s) against a Warehouse
```
- Can run any T-SQL: SELECT, INSERT, UPDATE, DELETE, DDL, etc.
- Can return result sets (useful for metadata-driven pipelines)
- Supports inline T-SQL or parameterized queries

### 2. Stored Procedure Activity
```
Pipeline → Stored Procedure Activity → calls a stored procedure in a Warehouse
```
- Calls an existing stored procedure by name
- Can pass parameters from pipeline variables/expressions
- Cleaner than Script Activity for repeated logic

### Common Patterns:

| Pattern | How |
|---------|-----|
| **Scheduled full refresh** | Pipeline (schedule) → Stored Proc (TRUNCATE + INSERT) |
| **Metadata-driven load** | Lookup Activity → ForEach → Script Activity (dynamic SQL) |
| **Post-load semantic model refresh** | Stored Proc → (on success) → Semantic Model Refresh Activity |
| **Logging from pipeline** | Script Activity → INSERT INTO logging table |
| **SCD Type 2 update** | Stored Proc (UPDATE old + INSERT new) |

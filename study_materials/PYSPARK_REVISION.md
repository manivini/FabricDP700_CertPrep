# PySpark & Spark SQL — DP-700 Exam Revision Guide

## What You Need to Know
The exam tests your ability to **recognize and complete** PySpark code patterns.
You do NOT need general Python skills (functions, classes, numpy, pandas, loops).

---

## A. Notebook Fundamentals

### What is a Fabric Notebook?
A document where you can run code. Each "cell" is an independent block — you write code,
hit run, see output below. Like a Word doc but for code. You don't need to build or compile
anything — just run cells one by one.

### Languages in Fabric Notebooks
In one notebook, different cells can use different languages:
- **PySpark** (default) — Python + Spark engine
- **Spark SQL** — SQL syntax on Spark engine. Switch with `%%sql`
- **Python** (pure, preview) — no Spark, just Python
- **T-SQL** (preview) — for querying Warehouse/SQL endpoint

**When would you mix languages?** Example:
- Cell 1 (PySpark): Read a CSV file and clean the data
- Cell 2 (Spark SQL): `%%sql` — Quick `SELECT COUNT(*) FROM my_table` to verify row count
- Cell 3 (PySpark): Write cleaned data to a Delta table

You don't switch notebooks — you just put `%%sql` at the top of a cell to switch that one cell.

### Parameter Cells — Making Notebooks Reusable

**The problem:** You build a notebook for January sales. Now you want to reuse it for
February, March, etc. Hard-coding "January" everywhere is bad.

**The solution:** Create a parameter cell at the top:
```python
# ← This cell has "Parameter cell" toggled ON in the toolbar
month = "January"
year = "2026"
file_path = "Files/sales_january.csv"
```

The rest of your notebook uses these variables. When you want to run it for February,
you don't edit the notebook. Instead you OVERRIDE the defaults:

**From a Data Pipeline:** Drag a "Notebook" activity into your pipeline, point it at this
notebook, and pass `month = "February"`, `file_path = "Files/sales_february.csv"`.
The pipeline overrides the defaults automatically.

**From another notebook:**
```python
notebookutils.notebook.run("SalesProcessor", arguments={
    "month": "February",
    "file_path": "Files/sales_february.csv"
})
```

**How it works internally:** When overrides are passed, Fabric injects a NEW cell right
AFTER the parameter cell containing the override values. This new cell runs second, so
its values replace the defaults.

### notebookutils — Your Utility Toolbox

A utility toolbox pre-installed in every Fabric notebook. No pip install needed.
Think of it as 4 toolboxes in one:

#### Toolbox 1: File System (`notebookutils.fs`)
Move files around in your Lakehouse, like a file manager:
```python
# "What files do I have?"
notebookutils.fs.ls("Files/")

# "Move processed file to archive so I don't process it again"
notebookutils.fs.mv("Files/raw_data.csv", "Files/archive/raw_data.csv")

# "Delete a temp file"
notebookutils.fs.rm("Files/temp.csv")

# "Create a new folder"
notebookutils.fs.mkdirs("Files/output/2026")
```
**Real use case:** After ETL runs, move processed files to archive folder to avoid
re-processing them on the next run.

#### Toolbox 2: Notebook Orchestration (`notebookutils.notebook`)
Call other notebooks from your current notebook:
```python
# Run ONE notebook and WAIT for it to finish (SEQUENTIAL)
notebookutils.notebook.run("CleanData", timeout=600, arguments={"source": "sales"})
# Your code PAUSES here until CleanData finishes. Then continues to next line.

# Run MULTIPLE notebooks at the SAME TIME (PARALLEL)
notebookutils.notebook.runMultiple(["CleanSales", "CleanProducts", "CleanCustomers"])
# All 3 start simultaneously. Much faster than running one by one.
```
**Real use case:** You have a master notebook that orchestrates your whole ETL. Instead
of one giant notebook, you split into smaller notebooks and call them.

**KEY EXAM DISTINCTION:**
- `run()` = **SEQUENTIAL** — runs one, waits, then your code continues
- `runMultiple()` = **PARALLEL** — runs all at once, waits for all to finish

**Note from exam feedback:** In the past, multiple notebook runs would spin up separate
Spark sessions (costly). Now pipelines support a "session tag" so all notebook runs
in one pipeline share the same Spark session.

#### Toolbox 3: Credentials (`notebookutils.credentials`)
Securely get secrets from Azure Key Vault without hardcoding passwords:
```python
# Get a database password from Key Vault
db_password = notebookutils.credentials.getSecret(
    "https://mykeyvault.vault.azure.net/",  # Key Vault URL
    "sql-database-password"                  # secret name
)
```
**Real use case:** Connect to an external database from your notebook without writing
the password in plain text (security risk + fails audit).

#### Toolbox 4: Lakehouse (`notebookutils.lakehouse`)
Interact with Lakehouse metadata (less commonly tested):
```python
notebookutils.lakehouse.list()   # list all lakehouses attached to notebook
```

### Section A Summary — What to Remember for the Exam

| Concept | Key Thing to Know |
|---------|------------------|
| **Languages** | PySpark, Spark SQL (`%%sql`), Python, T-SQL — switch per cell |
| **Parameter cells** | Defaults that get overridden by pipelines or `notebook.run()` |
| **Override injection** | New cell injected AFTER parameter cell with override values |
| **`notebookutils.fs`** | Move, delete, list files in Lakehouse |
| **`notebookutils.notebook.run()`** | Run one notebook, **WAIT** for it (sequential) |
| **`notebookutils.notebook.runMultiple()`** | Run many notebooks **at once** (parallel) |
| **`notebookutils.credentials.getSecret()`** | Get secrets from Azure Key Vault |
| **Session tags** | Pipeline option so multiple notebook runs share one Spark session |

---

## B. Reading Data

```python
# CSV
df = spark.read.format("csv") \
    .option("header", True) \
    .option("inferSchema", True) \
    .load("Files/sales.csv")

# CSV with custom delimiter
df = spark.read.format("csv") \
    .option("header", True) \
    .option("delimiter", "|") \
    .load("Files/sales.txt")

# Parquet
df = spark.read.format("parquet").load("Files/sales.parquet")

# JSON
df = spark.read.format("json").load("Files/sales.json")

# Delta table (by path)
df = spark.read.format("delta").load("Tables/Sales")

# Delta table (by name — simplest)
df = spark.table("SalesLakehouse.Sales")
```

### Key CSV Options
| Option | Purpose |
|--------|---------|
| `header` | True = first row is column names |
| `inferSchema` | True = auto-detect types (otherwise all strings) |
| `delimiter` | Change separator (default is comma) |

---

## C. Writing Data

```python
# FULL LOAD — overwrite
df.write.format("delta").mode("overwrite").saveAsTable("GoldSales")   # managed, by NAME
df.write.format("delta").mode("overwrite").save("Tables/GoldSales")   # flexible, by PATH

# APPEND — add rows
df.write.format("delta").mode("append").saveAsTable("GoldSales")
```

### saveAsTable vs save
| Method | Input | Result |
|--------|-------|--------|
| `saveAsTable("name")` | Table NAME only | Managed table in Tables area, registered in Spark catalog |
| `save("path")` | Full PATH | Can write anywhere — Tables or Files area (unmanaged) |

### Write Modes
| Mode | Behavior |
|------|----------|
| `overwrite` | Drop existing data, write new |
| `append` | Add rows to existing table |
| `ignore` | Do nothing if table exists |
| `error` (default) | Throw error if table exists |

---

## D. Transformations

Transformations are operations you do on a DataFrame to clean, reshape, or enrich data.
Think of a DataFrame as a spreadsheet in memory — transformations are like applying
formulas, filtering rows, adding columns, etc.

**Important:** Transformations are LAZY in Spark. Nothing actually executes until you
trigger an action (like `.show()`, `.count()`, or `.write`). Spark builds up a plan
and then executes it efficiently all at once.

### Select & Filter
**Select** = choose which COLUMNS you want (like choosing columns in Excel).
**Filter** = choose which ROWS you want (like applying a filter in Excel).

```python
# Select specific columns (ignore the rest)
df.select("Name", "City", "Amount")

# Filter rows — two ways to write, same result:
df.filter("Amount > 100")          # SQL-style string (easier to read)
df.filter(df.Amount > 100)         # Python-style expression

# .where() is just an ALIAS for .filter() — same thing, different name
df.where("City = 'London'")
```

**Exam tip:** If you see `.where()` or `.filter()` in an answer, both are correct.

### Add / Transform / Drop / Rename Columns
**withColumn** = add a new column OR transform an existing one.
The first argument is the column name, the second is the value/expression.

```python
# You need to import these helper functions first:
from pyspark.sql.functions import col, upper, concat, lit, current_timestamp

# TRANSFORM existing column: make Name uppercase
df.withColumn("UpperName", upper(col("Name")))

# COMBINE two columns: First + " " + Last → FullName
# lit(" ") means a literal space character
df.withColumn("FullName", concat(col("First"), lit(" "), col("Last")))

# ADD a new column with the current timestamp (useful for audit trails)
df.withColumn("LoadDate", current_timestamp())

# REMOVE a column you don't need
df.drop("TempColumn")

# RENAME a column
df.withColumnRenamed("old_name", "new_name")
```

**What is `col()`?** It's how you reference a column by name in PySpark expressions.
You use it inside functions like `upper()`, `concat()`, etc.

**What is `lit()`?** It creates a "literal" constant value. If you want to add a fixed
string like a space or a hardcoded number, wrap it in `lit()`.

### Group By & Aggregate
Same concept as SQL GROUP BY — group rows by a column, then calculate aggregates.

```python
# Import the aggregate functions:
from pyspark.sql.functions import count, sum, avg, min, max

# For each City, calculate count, total, and average of Amount
df.groupBy("City").agg(
    count("*").alias("TotalOrders"),      # count all rows per city
    sum("Amount").alias("TotalAmount"),    # sum of Amount per city
    avg("Amount").alias("AvgAmount")       # average Amount per city
)
```

**What is `.alias()`?** It renames the output column. Without it, you'd get ugly names
like `sum(Amount)` as the column header.

### Joins
Combine two DataFrames based on a shared column — same concept as SQL JOIN.

```python
# Join orders with customers on CustomerID, keep only matching rows
result = orders_df.join(customers_df, "CustomerID", "inner")

# If column names differ between tables:
result = orders_df.join(customers_df, orders_df.CustID == customers_df.CustomerID, "left")
```

**Join types you should know:**
| Type | What it returns |
|------|----------------|
| `"inner"` | Only rows that match in BOTH tables |
| `"left"` | All rows from left + matching from right (NULLs where no match) |
| `"right"` | All rows from right + matching from left |
| `"full"` | All rows from both (NULLs where no match on either side) |
| `"cross"` | Every combination of rows (rarely used, can be huge) |
| `"semi"` | Rows from left that HAVE a match in right (no right columns added) |
| `"anti"` | Rows from left that have NO match in right (useful for finding deletes) |

**Exam tip:** `"anti"` join is useful for finding rows that exist in your target but
not in the source — i.e., detecting deleted records.

### Handle Duplicates
```python
# Remove exact duplicate rows (all columns must match)
df.dropDuplicates()

# Remove duplicates based on specific column(s) — keeps first occurrence
df.dropDuplicates(["CustomerID"])
```

**When would you use this?** After merging data from multiple sources, you might get
duplicate customer records. `dropDuplicates(["CustomerID"])` keeps one row per customer.

### Handle Nulls
Null values = missing data. Two strategies:

```python
# STRATEGY 1: Replace nulls with default values
df.fillna({"Price": 0, "Name": "Unknown"})
# Price nulls become 0, Name nulls become "Unknown"

# STRATEGY 2: Drop rows that have nulls
df.dropna()                            # drop if ANY column is null
df.dropna(subset=["CustomerID"])        # drop only if CustomerID is null
```

**Exam tip:** The exam tests "Handle duplicate, missing, and late-arriving data" as a
specific subtopic. Know `dropDuplicates`, `fillna`, `dropna`.

### Sort
```python
df.orderBy("Amount")                       # ascending (default in PySpark)
df.orderBy(col("Amount").desc())           # descending
df.orderBy("City", col("Amount").desc())   # sort by City ASC, then Amount DESC
```

**Note:** Default sort order in PySpark is ASCENDING (opposite of KQL where default is
DESCENDING — good to remember for the exam).

---

## E. MERGE (Incremental Load)

MERGE = the "upsert" operation. It compares two datasets on a key and:
- If a row EXISTS in both → **UPDATE** the target with new values
- If a row is NEW (only in source) → **INSERT** it into the target
- Optionally: if a row is MISSING from source → **DELETE** from target

**Real-world example:** You have a Customers table with 1M rows. An overnight process
brings 500 updated rows. Instead of reloading 1M rows, MERGE updates just those 500
and inserts any brand new customers.

There are two ways to write a MERGE in Fabric. The exam can test either one.

### Approach 1: Spark SQL
If you're comfortable with SQL, this will feel natural. It looks almost like T-SQL MERGE.

**Step 1:** Make your updates DataFrame available as a "virtual table" (temp view):
```python
updates_df.createOrReplaceTempView("Updates")
```
This doesn't copy data — it just registers the DataFrame with a name so Spark SQL can
reference it.

**Step 2:** Run the MERGE:
```python
spark.sql("""
    MERGE INTO Customers AS t
    USING Updates AS s
    ON t.CustomerID = s.CustomerID
    WHEN MATCHED THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *
""")
```

**Line by line:**
- `MERGE INTO Customers AS t` — target table, aliased as "t"
- `USING Updates AS s` — source (our temp view), aliased as "s"
- `ON t.CustomerID = s.CustomerID` — the join/match condition
- `WHEN MATCHED THEN UPDATE SET *` — if key exists in both, update ALL columns
- `WHEN NOT MATCHED THEN INSERT *` — if key only in source, insert the whole row

### Approach 2: Delta Table API (Python)
Same result, written in Python method calls instead of SQL.

**Step 1:** Get the target table as a DeltaTable object:
```python
from delta.tables import DeltaTable

# By table name (if it's a managed table in the Tables area):
target = DeltaTable.forName(spark, "Customers")

# OR by path (if you know the file path):
# target = DeltaTable.forPath(spark, "Tables/Customers")
```

**Step 2:** Run the MERGE:
```python
target.alias("t").merge(
    updates_df.alias("s"),             # source DataFrame
    "t.CustomerID = s.CustomerID"       # match condition
).whenMatchedUpdateAll() \
 .whenNotMatchedInsertAll() \
 .execute()                             # DON'T FORGET .execute()!
```

**Common mistake:** Forgetting `.execute()` at the end. Without it, nothing happens.

### Selective Update (update only specific columns)
Sometimes you don't want `UPDATE SET *` (all columns). You want to update only Name and
City, and set a ModifiedDate:
```python
.whenMatchedUpdate(set={
    "Name": "s.Name",
    "City": "s.City",
    "ModifiedDate": "current_timestamp()"
})
```

### CRITICAL: DeltaTable vs DataFrame

This is the **#1 PySpark exam trap.** Know this table cold:

| How you get it | Object Type | Can you MERGE? |
|---|---|---|
| `DeltaTable.forName(spark, "table")` | **DeltaTable** | **YES** |
| `DeltaTable.forPath(spark, "path")` | **DeltaTable** | **YES** |
| `spark.read.format("delta").load(...)` | DataFrame | **NO** — read-only object |
| `spark.table("name")` | DataFrame | **NO** — read-only object |

**The rule is simple:**
- Need to **MERGE** (upsert)? → Start with `DeltaTable.forName()` or `DeltaTable.forPath()`
- Need to **read, transform, or write**? → Start with `spark.read` or `spark.table()`

**Why can't a DataFrame merge?** A DataFrame is just data in memory — it doesn't know
where the Delta table's transaction log is. DeltaTable objects understand the Delta
protocol and can modify the table safely.

---

## F. Table Creation

There are 4 ways to create a Delta table. The exam might show any of these — just
recognize them. Method 4 is by far the most common in practice.

### Method 1: Spark SQL (familiar if you know SQL)
```python
spark.sql("CREATE TABLE IF NOT EXISTS MyTable (ID INT, Name STRING) USING DELTA")
```
- `USING DELTA` tells Spark to create a Delta format table (not Parquet or CSV)
- `IF NOT EXISTS` prevents errors if the table already exists

### Method 2: Delta Table Builder (Python API)
```python
from delta.tables import DeltaTable
DeltaTable.createIfNotExists(spark) \
    .tableName("MyTable") \
    .addColumn("ID", "INT") \
    .addColumn("Name", "STRING") \
    .execute()
```
- Same result as Method 1, but written in Python
- `createIfNotExists` = won't error if table exists
- `createOrReplace` = DROP + re-CREATE if it exists

### Method 3: Schema with StructType (when you need precise type control)
```python
from pyspark.sql.types import StructType, StructField, IntegerType, StringType
schema = StructType([
    StructField("ID", IntegerType()),
    StructField("Name", StringType())
])
DeltaTable.createOrReplace(spark).tableName("MyTable").addColumns(schema).execute()
```
- `StructType` = defines the schema (list of columns)
- `StructField` = one column: name, type
- Common types: `IntegerType()`, `StringType()`, `DoubleType()`, `BooleanType()`,
  `TimestampType()`, `DateType()`, `LongType()`
- The exam may show a schema definition and ask you to identify the missing type

### Method 4: Write a DataFrame directly (most practical & most common)
```python
df.write.format("delta").saveAsTable("MyTable")
```
- The simplest way — Spark infers the schema from the DataFrame
- Creates the table AND loads data in one step
- This is what you'll use 90% of the time in real projects

### Which method to use when?
| Situation | Best Method |
|-----------|-------------|
| Create empty table with specific schema | Method 1 or 2 |
| Need precise data types | Method 3 |
| Already have data in a DataFrame | Method 4 |
| Exam asks about `StructType` / `StructField` | Method 3 |

---

## G. Structured Streaming

Structured Streaming = processing data that arrives continuously (not in batches).
Think of it as a conveyor belt of data — items keep arriving and you process each one.

**How it works in Spark:** Spark treats the stream as an "unbounded table" that keeps
growing. New data = new rows appended. Your code looks almost identical to batch code,
just with `readStream` instead of `read` and `writeStream` instead of `write`.

### Read a Stream

**From Azure Event Hub** (most common streaming source):
```python
# ehConf is a dictionary with your Event Hub connection string and settings
stream_df = spark.readStream \
    .format("eventhubs") \
    .options(**ehConf) \
    .load()
```

**From a Delta table** (auto-detect new rows added by another process):
```python
stream_df = spark.readStream.format("delta").load("Tables/IncomingData")
```
This is useful when another pipeline drops files into a lakehouse table, and you want
a notebook to automatically process each new batch as it arrives.

### Write a Stream
```python
stream_df.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "Files/checkpoints/mystream") \
    .start("Tables/ProcessedData")
```

**Line by line:**
- `.format("delta")` — write output as a Delta table
- `.outputMode("append")` — only write NEW rows (see table below)
- `.option("checkpointLocation", ...)` — WHERE to save progress (mandatory!)
- `.start("Tables/ProcessedData")` — WHERE to write the output table

### Output Modes — When to Use Each
| Mode | What it does | Use when |
|------|-------------|----------|
| `append` | Writes only NEW rows to output | Landing raw data, no aggregations |
| `complete` | Rewrites ENTIRE result every time | You're doing groupBy/aggregations and need full result |
| `update` | Writes only CHANGED rows | Aggregations, but you only want the delta |

**Exam scenario:** "Stream sensor data into a lakehouse without aggregation" → `append`.
"Stream aggregated counts by sensor type" → `complete` or `update`.

### checkpointLocation — Why It's Mandatory
The checkpoint tracks WHICH data has been processed. Without it:
- If the stream crashes and restarts, it would re-process ALL data from the beginning
- With checkpoint, it resumes exactly where it left off

**Analogy:** It's like a bookmark in a book. If you lose your bookmark, you have to start
from page 1. The checkpoint IS your bookmark.

### Key Syntax Differences: Batch vs Streaming
| Batch (what you know) | Streaming (new) |
|----------------------|------------------|
| `spark.read` | `spark.readStream` |
| `df.write` | `df.writeStream` |
| `.save()` or `.saveAsTable()` | `.start()` |
| No checkpoint needed | `checkpointLocation` is **MANDATORY** |
| Runs once, finishes | Runs continuously until stopped |

**Exam tip:** If you see `spark.read` with streaming data, that's WRONG. It must be
`spark.readStream`. Similarly, `df.write` for streams is WRONG — must be `df.writeStream`.

---

## H. Quick Reference Card

```
READ:     spark.read.format("csv/delta/parquet").load("path")  → DataFrame
          spark.table("name")                                   → DataFrame

WRITE:    df.write.mode("overwrite").saveAsTable("name")       → managed table
          df.write.mode("overwrite").save("path")               → any location

MERGE:    DeltaTable.forName(spark, "name").alias("t").merge(...)
          NEVER: spark.read.load("...").merge(...)              → WRONG!

STREAM:   spark.readStream.format(...).load(...)                → streaming DF
          df.writeStream.option("checkpointLocation",...).start(...)

UTILS:    notebookutils.notebook.run("NB", args={...})          → sequential
          notebookutils.notebook.runMultiple(["NB1","NB2"])     → parallel
          notebookutils.credentials.getSecret(vault, secret)
          notebookutils.fs.mv / rm / ls / mkdirs
```

---

## I. Common Exam Question Patterns

**Fill in the blank:**
```python
df = spark.read.format("____").option("header", True).load("Files/data.csv")
# Answer: csv

target = DeltaTable.____(spark, "Customers")
# Answer: forName

df.write.format("delta").mode("overwrite").____(  "Sales")
# Answer: saveAsTable (if given a name) or save (if given a path)

stream_df.writeStream.format("delta").outputMode("____").start(...)
# Answer: append (for simple landing), complete (for aggregations)
```

**Scenario-based:**
- "Need to land raw CSV into managed Delta table" → `spark.read.format("csv")...` then `df.write.saveAsTable()`
- "Need to incrementally merge updates" → `DeltaTable.forName()` + `.merge()...execute()`
- "Need to run 3 notebooks in parallel" → `notebookutils.notebook.runMultiple()`
- "Need to stream from Event Hub into lakehouse" → `spark.readStream` + `df.writeStream` with `checkpointLocation`

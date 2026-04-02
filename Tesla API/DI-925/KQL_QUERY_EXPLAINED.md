# KQL Query Documentation - Complete Beginner's Guide

## 📚 Table of Contents
1. [What is KQL?](#what-is-kql)
2. [Query Overview](#query-overview)
3. [Step-by-Step Explanation](#step-by-step-explanation)
4. [KQL Operators Explained](#kql-operators-explained)
5. [Example Output](#example-output)

---

## What is KQL?

**KQL (Kusto Query Language)** is a query language used in:
- Azure Data Explorer
- Microsoft Fabric Eventhouse
- Azure Monitor / Log Analytics

Think of it like SQL, but designed for **big data** and **time-series analysis**.

---

## Query Overview

Our query does this:
1. ✅ Filter battery data for 595 IL sites
2. ✅ Filter data for March 2025 - February 2026 (12 months)
3. ✅ Calculate hourly averages for battery metrics
4. ✅ Group by: Month, Year, Hour, Weekday/Weekend, Site ID
5. ✅ Sort results for easy analysis

**Input**: Millions of raw battery telemetry records  
**Output**: ~161,000 aggregated hourly records

---

## Step-by-Step Explanation

### **Step 1: Define Variables**

```kql
let startTime = datetime("2025-03-01 00:00:00");
let endTime = datetime("2026-02-28 23:59:59");
```

**What it does:**
- `let` = Define a variable (like `const` in JavaScript or `=` in Python)
- `datetime()` = Convert string to datetime type
- We store the time range in variables so we can reuse them

**Why?**
- Makes the query easier to read
- Easy to change dates in one place
- No need to type the same date multiple times

---

### **Step 2: Define Site List**

```kql
let ilSites = dynamic([
    "400045928", "400048175", "400044061", ...
]);
```

**What it does:**
- `dynamic()` = Create an array/list (like `[]` in Python or JavaScript)
- We store all 595 site IDs in this array

**Why use dynamic array instead of a table?**
- ✅ We don't have write access to production workspace (can't create tables)
- ✅ Faster - array is stored in memory
- ✅ Self-contained - query has everything it needs

**Alternative (if we had write access):**
```kql
// We could create a table instead:
.create table ILSites (siteId: string)
// But we CAN'T do this in production (read-only)
```

---

### **Step 3: Start the Query**

```kql
silverCommDataSite
```

**What it does:**
- This is the **table name** we're querying
- Like `FROM silverCommDataSite` in SQL
- Contains all battery telemetry data

**Table structure:**
- `sourceTimestamp` - When the data was recorded
- `siteId` - AR Site ID
- `oem` - Battery manufacturer (Tesla, Enphase, etc.)
- `assetId` - OEM's internal site ID
- `battery_200_IncWhExp` - Battery discharge (Wh)
- `battery_200_IncWhImp` - Battery charge (Wh)
- `battery_713_SoC` - State of Charge (%)
- `grid_200_IncWhExp` - Grid export (Wh)
- `grid_200_IncWhImp` - Grid import (Wh)
- `pv_200_IncWhExp` - Solar production (Wh)

---

### **Step 4: Filter by Time Range**

```kql
| where sourceTimestamp between (startTime .. endTime)
```

**What it does:**
- `|` = Pipe operator (like `|` in Linux or `.then()` in JavaScript)
- `where` = Filter rows (like `WHERE` in SQL)
- `between (start .. end)` = Check if value is in range (inclusive)

**Why?**
- We only want 12 months of data (March 2025 - Feb 2026)
- Filtering early makes the query faster (less data to process)

**Example:**
```
Before filter: 10 million rows (all time)
After filter:  ~5 million rows (12 months only)
```

---

### **Step 5: Filter by Site IDs**

```kql
| where siteId in (ilSites)
```

**What it does:**
- `in (array)` = Check if value exists in the array
- Only keep rows where `siteId` is one of our 595 IL sites

**Why?**
- We only want IL sites, not all sites in the database
- Database has data for thousands of sites globally

**Example:**
```
Before filter: ~5 million rows (all sites, 12 months)
After filter:  ~2 million rows (595 IL sites, 12 months)
```

---

### **Step 8: Sort Results (ORDER BY)**

```kql
| order by AR_Site_ID asc, Year asc, Month asc, Hour asc, IsWeekday asc
```

**What is `order by`?**
- Sorts the results (like `ORDER BY` in SQL)
- `asc` = ascending (smallest to largest)
- `desc` = descending (largest to smallest)

**Why sort?**
- Makes data easier to analyze
- Groups all data for each site together
- Within each site, data is chronological (Year → Month → Hour)

**Example:**
```
Before sorting (random order):
AR_Site_ID=400048175, Year=2025, Month=5, Hour=10
AR_Site_ID=400045928, Year=2025, Month=3, Hour=14
AR_Site_ID=400045928, Year=2025, Month=3, Hour=8

After sorting:
AR_Site_ID=400045928, Year=2025, Month=3, Hour=8
AR_Site_ID=400045928, Year=2025, Month=3, Hour=14
AR_Site_ID=400048175, Year=2025, Month=5, Hour=10
```

---

### **Step 9: Select and Rename Columns (PROJECT)**

```kql
| project
    Month,
    Year,
    Hour,
    Weekdays = IsWeekday,
    AR_Site_ID,
    Battery_OEM,
    OEM_Site_ID,
    Avg_Battery_Discharge_Wh,
    Avg_Battery_Charge_Wh,
    Avg_Battery_SOC_Percent,
    Avg_Grid_Export_Wh,
    Avg_Grid_Import_Wh,
    Avg_Solar_Production_Wh,
    Record_Count
```

**What is `project`?**
- Selects which columns to include in final output (like `SELECT` in SQL)
- Can rename columns
- Controls column order

**Why use `project`?**
- Remove columns we don't need (cleaner output)
- Rename columns for clarity (`IsWeekday` → `Weekdays`)
- Put columns in logical order

**Example:**
```
Before project (many columns):
sourceTimestamp, siteId, oem, assetId, Month, Year, Hour, IsWeekday,
Avg_Battery_Discharge_Wh, ... (20+ columns)

After project (14 columns):
Month, Year, Hour, Weekdays, AR_Site_ID, Battery_OEM, OEM_Site_ID,
Avg_Battery_Discharge_Wh, Avg_Battery_Charge_Wh, ...
```

---

## KQL Operators Explained

### **Comparison: KQL vs SQL vs Python**

| Operation | KQL | SQL | Python (Pandas) |
|-----------|-----|-----|-----------------|
| **Filter rows** | `\| where x > 10` | `WHERE x > 10` | `df[df['x'] > 10]` |
| **Add column** | `\| extend y = x * 2` | `SELECT *, x*2 AS y` | `df['y'] = df['x'] * 2` |
| **Group & aggregate** | `\| summarize avg(x) by group` | `GROUP BY group` | `df.groupby('group')['x'].mean()` |
| **Sort** | `\| order by x asc` | `ORDER BY x ASC` | `df.sort_values('x')` |
| **Select columns** | `\| project x, y` | `SELECT x, y` | `df[['x', 'y']]` |
| **Limit rows** | `\| take 100` | `LIMIT 100` | `df.head(100)` |

---

### **Key KQL Concepts**

#### **1. Pipe Operator (`|`)**
- Chains operations together
- Output of one operation becomes input of next
- Read top-to-bottom (like a pipeline)

```kql
table
| operation1
| operation2
| operation3
```

#### **2. `where` vs `extend` vs `summarize`**

| Operator | What it does | Changes row count? | Adds columns? |
|----------|--------------|-------------------|---------------|
| `where` | **Filters** rows | ✅ Yes (reduces) | ❌ No |
| `extend` | **Adds** calculated columns | ❌ No | ✅ Yes |
| `summarize` | **Groups** and aggregates | ✅ Yes (reduces) | ✅ Yes (new agg columns) |

**Example:**
```kql
// Start: 1000 rows, 5 columns
table
| where x > 10        // Now: 500 rows, 5 columns (filtered)
| extend y = x * 2    // Now: 500 rows, 6 columns (added y)
| summarize avg(y) by group  // Now: 10 rows, 2 columns (grouped)
```

#### **3. When to use each operator?**

**Use `where` when:**
- You want to filter/remove rows
- Example: "Only show data from 2025"

**Use `extend` when:**
- You want to add new columns
- You need calculated fields for later operations
- Example: "Add a column for Month extracted from timestamp"

**Use `summarize` when:**
- You want to aggregate/group data
- You want to calculate averages, sums, counts
- Example: "Calculate average battery discharge per hour"

---

## Example Output

### **Input Data (Raw Telemetry)**
```
sourceTimestamp          siteId      battery_200_IncWhExp  battery_713_SoC
2025-03-01 14:00:00     400045928   50                    85
2025-03-01 14:05:00     400045928   55                    84
2025-03-01 14:10:00     400045928   52                    83
2025-03-01 14:15:00     400045928   48                    82
... (12 records per hour)
```

### **Output Data (Aggregated)**
```
Month  Year  Hour  Weekdays  AR_Site_ID   Avg_Battery_Discharge_Wh  Record_Count
3      2025  14    Yes       400045928    51.25                     12
```

**What happened?**
- 12 raw records → 1 aggregated record
- Calculated average discharge: (50+55+52+48+...)/12 = 51.25 Wh
- Counted records: 12

---

## Complete Query Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ silverCommDataSite Table                                    │
│ (10 million rows, all sites, all time)                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ where sourceTimestamp between (startTime .. endTime)        │
│ Filter: March 2025 - Feb 2026                               │
│ Result: ~5 million rows                                     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ where siteId in (ilSites)                                   │
│ Filter: Only 595 IL sites                                   │
│ Result: ~2 million rows                                     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ extend Month, Year, Hour, IsWeekday                         │
│ Add: Calculated time columns                                │
│ Result: ~2 million rows, 4 new columns                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ summarize avg(...) by Month, Year, Hour, IsWeekday, Site    │
│ Group: Calculate hourly averages per site                   │
│ Result: ~161,000 rows (aggregated)                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ order by AR_Site_ID, Year, Month, Hour, IsWeekday           │
│ Sort: Organize data chronologically                         │
│ Result: ~161,000 rows (sorted)                              │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ project Month, Year, Hour, Weekdays, AR_Site_ID, ...        │
│ Select: Choose final columns                                │
│ Result: ~161,000 rows, 14 columns                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
                   FINAL OUTPUT
```

---

## Why This Query Structure?

### **Performance Optimization**
1. ✅ **Filter early** (`where`) - Reduces data before heavy operations
2. ✅ **Extend before summarize** - Calculate grouping columns first
3. ✅ **Summarize to reduce data** - Aggregate millions of rows to thousands
4. ✅ **Sort after aggregation** - Sorting 161K rows is faster than 2M rows
5. ✅ **Project last** - Select columns after all processing

### **Data Quality**
1. ✅ **Time range filter** - Ensures consistent time period
2. ✅ **Site filter** - Only IL sites (no data leakage)
3. ✅ **Aggregation** - Smooths out noise in raw data
4. ✅ **Record count** - Helps identify data quality issues

---

## Common Questions

### **Q: Why not just export all raw data?**
**A:** Too much data!
- Raw data: ~2 million rows (too large for Excel, slow to analyze)
- Aggregated: ~161K rows (manageable, faster analysis)

### **Q: Why use `extend` before `summarize`?**
**A:** We need the calculated columns (Month, Year, Hour) for grouping!
- `summarize` groups `by Month, Year, Hour`
- These columns don't exist until we `extend` them

### **Q: Can we change the aggregation to daily instead of hourly?**
**A:** Yes! Just remove `Hour` from the `by` clause:
```kql
| summarize avg(...) by Month, Year, IsWeekday, AR_Site_ID, Battery_OEM, OEM_Site_ID
// This groups by day instead of hour
```

### **Q: What if I want to see max discharge instead of average?**
**A:** Change `avg()` to `max()`:
```kql
Max_Battery_Discharge_Wh = max(battery_200_IncWhExp)
```

---

## Summary

**Our query does this:**
1. 📥 **Input**: 10 million raw telemetry records
2. 🔍 **Filter**: 595 IL sites, 12 months → 2 million rows
3. ➕ **Extend**: Add Month, Year, Hour, Weekday columns
4. 📊 **Summarize**: Calculate hourly averages → 161K rows
5. 🔢 **Sort**: Order by site and time
6. 📋 **Project**: Select final 14 columns
7. 📤 **Output**: 161K aggregated hourly records

**Key takeaway:**
- KQL uses **pipes** (`|`) to chain operations
- **Filter early, aggregate late** for best performance
- **extend** adds columns, **summarize** groups data, **where** filters rows

### **Step 6: Add Calculated Columns (EXTEND)**

```kql
| extend
    Month = getmonth(sourceTimestamp),
    Year = getyear(sourceTimestamp),
    Hour = hourofday(sourceTimestamp),
    IsWeekday = iff(dayofweek(sourceTimestamp) between (1d .. 5d), "Yes", "No")
```

**What is `extend`?**
- Adds **new columns** to the data (doesn't remove existing columns)
- Like `SELECT *, new_column` in SQL
- Like `df['new_col'] = ...` in Pandas

**Why use `extend`?**
- We need to group data by Month, Year, Hour, Weekday
- These values don't exist in the raw data
- We calculate them from `sourceTimestamp`

**Functions explained:**
- `getmonth()` - Extract month number (1=Jan, 2=Feb, ..., 12=Dec)
- `getyear()` - Extract year (2025 or 2026)
- `hourofday()` - Extract hour (0-23)
- `dayofweek()` - Get day of week (0d=Sunday, 1d=Monday, ..., 6d=Saturday)
- `iff(condition, true_value, false_value)` - Like `if/else` or ternary operator

**Example transformation:**
```
Original row:
sourceTimestamp = "2025-03-15 14:30:00"

After extend:
sourceTimestamp = "2025-03-15 14:30:00"
Month = 3
Year = 2025
Hour = 14
IsWeekday = "Yes" (Saturday=6d, so between 1d..5d = false... wait!)
```

**Weekday logic:**
- `dayofweek()` returns: 0d=Sun, 1d=Mon, 2d=Tue, 3d=Wed, 4d=Thu, 5d=Fri, 6d=Sat
- `between (1d .. 5d)` = Monday through Friday
- Result: "Yes" for weekdays, "No" for weekends

---

### **Step 7: Aggregate Data (SUMMARIZE)**

```kql
| summarize
    Avg_Battery_Discharge_Wh = avg(battery_200_IncWhExp),
    Avg_Battery_Charge_Wh = avg(battery_200_IncWhImp),
    Avg_Battery_SOC_Percent = avg(battery_713_SoC),
    Avg_Grid_Export_Wh = avg(grid_200_IncWhExp),
    Avg_Grid_Import_Wh = avg(grid_200_IncWhImp),
    Avg_Solar_Production_Wh = avg(pv_200_IncWhExp),
    Record_Count = count()
    by Month, Year, Hour, IsWeekday, AR_Site_ID = siteId, Battery_OEM = oem, OEM_Site_ID = assetId
```

**What is `summarize`?**
- **Groups data** and **calculates aggregates** (like `GROUP BY` in SQL)
- Combines multiple rows into one summary row

**Why use `summarize`?**
- Raw data has records every few minutes (too much detail!)
- We want **hourly averages** for analysis
- Reduces ~2 million rows to ~161K rows

**Aggregation functions:**
- `avg()` - Calculate average (mean)
- `count()` - Count number of records

**The `by` clause:**
- Specifies **grouping columns** (like `GROUP BY` in SQL)
- Creates one output row for each unique combination

**Example:**
```
Input (raw data - 120 rows):
siteId=400045928, timestamp=2025-03-01 14:00:00, discharge=50 Wh
siteId=400045928, timestamp=2025-03-01 14:05:00, discharge=55 Wh
siteId=400045928, timestamp=2025-03-01 14:10:00, discharge=52 Wh
... (12 records per hour, 10 hours = 120 rows)

Output (aggregated - 1 row):
Month=3, Year=2025, Hour=14, IsWeekday="Yes", AR_Site_ID=400045928
Avg_Battery_Discharge_Wh = 52.5 Wh
Record_Count = 120
```

**Column renaming in `by`:**
- `AR_Site_ID = siteId` means: "Take column `siteId`, rename it to `AR_Site_ID`"
- Makes output column names more readable

---



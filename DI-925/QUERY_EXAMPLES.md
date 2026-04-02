# KQL Query - Practical Examples

## 🎯 Understanding Each Step with Real Data

---

## Example 1: Simple Filtering with `where`

### **Scenario:** Get all data for one specific site

```kql
silverCommDataSite
| where siteId == "400045928"
| take 10
```

**What happens:**
- Searches entire table for rows where `siteId` equals "400045928"
- `take 10` = show only first 10 rows (like `LIMIT 10` in SQL)

**Output:**
```
sourceTimestamp          siteId      battery_200_IncWhExp  battery_713_SoC
2025-03-01 00:00:00     400045928   45                    90
2025-03-01 00:05:00     400045928   48                    89
2025-03-01 00:10:00     400045928   50                    88
...
```

---

## Example 2: Adding Columns with `extend`

### **Scenario:** Add a column showing the month name

```kql
silverCommDataSite
| where siteId == "400045928"
| extend Month = getmonth(sourceTimestamp)
| take 5
```

**What happens:**
- Takes existing data
- Adds a new column called `Month`
- Extracts month number from `sourceTimestamp`
- **Does NOT remove any existing columns**

**Output:**
```
sourceTimestamp          siteId      battery_200_IncWhExp  Month
2025-03-01 00:00:00     400045928   45                    3
2025-03-15 00:00:00     400045928   48                    3
2025-04-01 00:00:00     400045928   50                    4
```

---

## Example 3: Grouping with `summarize`

### **Scenario:** Calculate average discharge per month for one site

```kql
silverCommDataSite
| where siteId == "400045928"
| where sourceTimestamp between (datetime("2025-03-01") .. datetime("2025-05-31"))
| extend Month = getmonth(sourceTimestamp)
| summarize 
    Avg_Discharge = avg(battery_200_IncWhExp),
    Total_Records = count()
    by Month
```

**What happens:**
- Filter to one site, 3 months (March-May 2025)
- Add Month column
- **Group all rows by Month**
- Calculate average discharge and count records for each month
- **Output has only 3 rows** (one per month)

**Input (thousands of rows):**
```
sourceTimestamp          siteId      battery_200_IncWhExp  Month
2025-03-01 00:00:00     400045928   45                    3
2025-03-01 00:05:00     400045928   48                    3
2025-03-01 00:10:00     400045928   50                    3
... (thousands more rows for March)
2025-04-01 00:00:00     400045928   52                    4
... (thousands more rows for April)
2025-05-01 00:00:00     400045928   55                    5
... (thousands more rows for May)
```

**Output (3 rows):**
```
Month  Avg_Discharge  Total_Records
3      47.5           8640
4      51.2           8640
5      54.8           8928
```

**Explanation:**
- March: 8,640 records (12 per hour × 24 hours × 30 days) averaged to 47.5 Wh
- April: 8,640 records averaged to 51.2 Wh
- May: 8,928 records (31 days) averaged to 54.8 Wh

---

## Example 4: Multiple Grouping Columns

### **Scenario:** Average discharge per month AND hour

```kql
silverCommDataSite
| where siteId == "400045928"
| where sourceTimestamp between (datetime("2025-03-01") .. datetime("2025-03-31"))
| extend 
    Month = getmonth(sourceTimestamp),
    Hour = hourofday(sourceTimestamp)
| summarize 
    Avg_Discharge = avg(battery_200_IncWhExp)
    by Month, Hour
| order by Month, Hour
```

**What happens:**
- Filter to one site, one month (March 2025)
- Add Month and Hour columns
- **Group by BOTH Month AND Hour**
- One output row for each unique (Month, Hour) combination

**Output (24 rows for March):**
```
Month  Hour  Avg_Discharge
3      0     35.2
3      1     32.8
3      2     30.5
...
3      14    65.3  ← Peak discharge hour
3      15    68.1
...
3      23    38.7
```

**Explanation:**
- March has 31 days × 24 hours = 744 hours
- But we group by hour (0-23), so we get 24 rows
- Each row averages all data for that hour across all days in March
- Example: Hour 14 = average of discharge at 2pm on all 31 days

---

## Example 5: Weekday vs Weekend Comparison

### **Scenario:** Compare battery discharge on weekdays vs weekends

```kql
silverCommDataSite
| where siteId == "400045928"
| where sourceTimestamp between (datetime("2025-03-01") .. datetime("2025-03-31"))
| extend 
    IsWeekday = iff(dayofweek(sourceTimestamp) between (1d .. 5d), "Weekday", "Weekend")
| summarize 
    Avg_Discharge = avg(battery_200_IncWhExp),
    Total_Records = count()
    by IsWeekday
```

**Output:**
```
IsWeekday  Avg_Discharge  Total_Records
Weekday    52.3           6048
Weekend    38.7           2592
```

**Explanation:**
- March 2025: 22 weekdays, 9 weekend days
- Weekdays: Higher discharge (52.3 Wh) - people at work, using grid power
- Weekends: Lower discharge (38.7 Wh) - people at home, using solar

---

## Example 6: Our Full Query Simplified

### **Scenario:** Hourly averages for all sites (simplified version)

```kql
// Define variables
let startTime = datetime("2025-03-01 00:00:00");
let endTime = datetime("2025-03-31 23:59:59");
let ilSites = dynamic(["400045928", "400048175"]);  // Just 2 sites for demo

// Main query
silverCommDataSite
| where sourceTimestamp between (startTime .. endTime)  // Step 1: Filter time
| where siteId in (ilSites)                             // Step 2: Filter sites
| extend                                                 // Step 3: Add columns
    Month = getmonth(sourceTimestamp),
    Hour = hourofday(sourceTimestamp)
| summarize                                              // Step 4: Aggregate
    Avg_Discharge = avg(battery_200_IncWhExp),
    Record_Count = count()
    by Month, Hour, siteId                               // Group by these
| order by siteId, Month, Hour                           // Step 5: Sort
| project                                                // Step 6: Select columns
    Month, Hour, siteId, Avg_Discharge, Record_Count
```

**Output (sample):**
```
Month  Hour  siteId       Avg_Discharge  Record_Count
3      0     400045928    35.2           372
3      1     400045928    32.8           372
3      2     400045928    30.5           372
...
3      0     400048175    42.1           372
3      1     400048175    39.5           372
```

**Explanation:**
- 2 sites × 1 month × 24 hours = 48 rows
- Each row: average of ~372 records (31 days × 12 records/hour)

---

## Common Patterns

### **Pattern 1: Filter → Extend → Summarize**
```kql
table
| where [filter condition]      // Reduce data first
| extend [calculated columns]   // Add columns needed for grouping
| summarize [aggregations] by [groups]  // Aggregate
```

**Why this order?**
- Filter first = less data to process
- Extend before summarize = create grouping columns
- Summarize last = reduce to final output

---

### **Pattern 2: Time-based Analysis**
```kql
table
| where timestamp between (start .. end)
| extend 
    Year = getyear(timestamp),
    Month = getmonth(timestamp),
    Day = dayofmonth(timestamp),
    Hour = hourofday(timestamp)
| summarize avg(value) by Year, Month, Day, Hour
```

**Use cases:**
- Hourly patterns
- Daily trends
- Monthly comparisons
- Seasonal analysis

---

### **Pattern 3: Multiple Aggregations**
```kql
table
| summarize 
    Average = avg(value),
    Maximum = max(value),
    Minimum = min(value),
    Total = sum(value),
    Count = count()
    by group
```

**Common aggregation functions:**
- `avg()` - Average/mean
- `sum()` - Total
- `count()` - Number of records
- `max()` - Maximum value
- `min()` - Minimum value
- `percentile()` - Percentile (e.g., 95th percentile)

---

## Debugging Tips

### **Tip 1: Build query step by step**

```kql
// Start simple
silverCommDataSite
| take 10

// Add filter
silverCommDataSite
| where siteId == "400045928"
| take 10

// Add extend
silverCommDataSite
| where siteId == "400045928"
| extend Month = getmonth(sourceTimestamp)
| take 10

// Add summarize
silverCommDataSite
| where siteId == "400045928"
| extend Month = getmonth(sourceTimestamp)
| summarize avg(battery_200_IncWhExp) by Month
```

### **Tip 2: Check row counts at each step**

```kql
silverCommDataSite
| where sourceTimestamp between (startTime .. endTime)
| summarize count()  // How many rows after time filter?

silverCommDataSite
| where sourceTimestamp between (startTime .. endTime)
| where siteId in (ilSites)
| summarize count()  // How many rows after site filter?
```

### **Tip 3: Sample data before aggregating**

```kql
silverCommDataSite
| where siteId == "400045928"
| extend Month = getmonth(sourceTimestamp)
| take 100  // Look at data before summarizing
```

---

## Quick Reference

| I want to... | Use this operator | Example |
|--------------|-------------------|---------|
| Filter rows | `where` | `\| where x > 10` |
| Add columns | `extend` | `\| extend y = x * 2` |
| Group & aggregate | `summarize` | `\| summarize avg(x) by group` |
| Sort results | `order by` | `\| order by x asc` |
| Select columns | `project` | `\| project x, y` |
| Limit rows | `take` | `\| take 100` |
| Rename column | `project` | `\| project NewName = OldName` |
| Check if in list | `in` | `\| where x in (list)` |
| Check range | `between` | `\| where x between (1 .. 10)` |



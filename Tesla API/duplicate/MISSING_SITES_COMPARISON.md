# Missing Sites Query - Comparison Guide

## 📁 **TWO QUERY FILES AVAILABLE**

You now have **two different queries** for the 235 missing sites. Choose based on your needs.

---

## 🔍 **APPROACH 1: Show Only Sites WITH Data**

### **File:** `MISSING_SITES_QUERY.kql`

**What it does:**
- Shows **only sites that have data** during the event
- If no data exists, returns **0 rows**

**Query logic:**
```kql
silverCommDataSite
| where siteId in (missingSites)
| where sourceTimestamp between (startTime .. endTime)
```

**Example output if NO data:**
```
(Empty result - 0 rows)
```

**Example output if SOME data:**
```csv
sourceTimestamp,createdAtUTC,AR_Site_ID,OEM,OEM_Site_ID,...
2025-10-30 23:54:00,2025-10-31 00:01:00,400034689,tesla,400034689,...
2025-10-30 23:55:00,2025-10-31 00:02:00,400034689,tesla,400034689,...
(Only rows with actual data)
```

**Use when:**
- ✅ You want to **confirm** if data exists
- ✅ You want to see **only actual data**
- ✅ You want a **simple yes/no answer**

---

## 📊 **APPROACH 2: Show ALL Sites (Even Without Data)**

### **File:** `MISSING_SITES_QUERY_WITH_NULLS.kql` ⭐ **← NEW FILE**

**What it does:**
- Shows **ALL 235 sites** regardless of whether they have data
- Sites without data show **empty/null values**
- Guarantees **at least 235 rows** in output

**Query logic:**
```kql
// Create list of all 235 sites
let siteList = ...;

// Get actual data
let actualData = ...;

// Left join to show ALL sites
siteList
| join kind=leftouter (actualData) on AR_Site_ID
```

**Example output if NO data:**
```csv
AR_Site_ID,sourceTimestamp,createdAtUTC,OEM,OEM_Site_ID,battery_200_IncWhExp,...
400034689,,,,,0,...
400028258,,,,,0,...
400000771,,,,,0,...
...
(235 rows total - all with empty/null values)
```

**Example output if SOME data:**
```csv
AR_Site_ID,sourceTimestamp,createdAtUTC,OEM,OEM_Site_ID,battery_200_IncWhExp,...
400034689,2025-10-30 23:54:00,2025-10-31 00:01:00,tesla,400034689,344,...
400028258,,,,,0,...  ← No data for this site
400000771,2025-10-30 23:55:00,2025-10-31 00:02:00,enphase,400000771,125,...
...
(235 rows total - mix of data and nulls)
```

**Use when:**
- ✅ You need a **complete list** of all 235 sites
- ✅ You want to **document which sites have no data**
- ✅ You need to **report on each site individually**
- ✅ You want an **audit trail**

---

## 📋 **SIDE-BY-SIDE COMPARISON**

| Feature | Approach 1 (Original) | Approach 2 (With Nulls) |
|---------|----------------------|------------------------|
| **File** | `MISSING_SITES_QUERY.kql` | `MISSING_SITES_QUERY_WITH_NULLS.kql` |
| **Rows if no data** | 0 rows | 235 rows (with nulls) |
| **Rows if partial data** | Only sites with data | All 235 sites |
| **Clarity** | Very clear (0 = no data) | Shows complete picture |
| **Use case** | Quick check | Detailed audit/report |
| **Complexity** | Simple | More complex |
| **CSV size** | Smaller | Larger (always 235+ rows) |
| **Null handling** | No nulls (data only) | Nulls for missing data |

---

## 🎯 **WHICH ONE TO USE?**

### **Use Approach 1 (`MISSING_SITES_QUERY.kql`) if:**

- You want to **quickly check** if any of the 235 sites have data
- You prefer a **simple answer**: 0 rows = no data
- You only care about **sites with actual data**

### **Use Approach 2 (`MISSING_SITES_QUERY_WITH_NULLS.kql`) if:**

- You need to **report on all 235 sites individually**
- You want to **show which specific sites have no data**
- Your team expects a **complete list** in the CSV
- You need to **reconcile** the 235 sites with other reports

---

## 📊 **EXAMPLE SCENARIOS**

### **Scenario 1: All 235 sites have NO data**

**Approach 1 output:**
```
0 rows
```
**Conclusion:** Clear - no data for any site

**Approach 2 output:**
```
235 rows (all with null/empty values)
```
**Conclusion:** Same, but you can see the complete list of sites

---

### **Scenario 2: 50 sites have data, 185 have no data**

**Approach 1 output:**
```
~50-500 rows (depending on data points per site)
```
**Conclusion:** You see the 50 sites with data, but don't know which 185 are missing

**Approach 2 output:**
```
235+ rows (50 sites with data, 185 with nulls)
```
**Conclusion:** You see ALL sites - which have data and which don't

---

## 🚀 **HOW TO RUN APPROACH 2**

### **STEP 1: Open the New File**

1. Open `duplicate/MISSING_SITES_QUERY_WITH_NULLS.kql`
2. **Select All** (Ctrl+A)
3. **Copy** (Ctrl+C)

### **STEP 2: Run in Production**

1. Go to **Production Workspace** in Fabric
2. Open **KQL Queryset**
3. **Paste** the query
4. **Click RUN**

### **STEP 3: Export Results**

1. **Export to CSV**
2. Save as: `DI-915_Missing_Sites_With_Nulls.csv`

---

## 💡 **KEY DIFFERENCES IN OUTPUT**

### **Approach 1 - Data columns:**
```
sourceTimestamp, createdAtUTC, AR_Site_ID, OEM, OEM_Site_ID, ...
```
(sourceTimestamp comes first)

### **Approach 2 - Data columns:**
```
AR_Site_ID, sourceTimestamp, createdAtUTC, OEM, OEM_Site_ID, ...
```
(AR_Site_ID comes first - easier to see which sites are missing)

---

## ✅ **RECOMMENDATION**

### **For Your Case:**

Since you want to **see all 235 sites even if they have no data**, use:

**`MISSING_SITES_QUERY_WITH_NULLS.kql`** ⭐

This will give you:
- ✅ Complete list of all 235 sites
- ✅ Easy to identify which sites have no data
- ✅ Better for reporting to the team
- ✅ Clear audit trail

---

## 📝 **NOTES**

### **Null vs Empty vs Zero:**

In the new query, missing values are handled as:
- **sourceTimestamp:** `null` (empty in CSV)
- **createdAtUTC:** `null` (empty in CSV)
- **OEM:** `""` (empty string)
- **OEM_Site_ID:** `""` (empty string)
- **Battery metrics:** `0.0` (zero - easier to work with in Excel)

You can change these defaults if needed!

---

**Both files are ready to use. Choose the one that fits your needs!** 🚀


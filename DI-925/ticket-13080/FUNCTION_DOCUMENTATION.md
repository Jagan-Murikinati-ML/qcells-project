# GetSiteTelemetry15Min - Function Documentation

**Ticket:** 13080  
**Created:** 2026-03-11  
**Workspace:** DEV  
**Table:** `silverCommDataSite`

---

## 📋 **OVERVIEW**

The `GetSiteTelemetry15Min` function retrieves 15-minute interval telemetry data for VPP program sites from the `silverCommDataSite` table.

---

## 🔧 **FUNCTION SIGNATURE**

```kql
GetSiteTelemetry15Min(
    programName: string,
    siteList: dynamic,
    startTime: datetime,
    endTime: datetime,
    timeZone: string
)
```

---

## 📥 **INPUT PARAMETERS**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `programName` | string | Program identifier (for reference) | `"IL"`, `"TX"` |
| `siteList` | dynamic | Array of site IDs to query | `dynamic(["400000225", "400044061"])` |
| `startTime` | datetime | Start time in **program timezone** | `datetime("2025-03-01 00:00:00")` |
| `endTime` | datetime | End time in **program timezone** | `datetime("2025-03-31 23:59:59")` |
| `timeZone` | string | Program timezone | `"Central"`, `"Eastern"`, `"Pacific"` |

**Important:** `startTime` and `endTime` should be in the **program's local timezone**, not UTC!

---

## 📤 **OUTPUT SCHEMA**

| Column | Type | Description | Unit |
|--------|------|-------------|------|
| `Site_ID` | string | Site identifier | - |
| `Interval_Start_UTC` | datetime | 15-min interval start time (UTC) | - |
| `Interval_End_UTC` | datetime | 15-min interval end time (UTC) | - |
| `Site_Load_kW` | real | Total site load | kW |
| `PV_Generation_kW` | real | Solar generation | kW |
| `Battery_Power_kW` | real | Battery power (+ = discharge, - = charge) | kW |
| `Battery_SoC_Percent` | real | Battery State of Charge | % |
| `Reading_Count` | long | Number of readings in interval | count |

---

## 🎯 **USAGE EXAMPLES**

### **Example 1: Query 1 Day for IL Sites**

```kql
GetSiteTelemetry15Min(
    "IL",
    dynamic(["400000225", "400044061", "400045928"]),
    datetime("2025-03-01 00:00:00"),  // Central Time
    datetime("2025-03-01 23:59:59"),  // Central Time
    "Central"
)
```

**Expected Output:** ~288 rows (3 sites × 96 intervals/day)

---

### **Example 2: Query 1 Hour for Single Site**

```kql
GetSiteTelemetry15Min(
    "IL",
    dynamic(["400000225"]),
    datetime("2025-03-01 12:00:00"),  // Noon Central Time
    datetime("2025-03-01 12:59:59"),
    "Central"
)
```

**Expected Output:** ~4 rows (1 site × 4 intervals/hour)

---

### **Example 3: Query TX Sites**

```kql
GetSiteTelemetry15Min(
    "TX",
    dynamic(["400030310", "400030311"]),
    datetime("2025-03-01 00:00:00"),
    datetime("2025-03-01 23:59:59"),
    "Central"
)
```

---

### **Example 4: Export to CSV**

```kql
GetSiteTelemetry15Min(
    "IL",
    dynamic(["400000225"]),
    datetime("2025-03-01 00:00:00"),
    datetime("2025-03-31 23:59:59"),
    "Central"
)
| project-away Reading_Count  // Remove validation column
```

Then click "Export to CSV" in Fabric UI.

---

## 🔍 **HOW IT WORKS**

### **Step 1: Time Zone Conversion**
- Converts input times (program timezone) to UTC
- Currently supports: Central (UTC-6), Eastern (UTC-5), Pacific (UTC-8)
- **Note:** Uses standard time offsets (CST, EST, PST) - does not handle DST automatically

### **Step 2: Data Retrieval**
- Queries `silverCommDataSite` table
- Filters by UTC time range and site list

### **Step 3: 15-Minute Binning**
- Groups data into 15-minute intervals using `bin(sourceTimestamp, 15m)`

### **Step 4: Aggregation**
- Sums incremental Wh values within each interval
- Gets SoC at interval start (earliest reading)

### **Step 5: Unit Conversion**
- Converts Wh → kW using formula: `kW = Wh / 0.25`
- Calculates net battery power: `Discharge - Charge`

---

## ⚠️ **IMPORTANT NOTES**

### **1. Time Zone Handling**
- ✅ Input times (`startTime`, `endTime`) are in **program timezone**
- ✅ Output times (`Interval_Start_UTC`, `Interval_End_UTC`) are in **UTC**
- ⚠️ **DST not handled automatically** - uses standard time offsets

### **2. Battery Power Sign Convention**
- ✅ **Positive** = Discharge (battery providing power)
- ✅ **Negative** = Charge (battery consuming power)

### **3. Missing Data**
- ⚠️ Intervals with **no data will not appear** in output
- ✅ Use `Reading_Count` to check data quality
- ✅ Expected: ~3 readings per 15-min interval (5-min source data)

### **4. Data Quality**
- ✅ `Reading_Count` shows number of source readings per interval
- ✅ Low count (< 2) may indicate data gaps
- ✅ High count (> 4) may indicate duplicate data

---

## 📊 **DATA QUALITY CHECKS**

### **Check 1: Verify Interval Duration**

```kql
GetSiteTelemetry15Min(...) 
| extend Duration_Min = datetime_diff('minute', Interval_End_UTC, Interval_Start_UTC)
| summarize by Duration_Min
```

**Expected:** All intervals should be 15 minutes

---

### **Check 2: Check Reading Count**

```kql
GetSiteTelemetry15Min(...)
| summarize
    Avg_Readings = avg(Reading_Count),
    Min_Readings = min(Reading_Count),
    Max_Readings = max(Reading_Count)
```

**Expected:** Avg ~3, Min ≥ 1, Max ≤ 5

---

### **Check 3: Find Missing Intervals**

```kql
// Count intervals per site
GetSiteTelemetry15Min(...)
| summarize Interval_Count = count() by Site_ID
```

**Expected:** 96 intervals per day per site (24 hours × 4)

---

## 🚀 **DEPLOYMENT**

### **Step 1: Create Function in DEV**

1. Open Fabric Eventhouse (DEV workspace)
2. Copy `GetSiteTelemetry15Min_Function.kql`
3. Run the `.create-or-alter function` command
4. Verify: Function appears in Functions list

### **Step 2: Test Function**

1. Run test queries from `TEST_QUERY.kql`
2. Verify output schema
3. Check data quality

### **Step 3: Document**

1. Share this documentation with team
2. Add usage examples to team wiki

---

## ❓ **TROUBLESHOOTING**

### **Issue 1: No Data Returned**

**Possible Causes:**
- Site IDs not in `silverCommDataSite` table
- Time range has no data
- Time zone conversion error

**Solution:**
- Verify site IDs exist in table
- Check data availability for time range
- Verify timezone parameter

---

### **Issue 2: Unexpected kW Values**

**Possible Causes:**
- Wh values are cumulative instead of incremental
- Missing data causing spikes

**Solution:**
- Check `Reading_Count` for data gaps
- Verify source data quality

---

## 📞 **SUPPORT**

For questions or issues, contact:
- **Ticket:** 13080
- **Table:** `silverCommDataSite`
- **Workspace:** DEV

---

**Last Updated:** 2026-03-11


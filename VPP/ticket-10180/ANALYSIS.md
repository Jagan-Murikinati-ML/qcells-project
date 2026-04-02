# Ticket 10180: Analysis - MWh Exports Widget Returns Empty Array

**Program:** DSGS  
**Issue:** Widget showing empty array instead of **2.272 MWh**  
**Function:** `getVPPExportSummaryByProgram`  
**Analyst:** Jagan Murikinati  
**Date:** 2026-03-31

---

## 🎯 **PROBLEM STATEMENT**

**Expected:** Widget should display **2.272 MWh** (2,272.16 kWh converted)  
**Actual:** Empty array `[]`  
**Root Cause:** Function `getVPPExportSummaryByProgram('DSGS')` returns **NO DATA**

---

## 🔍 **FUNCTION ANALYSIS**

### **How getVPPExportSummaryByProgram Works:**

The function queries two tables with an **INNER JOIN**:

```kql
silver_stream_dispatch_events  (Events metadata: program, sites, times)
    ↓
    INNER JOIN
    ↓
silver_dispatch_summary  (Energy calculations: energy_exported)
    ↓
    Filter by program_name = "DSGS"
    ↓
    Aggregate: daily, monthly, yearly, lifetime energy
```

### **The Critical INNER JOIN:**

```kql
silver_stream_dispatch_events
| summarize arg_max(event_processed_utc_time, *) by event_id
| join kind = inner (
    silver_dispatch_summary
    | summarize arg_max(ts_time, *) by event_id
) on $left.event_id == $right.event_id
```

**Why INNER JOIN is a problem:**
- ✅ If event exists in BOTH tables → Returns data
- ❌ If event exists ONLY in `silver_stream_dispatch_events` → **Returns EMPTY**
- ❌ If event exists ONLY in `silver_dispatch_summary` → **Returns EMPTY**

---

## 🚨 **LIKELY ROOT CAUSES**

### **Scenario 1: Missing Dispatch Summary Data** ⭐ **MOST LIKELY**

**Problem:** DSGS events exist in `silver_stream_dispatch_events`, but **NOT in `silver_dispatch_summary`**

**Why this happens:**
- `silver_dispatch_summary` is populated by running `getVPPDispatchSummary(event_id)` for each event
- If DSGS events were **never processed** through this function, they won't appear in the summary table
- Similar to Ticket 12654 where Event2 had no dispatch summary data

**Evidence needed:**
- Run Query 1 & 2 from `diagnostic_queries.kql`
- Compare event counts between the two tables

---

### **Scenario 2: No DSGS Events Exist**

**Problem:** No dispatch events for DSGS program at all

**Why this happens:**
- DSGS program never had any dispatch events created
- Events were deleted or purged
- Events exist but with different program name (typo/case sensitivity)

**Evidence needed:**
- Run Query 1 to check event count

---

### **Scenario 3: Data Mismatch - Wrong event_id**

**Problem:** Events exist in both tables but with **different event_ids**

**Why this happens:**
- Event IDs regenerated or changed
- Synchronization issue between tables
- Duplicate events with different IDs

**Evidence needed:**
- Run Query 3 to compare programs

---

### **Scenario 4: No Telemetry Data for DSGS Sites**

**Problem:** DSGS sites don't report telemetry to `silverCommDataSite`

**Why this happens:**
- Sites offline or not communicating
- Configuration issue preventing data ingestion
- Similar to missing battery_200_IncWhExp data in Ticket 12654

**Evidence needed:**
- Run Query 6 to check telemetry data

---

## 📋 **DIAGNOSTIC PLAN**

### **Step 1: Run Diagnostic Queries** ⚠️ **START HERE**

Execute queries in this order:

1. **Query 1:** Check DSGS events in `silver_stream_dispatch_events`
2. **Query 2:** Check DSGS events in `silver_dispatch_summary`
3. **Query 3:** Compare all programs (identify which have missing data)
4. **Query 4:** Get sample DSGS event IDs
5. **Query 5:** Test `getVPPDispatchSummary()` with DSGS event ID
6. **Query 6:** Check telemetry data for DSGS sites

**All queries are in:** `ticket-10180/diagnostic_queries.kql`

---

### **Step 2: Interpret Results**

| Query 1 Result | Query 2 Result | Diagnosis |
|----------------|----------------|-----------|
| 0 events | 0 events | **No DSGS events exist** → Data issue |
| >0 events | 0 events | **Missing dispatch summary** → Processing issue ⭐ |
| >0 events | >0 events | **Different issue** → Run Query 3 & 5 |

---

### **Step 3: Determine Fix**

**If Scenario 1 (Missing Dispatch Summary):**
- Need to backfill `silver_dispatch_summary` for DSGS events
- Run `getVPPDispatchSummary()` for each missing event
- Or fix the ETL/ingestion process that populates this table

**If Scenario 2 (No Events):**
- Investigate why DSGS has no dispatch events
- Check if program name is correct (case sensitive?)
- Look for events with similar names

**If Scenario 4 (No Telemetry):**
- Check site connectivity
- Verify data ingestion pipelines
- Investigate why sites aren't reporting

---

## 🔧 **POTENTIAL SOLUTIONS**

### **Solution A: Change INNER JOIN to LEFT JOIN** ⚠️ **Quick Fix**

**Modify the function:**
```kql
| join kind = leftouter (  // Changed from 'inner'
    silver_dispatch_summary
```

**Result:**
- Events without summary data will appear with `0` energy
- Widget won't be empty anymore
- But doesn't fix the ROOT CAUSE

---

### **Solution B: Backfill Missing Data** ⭐ **Proper Fix**

**Process:**
1. Get all DSGS event IDs from `silver_stream_dispatch_events`
2. For each event, run `getVPPDispatchSummary(event_id)`
3. This populates `silver_dispatch_summary`
4. Function will now return data

---

### **Solution C: Fix Data Ingestion Pipeline**

**Long-term fix:**
- Identify why `silver_dispatch_summary` isn't being populated
- Fix the scheduled job/pipeline that processes events
- Ensure all future events are automatically processed

---

## 📊 **NEXT ACTIONS**

1. ✅ **Run diagnostic queries** in Fabric
2. ⏳ **Share results** with me
3. ⏳ **Identify root cause** based on results
4. ⏳ **Implement fix** (backfill or function change)
5. ⏳ **Verify** widget shows 2.272 MWh

---

## 📎 **FILES CREATED**

| File | Purpose |
|------|---------|
| `diagnostic_queries.kql` | 6 queries to identify root cause |
| `ANALYSIS.md` | This file - detailed analysis |
| `getVPPexportsummary_by_program_function.csv` | Function definition |

---

## 💬 **QUESTIONS FOR STAKEHOLDERS**

**For Ayub/Naveen:**
1. Does DSGS program have dispatch events in the system?
2. When was the last successful DSGS dispatch?
3. Is there a scheduled job that populates `silver_dispatch_summary`?
4. Has this widget ever worked for DSGS, or is it a new program?



# Missing Sites Query - README

## 📋 **OVERVIEW**

Out of **5,137 enrolled sites**, **235 sites** are missing from the production data output.

This query will help confirm whether these sites:
- ✅ Have **no data** during the event period (expected)
- ❌ Have data but were **missed** by the original query (unexpected)

---

## 📁 **FILES**

### **1. `MISSING_SITES_QUERY.kql`** ⭐ **← USE THIS FILE**

Complete KQL query for the 235 missing sites with:
- ✅ All 235 site IDs embedded as dynamic array
- ✅ Same time range as original query (Oct 30, 2025: 23:45 to 02:15 UTC)
- ✅ Same output columns (10 columns)
- ✅ Same structure as `FINAL_PROD_QUERY.kql`

### **2. `Oct_enrolled_missing_sites.xlsx`**

Excel file containing the 235 missing site IDs (provided by team).

---

## 🚀 **HOW TO RUN**

### **STEP 1: Open the Query**

1. Open `duplicate/MISSING_SITES_QUERY.kql`
2. **Select All** (Ctrl+A)
3. **Copy** (Ctrl+C)

---

### **STEP 2: Run in Production Workspace**

1. Go to **Production Workspace** in Fabric
2. Open **KQL Queryset** connected to EventHouse
3. **Paste** the query
4. **Click RUN**

---

### **STEP 3: Analyze Results**

#### **If query returns 0 rows:**
✅ **CONFIRMED:** These 235 sites had **no data** during the event period  
✅ **This is expected** - sites may have been offline, not discharging, or not reporting

#### **If query returns data:**
❌ **ISSUE:** These sites have data but were missing from original results  
❌ **Action needed:** Investigate why they were excluded

---

## 📊 **EXPECTED OUTCOMES**

### **Scenario 1: No Data (Most Likely)**

```
Query returned 0 rows
```

**Meaning:**
- These 235 sites had no telemetry data during Oct 30 event
- Possible reasons:
  - Sites were offline
  - Batteries were not discharging
  - Communication issues with OEM
  - Sites not actively participating in event

**Action:** Document this in your report to the team

---

### **Scenario 2: Data Found (Unexpected)**

```
Query returned X rows for Y sites
```

**Meaning:**
- Some/all of these sites DO have data
- They should have been in the original output
- Possible issue with original query or data processing

**Action:** 
1. Compare site IDs in results with original 5,137 list
2. Check if there's a data type mismatch
3. Investigate why they were excluded

---

## 🎯 **COMPARISON WITH ORIGINAL QUERY**

### **Original Query:**
- **File:** `FINAL_PROD_QUERY.kql`
- **Sites:** 5,137 enrolled sites
- **Results:** ~4,902 sites with data (235 missing)

### **Missing Sites Query:**
- **File:** `MISSING_SITES_QUERY.kql`
- **Sites:** 235 missing sites
- **Results:** TBD (run to find out)

---

## 📝 **SAMPLE SITE IDs**

**First 10 missing sites:**
- 400034689
- 400028258
- 400000771
- 400003349
- 400000144
- 400000463
- 400000641
- 400001563
- 400011024
- 400000221

**Last 10 missing sites:**
- 400035403
- 400035486
- 400036091
- 400036179
- 400036241
- 400036568
- 400036614
- 400036697
- 400036973
- 400037104

---

## 📧 **REPORTING TO TEAM**

After running the query, include in your report:

### **If No Data Found:**

> "Out of 5,137 enrolled sites, 235 sites (4.6%) had no telemetry data during the Oct 30 VPP event (23:45-02:15 UTC). This was confirmed by running a separate query specifically for these sites. Possible reasons include sites being offline, not discharging, or experiencing communication issues."

### **If Data Found:**

> "Out of 5,137 enrolled sites, 235 sites were initially missing from results. Upon investigation, [X] of these sites DO have data during the event period. Further investigation needed to determine why they were excluded from the original extraction."

---

## ✅ **SUMMARY**

**Purpose:** Confirm whether 235 missing sites have no data or were incorrectly excluded

**Query File:** `duplicate/MISSING_SITES_QUERY.kql`

**Total Sites:** 235

**Time Range:** 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC

**Next Step:** Run the query in production workspace and analyze results

---

**Good luck! 🚀**


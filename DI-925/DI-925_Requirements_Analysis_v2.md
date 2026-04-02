# DI-925: Requirements Analysis & Implementation Plan (Version 2)

**Date:** March 6, 2026  
**Author:** Jagan Murikinati  
**Status:** Ready for Implementation

---

## 📋 Summary of Changes from Version 1

Based on Shuai's feedback, I've prepared Version 2 of the IL query with the following changes:

### ✅ **1. Timezone Conversion: UTC → Central Time (CT)**

**Change:**
- **V1:** All hours in UTC (Hour 0-23 UTC)
- **V2:** All hours in Central Time (Hour 0-23 CT)

**DST Handling:**
- **Mar 9 - Nov 2, 2025:** UTC-5 (CDT - Central Daylight Time)
- **Nov 3, 2025 - Mar 8, 2026:** UTC-6 (CST - Central Standard Time)

**Implementation:**
```kql
LocalTimestamp = case(
    sourceTimestamp >= datetime("2025-03-09 07:00:00") and sourceTimestamp < datetime("2025-11-02 06:00:00"), 
        sourceTimestamp - 5h,  // CDT
    sourceTimestamp - 6h       // CST
)
```

---

### ✅ **2. SOC Calculation: Hour-Beginning Value**

**Change:**
- **V1:** Average SOC across all readings in the hour
- **V2:** SOC at hour-beginning timestamp (earliest reading)

**Implementation:**
```kql
// Get SOC from the earliest reading in each hour
Hourly_SOC = arg_min(MinuteOfHour, battery_713_SoC).battery_713_SoC
```

**Example:**
- Hour 14 (2:00 PM - 2:59 PM)
- V1: avg(SOC at 14:00, 14:15, 14:30, 14:45)
- V2: SOC at 14:00 (or closest reading)

---

## 🔍 Analysis Results

### **1. OEM Distribution (524 Sites with Data)**

| OEM | Sites | Percentage |
|-----|-------|------------|
| SolarEdge | 439 | 83.8% |
| Tesla | 75 | 14.3% |
| Solax | 10 | 1.9% |
| **Total** | **524** | **100%** |

**Finding:** No Enphase sites have data in the IL dataset.

**Reason:** Checked the IL site list - no Enphase batteries are enrolled in the IL PJM program. This is not a data issue.

---

### **2. Negative Values Analysis**

#### **Summary by OEM:**

| OEM | Total Records | Negative Discharge | Negative Charge | Discharge % | Charge % |
|-----|---------------|-------------------|-----------------|-------------|----------|
| **SolarEdge** | 7,705,762 | 11,929 | 6,691 | 0.15% | 0.09% |
| **Tesla** | 4,413,118 | 707 | 548 | 0.02% | 0.01% |
| **Solax** | 274,348 | 13 | 18 | 0.00% | 0.01% |

#### **Key Findings:**

1. **SolarEdge has the highest frequency** of negative values (0.15% for discharge, 0.09% for charge)
2. **402 out of 439 SolarEdge sites** (91.6%) have at least one negative discharge reading
3. **Tesla and Solax** have minimal negative values (<0.02%)
4. **Negative solar production** also exists (primarily SolarEdge sites)

#### **Root Cause:**

- Negative values exist in the **raw source data** (silverCommDataSite table)
- Not caused by aggregation logic
- Likely due to:
  - CT (Current Transformer) sensors installed backwards
  - OEM API reporting incorrect sign for export vs. import
  - Meter configuration issues at site level

#### **Options for Handling:**

**Option A: Keep As-Is (Recommended for now)**
- Preserve data integrity
- Document data quality issue
- Let business team decide on filtering

**Option B: Filter to Zero**
- Set negative values to 0 before aggregation
- Cleaner dataset for analysis
- May hide underlying data quality issues

**Option C: Flag Data Quality**
- Add column indicating rows with negative values
- Allows filtering in downstream analysis
- More complex implementation

**Current Status:** Version 2 query keeps negative values as-is. Can easily modify if needed.

---

### **3. Aggregation Methodology Confirmation**

**Shuai's Requirement:**
> "First aggregate (adds up) the energy data within each hour, and then calculate the site-level average across different days within each month."

**Current Implementation:**

#### **Step 1: Sum per hour per day**
```kql
| summarize
    Hourly_Discharge = sum(battery_200_IncWhExp),
    ...
    by Month, Year, Day, Hour, IsWeekday, AR_Site_ID, ...
```

**Example:**
- March 15, 2025, Hour 14 (2:00 PM - 2:59 PM)
- Raw readings: 50 Wh, 55 Wh, 52 Wh, 48 Wh (4 readings at 15-min intervals)
- **Hourly Total = 50 + 55 + 52 + 48 = 205 Wh**

#### **Step 2: Average across all days**
```kql
| summarize
    Avg_Battery_Discharge_Wh = avg(Hourly_Discharge),
    ...
    by Month, Year, Hour, IsWeekday, AR_Site_ID, ...
```

**Example:**
- March 2025, Hour 14, Weekdays
- Day 1: 205 Wh, Day 2: 198 Wh, Day 3: 210 Wh, ... (22 weekdays)
- **Average = (205 + 198 + 210 + ...) / 22 = 203 Wh**

✅ **This matches Shuai's requirement exactly!**

---

## 📊 Expected Output Changes (V1 vs V2)

### **Example Row Comparison:**

| Field | V1 (UTC) | V2 (Central Time) |
|-------|----------|-------------------|
| Hour | 6 (6:00 AM UTC) | 0 (12:00 AM CT) |
| Avg_Battery_SOC_Percent | 85.3 (avg of hour) | 87.2 (hour-beginning) |
| All other metrics | Same | Same |

**Note:** Row counts may differ slightly due to timezone conversion shifting some readings to different days/hours.

---

## ⏱️ Implementation Timeline

| Task | Duration | Status |
|------|----------|--------|
| 1. Create V2 query | 2 hours | ✅ Complete |
| 2. Test on sample data | 1 hour | 🔄 Ready to start |
| 3. Run full query | 1 hour | ⏳ Pending |
| 4. Export & join with account mapping | 1 hour | ⏳ Pending |
| 5. Validation & delivery | 1 hour | ⏳ Pending |
| **Total** | **6 hours** | - |

**Estimated Delivery:** Same day (within 6 hours of approval)

---

## 📁 Files

1. **IL_QUERY_v2.kql** - Updated query with timezone conversion and SOC changes
2. **negitive_discharge_count_req_2.csv** - Negative values analysis by OEM
3. **DI-925_Flow.md** - Complete workflow documentation

---

## 🎯 Next Steps

1. **Await confirmation** on approach (timezone, SOC, negative values handling)
2. **Run IL_QUERY_v2.kql** in Fabric Eventhouse
3. **Export results** to CSV
4. **Follow existing workflow** (Load to lakehouse → Join with account mapping → Export final results)
5. **Deliver updated dataset** to Shuai

---

## 📧 Questions for Shuai

1. ✅ **Timezone conversion** - Confirmed approach with DST handling?
2. ✅ **SOC calculation** - Hour-beginning value acceptable?
3. ❓ **Negative values** - Keep as-is, filter to zero, or flag?
4. ❓ **Meeting preference** - Async communication or schedule call?

---

**Ready to proceed once confirmed!** 🚀


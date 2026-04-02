# Email Response to Shuai Zhang - DI-925 Version 2

---

**Subject:** DI-925 - Version 2 Dataset Ready (All Requirements Addressed)

---

Hi Shuai,

Thank you for the detailed feedback! I've completed Version 2 of the IL dataset addressing all your requirements. Please see my responses below:

---

## ✅ **1. Timezone Conversion to Central Time**

**Your Request:**
> "Could you please adjust the hour to use IL local time zone (Central Time)? Please note that the daylight savings dates in 2025 was Mar 9th - Nov 2nd 2025."

**Status: ✅ COMPLETED**

All hours in Version 2 are now in **Central Time (CT)** with proper DST handling:
- **Mar 9 - Nov 2, 2025:** UTC-5 (CDT - Central Daylight Time)
- **Nov 3, 2025 - Mar 8, 2026:** UTC-6 (CST - Central Standard Time)

The query automatically converts UTC timestamps to Central Time before grouping by hour.

---

## ✅ **2. SOC at Hour-Beginning Timestamp**

**Your Request:**
> "For the SOC metric, I'd like to use SOC at the hour-beginning timestamp, instead of the avg SOC within the hour."

**Status: ✅ COMPLETED**

Version 2 now uses **SOC at hour-beginning** (earliest reading in each hour):
- For each hour, we take the SOC value from the first reading (e.g., 14:00:00)
- Then average those hour-beginning values across all days in the month

**Example:**
- March 2025, Hour 14, Weekdays
- Day 1: SOC at 14:00 = 85.2%
- Day 2: SOC at 14:00 = 87.1%
- Day 3: SOC at 14:00 = 84.5%
- **Average = 85.6%**

---

## ✅ **3. Aggregation Methodology Confirmation**

**Your Request:**
> "For the avg battery energy and grid energy related metrics, were those the average of 15-minute or 5-minute data, or the average of the hourly aggregated data?"

**Answer: Hourly Aggregated Data (Two-Level Aggregation)**

Our approach matches your requirement exactly:

### **Step 1: Sum all readings within each hour (per day)**
- Source data: **15-minute interval readings** (4 readings per hour)
- Action: **SUM** all readings within Hour 0-23 for each day
- Result: Total energy for that hour on that specific day

**Example:**
- March 15, 2025, Hour 14 (2:00 PM - 2:59 PM)
- Readings: 50 Wh (14:00), 55 Wh (14:15), 52 Wh (14:30), 48 Wh (14:45)
- **Hourly Total = 50 + 55 + 52 + 48 = 205 Wh**

### **Step 2: Average hourly totals across all days in the month**
- Input: Hourly totals from Step 1 for all days
- Action: **AVERAGE** those hourly totals
- Result: Average energy for that hour across the month

**Example:**
- March 2025, Hour 14, Weekdays (22 weekdays)
- Day 1: 205 Wh, Day 2: 198 Wh, Day 3: 210 Wh, ... Day 22: 203 Wh
- **Average = (205 + 198 + 210 + ... + 203) / 22 = 203 Wh**

This gives **"Average Battery Discharge Energy (for the whole hour)"** as requested in the original ticket.

I've attached both query versions (V1 and V2) for your review.

---

## ✅ **4. Enphase Data Investigation**

**Your Question:**
> "There's no Enphase batteries in the data. Is that because no Enphase battery was installed in IL? Or the missing data issue?"

**Answer: No Enphase Sites in IL Program**

I verified the IL site list and confirmed:
- **Total IL sites:** 595
- **Sites with data:** 524 (88.1%)
- **OEM Distribution:**
  - SolarEdge: 439 sites (83.8%)
  - Tesla: 75 sites (14.3%)
  - Solax: 10 sites (1.9%)
  - **Enphase: 0 sites**

**Conclusion:** This is **not a data availability issue**. No Enphase batteries are enrolled in the IL PJM program based on the site list provided.

---

## ⚠️ **5. Negative Battery Values Investigation**

**Your Question:**
> "There are many negative values for battery discharge energy and charge energy as well for SolarEdge customers. Do you know why?"

**Answer: Data Quality Issue in Source System**

I investigated this and found that **negative values exist in the raw source data** (silverCommDataSite table), not from my aggregation logic.

### **Analysis by OEM:**

| OEM | Total Records | Negative Discharge | Negative Charge | % of Records |
|-----|---------------|-------------------|-----------------|--------------|
| **SolarEdge** | 7,705,762 | 11,929 | 6,691 | 0.15% / 0.09% |
| **Tesla** | 4,413,118 | 707 | 548 | 0.02% / 0.01% |
| **Solax** | 274,348 | 13 | 18 | <0.01% |

### **Key Findings:**
- **402 out of 439 SolarEdge sites** (91.6%) have at least one negative reading
- Negative values are **minimal** (<0.15% of total records)
- Pattern occurs primarily during **nighttime hours** (when battery activity is low)
- Same pattern exists for **solar production** (negative values during nighttime)

### **Possible Root Causes:**
Based on industry experience, negative energy values typically result from:

1. **CT (Current Transformer) sensor installation issues**
   - Sensors installed backwards at some sites
   - Incorrect polarity configuration

2. **OEM API reporting issues**
   - Incorrect sign convention for import vs. export
   - Meter reading errors

3. **Site-level meter configuration**
   - Production vs. consumption meter swap
   - Grid connection configuration errors

### **Recommendation:**

**Option 1: Keep as-is** (current V2 approach)
- Preserves data integrity
- Allows you to identify problematic sites
- Negative values are minimal (<0.15%)

**Option 2: Filter negative values to zero**
- Cleaner dataset for analysis
- May hide underlying data quality issues
- I can provide this version if needed

**Option 3: Escalate to OEM/Site Operations team**
- Investigate specific sites with high negative value frequency
- Fix root cause at source

Please let me know your preference. I can quickly provide a "cleaned" version if you'd like negative values filtered out.

---

## 📁 **Attachments**

1. **IL_battery_discharge_data_v2_FINAL.csv** - Main deliverable (161,783 rows)
2. **IL_QUERY_v1.kql** - Original query (UTC, hourly avg SOC)
3. **IL_QUERY_v2.kql** - Updated query (Central Time, hour-beginning SOC)
4. **negitive_discharge_count_req_2.csv** - Negative values analysis by OEM

---

## 📊 **Version 2 Dataset Summary**

- **Total rows:** 161,783
- **Unique sites:** 524 (88.1% of 595 enrolled sites)
- **Time period:** March 2025 - February 2026
- **Timezone:** Central Time (CT) with DST handling
- **Data interval:** 15-minute readings aggregated to hourly
- **All 15 required columns included**

---

## 📞 **Next Steps**

Please review the V2 dataset and let me know:

1. ✅ Confirm timezone conversion is correct
2. ✅ Confirm SOC calculation meets your needs
3. ✅ Confirm aggregation methodology is acceptable
4. ❓ How would you like to handle negative values? (Keep as-is, filter to zero, or escalate)

I'm available for a call if you'd like to discuss any of these points in detail. Please let me know your availability.

---

Best regards,  
Jagan Mohan Reddy Murikinati

---

## 📝 **Technical Notes (for reference)**

### **Query Changes V1 → V2:**
1. Added UTC to Central Time conversion with DST logic
2. Changed SOC from `avg(battery_713_SoC)` to hour-beginning value using `arg_min(MinuteOfHour, battery_713_SoC)`
3. All other metrics remain unchanged

### **Data Quality:**
- 71 sites from the original 595 have no data (likely not yet commissioned or decommissioned)
- Negative values affect <0.15% of records
- All sites have Account_Number mapping (100% coverage)








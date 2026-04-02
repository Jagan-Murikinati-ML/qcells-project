# Email Draft to Shuai Zhang

---

**Subject:** DI-925 - Analysis Complete & Version 2 Ready for Implementation

---

Hi Shuai,

Thank you for the detailed feedback on the IL dataset. I've completed a thorough analysis of all your questions and have prepared Version 2 of the query with the requested changes.

---

## ✅ **Changes Implemented in Version 2**

### **1. Timezone Conversion (UTC → Central Time)**

I've updated the query to convert all timestamps from UTC to Central Time with proper DST handling:
- **Mar 9 - Nov 2, 2025:** UTC-5 (CDT - Central Daylight Time)
- **Nov 3, 2025 - Mar 8, 2026:** UTC-6 (CST - Central Standard Time)

All hours in the output will now be in Central Time (Hour 0-23 CT).

### **2. SOC Calculation (Hour-Beginning Value)**

Changed from averaging SOC across the hour to using the SOC value at the hour-beginning timestamp (earliest reading in each hour).

Example: For Hour 14, V2 uses SOC at 14:00:00 instead of avg(14:00-14:59).

---

## 🔍 **Analysis Results**

### **Enphase Data Investigation**

**Finding:** No Enphase sites in the IL dataset.

**Reason:** Checked the IL site list - no Enphase batteries are enrolled in the IL PJM program. The 524 sites with data break down as:
- SolarEdge: 439 sites (83.8%)
- Tesla: 75 sites (14.3%)
- Solax: 10 sites (1.9%)

This is not a data availability issue - Enphase is simply not part of the IL program.

---

### **Negative Battery Values Investigation**

**Finding:** Negative values exist in the raw source data (silverCommDataSite table), not from my aggregation.

**Analysis by OEM:**

| OEM | Negative Discharge | Negative Charge | % of Records |
|-----|-------------------|-----------------|--------------|
| SolarEdge | 11,929 occurrences | 6,691 occurrences | 0.15% / 0.09% |
| Tesla | 707 occurrences | 548 occurrences | 0.02% / 0.01% |
| Solax | 13 occurrences | 18 occurrences | <0.01% |

**Key Points:**
- 402 out of 439 SolarEdge sites (91.6%) have at least one negative reading
- Likely caused by CT sensor misconfiguration or OEM API issues
- Same pattern exists for solar production (negative values during nighttime)

**Options:**
1. **Keep as-is** (current V2 approach) - Preserves data integrity
2. **Filter to zero** - Cleaner dataset, but may hide data quality issues
3. **Add data quality flag** - More complex, allows downstream filtering

Please advise your preference.

---

### **Aggregation Methodology Confirmation**

I've attached my KQL query with detailed comments. The current approach matches your requirement exactly:

**Step 1:** Sum all readings within each hour (per day) → Hourly total for that specific day  
**Step 2:** Average those hourly totals across all days in the month → Average energy for the whole hour

This is the "correct approach" you described: "first aggregate (adds up) the energy data within each hour, and then calculate the site-level average across different days within each month."

---

## 📁 **Attachments**

1. **IL_QUERY_v2.kql** - Updated query with timezone conversion and SOC changes
2. **DI-925_Requirements_Analysis_v2.md** - Detailed analysis document
3. **negitive_discharge_count_req_2.csv** - Negative values analysis by OEM
4. **DI-925_Flow.md** - Complete workflow documentation

---

## ⏱️ **Timeline**

Once you confirm the approach (especially for negative values handling), I can:
- Run the updated query: 1 hour
- Export and join with account mapping: 2 hours
- Deliver final dataset: **Within 4-5 hours of your confirmation**

---

## 📞 **Meeting Availability**

I'm available for a call to discuss the requirements if that would be helpful:
- **Today (March 6):** 7:00 PM IST (8:30 AM CT)
- **Tomorrow (March 7):** 8:00 AM IST (8:30 PM CT - March 6)

Alternatively, I'm happy to proceed with async communication and can deliver the updated dataset today.

---

Please let me know:
1. ✅ Confirm timezone conversion approach
2. ✅ Confirm SOC calculation change
3. ❓ How to handle negative values (Option 1, 2, or 3)
4. ❓ Meeting preference (call or async)

Looking forward to your feedback!

Best regards,  
Jagan

---


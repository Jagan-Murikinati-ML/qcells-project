# TX Data Extraction Plan - DI-925

**Date:** 2026-03-09  
**Status:** Ready to Execute  
**Sites:** 1,438 TX ERS sites  
**Timeline:** This week (while waiting for OEM Site ID clarification)

---

## ✅ **PREPARATION COMPLETE**

### **Files Ready:**
- ✅ **TX_QUERY_v2.kql** - Updated with Central Time + hour-beginning SOC
- ✅ **TX_account_mapping.csv** - 1,440 sites with account numbers
- ✅ **TX_site_ids_only.txt** - 1,438 site IDs
- ✅ **Load_TX_Results_to_Lakehouse.py** - Python script for lakehouse upload
- ✅ **Load_TX_Account_Mapping.py** - Python script for account mapping
- ✅ **Export_TX_Final_Results.py** - Python script for final export

---

## 📋 **EXECUTION STEPS**

### **STEP 1: Run TX_QUERY_v2.kql in Fabric Eventhouse** ⏱️ 30-60 minutes

**Action:**
1. Open Fabric Eventhouse
2. Open `TX_QUERY_v2.kql`
3. Run the query
4. Wait for results (1,438 sites × 12 months × 24 hours × 2 weekday types = ~800K rows expected)
5. Export results to CSV: `TX_battery_discharge_data_v2.csv`

**Expected Output:**
- Columns: Month, Year, Hour, Weekdays, AR_Site_ID, Battery_OEM, OEM_Site_ID, Avg_Battery_Discharge_Wh, Avg_Battery_Charge_Wh, Avg_Battery_SOC_Percent, Avg_Grid_Export_Wh, Avg_Grid_Import_Wh, Avg_Solar_Production_Wh, Day_Count
- Rows: ~800,000 (varies based on data availability)

---

### **STEP 2: Upload TX Results to Lakehouse** ⏱️ 15 minutes

**Action:**
1. Upload `TX_battery_discharge_data_v2.csv` to Fabric Lakehouse Files
2. Run `Load_TX_Results_to_Lakehouse.py` in Fabric Notebook
3. Verify table created: `tx_battery_discharge_v2`

**Python Script:**
```python
# Already exists: Load_TX_Results_to_Lakehouse.py
# This will load the CSV into a Delta table
```

---

### **STEP 3: Upload TX Account Mapping** ⏱️ 10 minutes

**Action:**
1. Verify `TX_account_mapping.csv` is ready (already exists)
2. Run `Load_TX_Account_Mapping.py` in Fabric Notebook
3. Verify table created: `tx_account_mapping`

---

### **STEP 4: Export Final TX Results** ⏱️ 15 minutes

**Action:**
1. Run `Export_TX_Final_Results.py` in Fabric Notebook
2. This will:
   - Join `tx_battery_discharge_v2` with `tx_account_mapping`
   - Add Account_Number column
   - Export to CSV: `TX_sites_battery_discharge_data_v2.csv`

---

### **STEP 5: Download and Review** ⏱️ 10 minutes

**Action:**
1. Download `TX_sites_battery_discharge_data_v2.csv` from Lakehouse
2. Quick validation:
   - Check row count (should be ~800K)
   - Check columns (should have Account_Number)
   - Check sample sites (verify data looks reasonable)
   - Check OEM Site ID (will be same as AR Site ID until Sanjeev responds)

---

### **STEP 6: Deliver to Shuai** ⏱️ 5 minutes

**Email Template:**

```
Subject: TX ERS Battery Discharge Data - Version 2

Hi Shuai,

I've completed the TX data extraction following the same format as the IL dataset.

**Key Updates Implemented:**
- ✅ Timezone: Converted from UTC to Central Time (CST/CDT)
- ✅ SOC Calculation: Hour-beginning snapshot (same as IL V2)
- ✅ Aggregation: Two-level (sum → average) methodology
- ✅ Time Period: March 2025 - February 2026 (12 months)
- ✅ Sites: 1,438 TX ERS sites

**Note on OEM Site ID:**
I've identified that the OEM Site ID column currently shows the same value as AR Site ID. I've asked Sanjeev and Juan to confirm the correct field in the JIRA ticket. Once confirmed, I'll re-deliver both IL and TX datasets with the corrected OEM Site IDs.

**Attachments:**
- TX_sites_battery_discharge_data_v2.csv
- TX_QUERY_v2.kql

Please let me know if you need any adjustments.

Best,
Jagan
```

---

## 🎯 **KEY DIFFERENCES FROM IL**

| Aspect | IL | TX |
|--------|----|----|
| Sites | 595 sites | 1,438 sites |
| Program | PJM | ERS |
| State | Illinois | Texas |
| Timezone | Central Time | Central Time (same!) |
| Expected Rows | ~161K | ~800K |

---

## ⚠️ **KNOWN ISSUES (To Fix Later)**

### **1. OEM Site ID**
- **Issue:** Currently using `assetId` which shows same value as `siteId`
- **Status:** Asked Sanjeev/Juan in JIRA ticket
- **Plan:** Will fix both IL and TX together once confirmed

### **2. Negative Values**
- **Issue:** Some sites may show negative discharge/charge values
- **Status:** Will investigate after TX extraction
- **Plan:** Tag Sanjeev for root cause analysis

---

## 📊 **SUCCESS CRITERIA**

✅ **Query runs successfully** - No errors in Fabric Eventhouse  
✅ **Data volume reasonable** - ~800K rows (varies by data availability)  
✅ **All columns present** - Month, Year, Hour, Weekdays, AR_Site_ID, Battery_OEM, OEM_Site_ID, Account_Number, metrics  
✅ **Account mapping works** - All sites have Account_Number  
✅ **Format matches IL** - Same column structure as IL V2  
✅ **Delivered to Shuai** - Email sent with attachments  

---

## 🚀 **START NOW**

**Estimated Total Time:** 1.5 - 2 hours

**Next Action:** Open Fabric Eventhouse and run `TX_QUERY_v2.kql`

---

## 📝 **NOTES**

- TX uses the same Central Time logic as IL (both are in Central Time zone)
- DST dates are the same: March 9 - November 2, 2025
- OEM Site ID will be corrected in both IL and TX once Sanjeev responds
- Negative values investigation will happen after TX extraction is complete

---

**Ready to execute! Let's start with Step 1.** 🎯





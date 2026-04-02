# TX V3 - Implementation Guide

**Date:** 2026-03-10  
**Status:** Ready to implement (after IL V3 complete)  
**Based on:** IL V3 successful implementation  

---

## 🎯 **WHAT NEEDS TO BE DONE FOR TX V3**

TX V3 will follow the **EXACT SAME PATTERN** as IL V3, with these changes:

### **Changes from IL to TX:**
1. ✅ Site list: 1,438 TX sites (instead of 595 IL sites)
2. ✅ File names: TX_* instead of IL_*
3. ✅ Table names: TX_* instead of IL_*
4. ✅ Account mapping file: `TX_accounts_mapping` (already exists in Lakehouse)

### **Same V3 Requirements:**
1. ✅ Negative value filtering (0-7500 Wh)
2. ✅ AR_Site_ID from LAST OEM (battery inverter)
3. ✅ OEM_Site_ID = Q.CELLS siteId
4. ✅ Account_Number mapping

---

## 📁 **FILES TO CREATE**

### **1. KQL Queries (2 files)**

#### **TX_QUERY_v3.kql**
- **Based on:** TX_QUERY_v2.kql
- **Changes needed:**
  1. Add negative filtering: `sum(iff(value < 0 or value > 7500, real(null), value))`
  2. Change `AR_Site_ID = siteId` to `OEM_Site_ID = siteId`
  3. Remove `OEM_Site_ID = assetId` (redundant)
  4. Remove AR_Site_ID from output (will be joined in Python)

#### **TX_AR_SiteID_Mapping_Simple.kql**
- **Based on:** IL_AR_SiteID_Mapping_Simple.kql
- **Changes needed:**
  1. Replace IL site list with TX site list (1,438 sites)
  2. Use LAST OEM logic (same as IL)
  3. Output: OEM_Site_ID, AR_Site_ID

---

### **2. Python Scripts (2 files)**

#### **Load_TX_Results_to_Lakehouse_v3.py**
- **Based on:** Load_IL_Results_to_Lakehouse_v3.py
- **Changes needed:**
  1. File paths: `Files/DI-925/TX_battery_discharge_data_v3.csv`
  2. File paths: `Files/DI-925/TX_AR_SiteID_Mapping.csv`
  3. File paths: `Files/TX_accounts_mapping` (in root Files/)
  4. Table names: `TX_battery_discharge_v3`, `TX_AR_SiteID_Mapping`, `TX_Account_Mapping`

#### **Export_TX_Final_Results_v3.py**
- **Based on:** Export_IL_Final_Results_v3.py
- **Changes needed:**
  1. Table names: TX_* instead of IL_*
  2. Output path: `Files/DI-925/TX_final_result_v3_COMPLETE.csv`
  3. Expected row count: ~different from IL (depends on data availability)

---

## 🚀 **EXECUTION STEPS (SAME AS IL)**

### **Step 0: Clean Up**
- Delete old TX files in `Files/DI-925/`
- Delete old TX tables
- Keep `Files/TX_accounts_mapping`

### **Step 1: Run TX_QUERY_v3.kql**
- Execute in Eventhouse
- Export as `TX_battery_discharge_data_v3.csv`

### **Step 2: Run TX_AR_SiteID_Mapping_Simple.kql**
- Execute in Eventhouse
- Export as `TX_AR_SiteID_Mapping.csv`

### **Step 3: Upload CSVs**
- Upload both CSVs to `Files/DI-925/`

### **Step 4: Run Load_TX_Results_to_Lakehouse_v3.py**
- Creates 3 tables in Lakehouse

### **Step 5: Run Export_TX_Final_Results_v3.py**
- Joins tables and exports final CSV

### **Step 6: Download Final File**
- Download `part-*.csv` from `Files/DI-925/TX_final_result_v3_COMPLETE.csv/`
- Rename to `TX_sites_battery_discharge_data_v3_FINAL.csv`

---

## 📊 **KEY DIFFERENCES FROM IL**

| Aspect | IL V3 | TX V3 |
|--------|-------|-------|
| **Sites** | 595 | 1,438 |
| **Expected Rows** | ~162,517 | TBD (depends on data) |
| **Account Mapping** | `Files/IL_accounts_mapping` | `Files/TX_accounts_mapping` |
| **File Prefix** | IL_* | TX_* |
| **Table Prefix** | IL_* | TX_* |

---

## ✅ **WHAT'S ALREADY DONE**

1. ✅ TX_accounts_mapping exists in Lakehouse
2. ✅ TX_QUERY_v2.kql exists (needs V3 updates)
3. ✅ IL V3 pattern proven and working

---

## 🎯 **NEXT STEPS**

**Option A: I create all TX V3 files now**
- I'll create all 4 files (2 KQL + 2 Python)
- You can review and execute when ready

**Option B: You want to do it yourself**
- Use IL V3 files as templates
- Replace IL → TX
- Replace site lists
- Test and execute

**Which option do you prefer?** 🚀

---

## 💡 **RECOMMENDATION**

Since IL V3 is complete and working, I recommend:

1. ✅ **Verify IL V3 final file** - Make sure it's correct
2. ✅ **Let me create TX V3 files** - I'll do it now while the pattern is fresh
3. ✅ **You execute TX V3** - Follow the same checklist as IL

**This ensures consistency and reduces errors!**

---

**Ready to proceed with TX V3 file creation?** 🎯


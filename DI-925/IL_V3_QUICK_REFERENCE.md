# IL V3 - Quick Reference Guide

**Project:** DI-925 - IL PJM VPP Strategy  
**Version:** V3  
**Date:** 2026-03-10  

---

## 🎯 **WHAT'S NEW IN V3?**

1. ✅ **Negative value filtering** - Values outside 0-7500 Wh → NULL
2. ✅ **AR_Site_ID added** - Vendor's actual site ID (not Q.CELLS ID)
3. ✅ **OEM_Site_ID clarified** - Q.CELLS internal site ID
4. ✅ **Account_Number added** - Customer account numbers

---

## 📁 **FILES YOU NEED**

### **KQL Queries (2)**
1. `IL_QUERY_v2.kql` - Main battery telemetry query
2. `IL_AR_SiteID_Mapping_Simple.kql` - AR Site ID mapping

### **Python Scripts (2)**
1. `Load_IL_Results_to_Lakehouse_v3.py` - Load CSVs to tables
2. `Export_IL_Final_Results_v3.py` - Join tables and export

---

## 🚀 **5-STEP EXECUTION**

### **STEP 1: Run KQL Queries** (10 min)
```
1. Open Fabric Eventhouse
2. Run IL_QUERY_v2.kql → Export as IL_battery_discharge_data_v3.csv
3. Run IL_AR_SiteID_Mapping_Simple.kql → Export as IL_AR_SiteID_Mapping.csv
```

### **STEP 2: Upload to Lakehouse** (5 min)
```
1. Go to Fabric Lakehouse → Files → DI-925
2. Upload IL_battery_discharge_data_v3.csv
3. Upload IL_AR_SiteID_Mapping.csv
4. Verify IL_accounts_mapping exists in root Files/ folder
```

### **STEP 3: Run Load Script** (2 min)
```
1. Open Fabric Notebook
2. Copy/paste Load_IL_Results_to_Lakehouse_v3.py
3. Run it
4. Wait for "✅ LOADING COMPLETE!"
```

### **STEP 4: Run Export Script** (3 min)
```
1. In Fabric Notebook
2. Copy/paste Export_IL_Final_Results_v3.py
3. Run it
4. Wait for "✅ ALL DONE!"
```

### **STEP 5: Download Final File** (2 min)
```
1. Go to Lakehouse → Files → DI-925 → IL_final_result_v3_COMPLETE.csv
2. Click into folder
3. Download part-00000-xxx.csv
4. Rename to: IL_sites_battery_discharge_data_v3_FINAL.csv
```

---

## 📊 **FINAL OUTPUT**

**File:** `IL_sites_battery_discharge_data_v3_FINAL.csv`

**Stats:**
- **Rows:** 162,517
- **Columns:** 15
- **Size:** ~19 MB
- **Sites:** 524 unique sites
- **Period:** March 2025 - February 2026

**Key Columns:**
- `AR_Site_ID` - Vendor's site ID (e.g., "4477294")
- `OEM_Site_ID` - Q.CELLS site ID (e.g., "400000225")
- `Account_Number` - Customer account (e.g., "APPTPO-2409318223")
- Energy metrics - Filtered (0-7500 Wh, negatives → NULL)

---

## 🔧 **COMMON ISSUES**

### **Issue: "File not found" for account mapping**
**Fix:** Update path to `"Files/IL_accounts_mapping"` (no .csv, in root Files/)

### **Issue: Schema mismatch**
**Fix:** Already handled with `.option("overwriteSchema", "true")`

### **Issue: Missing AR_Site_ID**
**Fix:** Verify IL_AR_SiteID_Mapping.csv uploaded correctly

---

## ✅ **VALIDATION CHECKLIST**

Before delivering:
- [ ] 162,517 rows (plus header)
- [ ] 15 columns
- [ ] ~19 MB file size
- [ ] All rows have AR_Site_ID
- [ ] All rows have Account_Number
- [ ] 524 unique sites
- [ ] Date range: Mar 2025 - Feb 2026

---

## 📚 **FULL DOCUMENTATION**

See `IL_V3_COMPLETE_DOCUMENTATION.md` for:
- Detailed architecture
- Code explanations
- Troubleshooting guide
- Column definitions

---

**Created:** 2026-03-10  
**Author:** Jagan Murikinati  
**Status:** ✅ Complete


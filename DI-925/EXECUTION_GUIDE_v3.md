# IL VPP Data Extraction - Version 3 Execution Guide

## 📅 Date: 2026-03-10

## 🎯 What Changed in V3?
1. ✅ **Negative value filtering** - Values outside 0-7500 Wh → null
2. ✅ **AR Site ID fix** - Now correctly uses vendor's site ID (not Q.CELLS ID)
3. ✅ **Two-step join** - AR Site ID + Account Number added via Python

---

## 📋 COMPLETE EXECUTION STEPS

### **STEP 1: Run AR Site ID Mapping Query** ✅ DONE
**File:** `IL_AR_SiteID_Mapping_Simple.kql`

**Status:** ✅ Already executed
- Output: `IL_AR_SiteID_Mapping.csv.csv` (595 rows)
- Uploaded to: Lakehouse Files/DI-925/

---

### **STEP 2: Run Updated Battery Discharge Query** ⏳ TODO

**File:** `IL_QUERY_v2.kql` (updated with v3 changes)

**How to execute:**
1. Open Fabric Eventhouse
2. Copy/paste the entire `IL_QUERY_v2.kql` query
3. Run the query
4. Wait for results (~10-15 minutes)
5. Export to CSV: `IL_battery_discharge_data_v3.csv`
6. Upload to Lakehouse: `Files/DI-925/IL_battery_discharge_data_v3.csv`

**Expected output:**
- Rows: ~285,600 (595 sites × 12 months × 24 hours × 2 weekday types)
- Columns: Month, Year, Hour, Weekdays, OEM_Site_ID, Battery_OEM, Avg_Battery_Discharge_Wh, Avg_Battery_Charge_Wh, Avg_Battery_SOC_Percent, Avg_Grid_Export_Wh, Avg_Grid_Import_Wh, Avg_Solar_Production_Wh, Day_Count
- **Note:** NO AR_Site_ID yet (will be added in Python)

---

### **STEP 3: Run Python Join Script** ⏳ TODO

**File:** `IL_Join_AR_SiteID_and_Account.py`

**Prerequisites:**
- ✅ `IL_AR_SiteID_Mapping.csv.csv` uploaded to Lakehouse
- ✅ `IL_account_mapping.csv` uploaded to Lakehouse
- ⏳ `IL_battery_discharge_data_v3.csv` uploaded to Lakehouse (from Step 2)

**How to execute:**
1. Open Fabric Notebook
2. Create new Python cell
3. Copy/paste the entire `IL_Join_AR_SiteID_and_Account.py` script
4. **IMPORTANT:** Update the file path in line 27 if needed:
   ```python
   battery_data_path = "Files/DI-925/IL_battery_discharge_data_v3.csv"
   ```
5. Run the cell
6. Wait for completion (~2-3 minutes)

**Expected output:**
- File: `IL_sites_battery_discharge_data_v3.csv`
- Rows: Same as input (~285,600)
- Columns: Month, Year, Hour, Weekdays, **AR_Site_ID**, Battery_OEM, OEM_Site_ID, Avg_Battery_Discharge_Wh, Avg_Battery_Charge_Wh, Avg_Battery_SOC_Percent, Avg_Grid_Export_Wh, Avg_Grid_Import_Wh, Avg_Solar_Production_Wh, Day_Count, **Account_Number**

---

## 📊 FINAL OUTPUT STRUCTURE

### **File:** `IL_sites_battery_discharge_data_v3.csv`

| Column | Example | Description |
|--------|---------|-------------|
| Month | 3 | Month number (1-12) |
| Year | 2025 | Year |
| Hour | 14 | Hour of day (0-23) |
| Weekdays | "Yes" | "Yes" or "No" |
| **AR_Site_ID** | "4464147" | **Vendor's site ID** (SolarEdge, Tesla, etc.) |
| Battery_OEM | "SolarEdge" | Battery manufacturer |
| **OEM_Site_ID** | "400002025" | **Q.CELLS internal site ID** |
| Avg_Battery_Discharge_Wh | 1234.56 | Average discharge (nulls for out-of-range) |
| Avg_Battery_Charge_Wh | 987.65 | Average charge (nulls for out-of-range) |
| Avg_Battery_SOC_Percent | 75.5 | Average state of charge |
| Avg_Grid_Export_Wh | 543.21 | Average grid export (nulls for out-of-range) |
| Avg_Grid_Import_Wh | 234.56 | Average grid import (nulls for out-of-range) |
| Avg_Solar_Production_Wh | 3456.78 | Average solar production (nulls for out-of-range) |
| Day_Count | 28 | Number of days averaged |
| **Account_Number** | "APPTPO-2506753783" | Customer account number |

---

## ✅ VALIDATION CHECKLIST

After running the Python script, verify:

- [ ] Total rows match expected count (~285,600)
- [ ] All 595 sites present (`OEM_Site_ID.nunique() == 595`)
- [ ] All sites have AR_Site_ID (no nulls)
- [ ] All sites have Account_Number (no nulls)
- [ ] Negative values are null (check Avg_Battery_Discharge_Wh column)
- [ ] Date range: March 2025 - February 2026
- [ ] All 15 columns present

---

## 🔍 TROUBLESHOOTING

### **Issue: "File not found" error in Python script**
**Solution:** Update the file paths in the script:
- Line 27: `battery_data_path`
- Line 42: `ar_mapping_path`
- Line 57: `account_mapping_path`

### **Issue: Missing AR_Site_ID for some sites**
**Solution:** Check if those sites exist in `IL_AR_SiteID_Mapping.csv.csv`
- The script will show which sites are missing
- May need to re-run the AR mapping query

### **Issue: Missing Account_Number for some sites**
**Solution:** Check if those sites exist in `IL_account_mapping.csv`
- The script will show which sites are missing
- May need to get updated account mapping from client

---

## 📁 FILES CREATED/UPDATED

### **Queries:**
- ✅ `IL_AR_SiteID_Mapping_Simple.kql` - AR Site ID extraction query
- ✅ `IL_QUERY_v2.kql` - Updated with negative filtering (v3)

### **Python Scripts:**
- ✅ `IL_Join_AR_SiteID_and_Account.py` - Join AR Site ID + Account Number

### **Data Files:**
- ✅ `IL_AR_SiteID_Mapping.csv.csv` - AR Site ID mapping (595 rows)
- ✅ `IL_account_mapping.csv` - Account number mapping (596 rows)
- ⏳ `IL_battery_discharge_data_v3.csv` - Query output (to be created)
- ⏳ `IL_sites_battery_discharge_data_v3.csv` - Final output (to be created)

### **Documentation:**
- ✅ `IL_QUERY_v3_CHANGES.md` - Summary of query changes
- ✅ `Negative_Values_and_OEM_SiteID_Solution.md` - Business rules
- ✅ `Decision_Multiple_OEMs.md` - Multiple OEM handling decision
- ✅ `EXECUTION_GUIDE_v3.md` - This file

---

## 🚀 NEXT ACTIONS

**Immediate:**
1. ⏳ Run `IL_QUERY_v2.kql` in Fabric Eventhouse
2. ⏳ Upload output to Lakehouse
3. ⏳ Run `IL_Join_AR_SiteID_and_Account.py` in Fabric Notebook

**After IL is complete:**
4. ⏳ Create TX_AR_SiteID_Mapping query (same as IL)
5. ⏳ Update TX_QUERY_v2.kql with negative filtering
6. ⏳ Create TX Python join script

---

## 📞 CONTACTS

**Client:** Shuai Zhang  
**Technical Leads:** Juan, Sanjeev  
**Developer:** Jagan Mohan Reddy Murikinati

---

**Last Updated:** 2026-03-10  
**Version:** 3.0


# TX V3 - Clean Execution Checklist (From Scratch)

**Date:** 2026-03-10  
**Version:** V3 (with LAST OEM - Battery Inverter)  
**Status:** Ready to execute  
**Based on:** IL V3 successful implementation  

---

## ✅ **STEP 0: CLEAN UP** (5 minutes)

### **Delete from Lakehouse Files:**
Go to Lakehouse → Files → DI-925 folder

Delete ALL TX files:
- [ ] TX_battery_discharge_data_v3.csv
- [ ] TX_AR_SiteID_Mapping.csv (or .csv.csv)
- [ ] TX_final_result_v3_COMPLETE.csv (folder)
- [ ] Any other TX_* files

**KEEP:** `Files/TX_accounts_mapping` (in root Files/ folder) ✅

### **Delete from Lakehouse Tables:**
Go to Lakehouse → Tables

Delete these tables (if they exist):
- [ ] TX_battery_discharge_v3
- [ ] TX_AR_SiteID_Mapping
- [ ] TX_Account_Mapping

---

## ✅ **STEP 1: RUN MAIN BATTERY QUERY** (10 minutes)

### **Query:** `TX_QUERY_v3.kql`

**Actions:**
1. [ ] Open Fabric Eventhouse
2. [ ] Copy/paste entire `TX_QUERY_v3.kql` file
3. [ ] Run query ▶️ (takes ~10 minutes - 1,438 sites)
4. [ ] Wait for results (row count TBD)
5. [ ] Click "Export" → "Export to CSV"
6. [ ] Save as: `TX_battery_discharge_data_v3.csv`
7. [ ] Verify file size: ~20-30 MB (estimate)

**Expected Output:**
- **Rows:** TBD (depends on data availability)
- **Columns:** 13
- **Key columns:** Month, Year, Hour, Weekdays, OEM_Site_ID, Battery_OEM, energy metrics

---

## ✅ **STEP 2: RUN AR SITE ID MAPPING QUERY** (3 minutes)

### **Query:** `TX_AR_SiteID_Mapping_Simple.kql` (UPDATED - uses LAST OEM)

**Actions:**
1. [ ] In same Eventhouse
2. [ ] Copy/paste entire `TX_AR_SiteID_Mapping_Simple.kql` file
3. [ ] Run query ▶️ (takes ~2 minutes)
4. [ ] Wait for results (1,438 rows expected)
5. [ ] Click "Export" → "Export to CSV"
6. [ ] Save as: `TX_AR_SiteID_Mapping.csv`
7. [ ] Verify file size: ~70-100 KB

**Expected Output:**
- **Rows:** 1,438
- **Columns:** 2 (OEM_Site_ID, AR_Site_ID)
- **Key change:** AR_Site_ID now shows BATTERY inverter ID (last OEM)

**Example rows:**
```csv
OEM_Site_ID,AR_Site_ID
100002717,7c7ae118-9d0e-426a-9bfe-b125528ba689
400043020,962ae436-b29c-4c26-9302-b46c00a2e557
400010620,4477294
```

---

## ✅ **STEP 3: UPLOAD CSVs TO LAKEHOUSE** (3 minutes)

### **Upload Location:** `Files/DI-925/`

**Actions:**
1. [ ] Go to Fabric Lakehouse
2. [ ] Click "Files" in left navigation
3. [ ] Navigate to `DI-925` folder (create if doesn't exist)
4. [ ] Click "Upload" → "Upload files"
5. [ ] Upload `TX_battery_discharge_data_v3.csv`
6. [ ] Upload `TX_AR_SiteID_Mapping.csv`
7. [ ] Verify both files appear in DI-925 folder

**Verify:**
- [ ] `Files/DI-925/TX_battery_discharge_data_v3.csv` exists
- [ ] `Files/DI-925/TX_AR_SiteID_Mapping.csv` exists
- [ ] `Files/TX_accounts_mapping` exists (in root Files/)

---

## ✅ **STEP 4: RUN LOAD SCRIPT** (2 minutes)

### **Script:** `Load_TX_Results_to_Lakehouse_v3.py`

**Actions:**
1. [ ] Open Fabric Notebook
2. [ ] Create new Python cell
3. [ ] Copy/paste entire `Load_TX_Results_to_Lakehouse_v3.py`
4. [ ] Run cell ▶️
5. [ ] Wait for "✅ LOADING COMPLETE!"

**Expected Output:**
```
================================================================================
LOADING TX BATTERY DISCHARGE RESULTS V3 TO LAKEHOUSE
================================================================================

[1/3] Loading battery discharge data V3...
   ✓ Rows loaded: [TBD]
   ✓ Table created: TX_battery_discharge_v3

[2/3] Loading AR Site ID mapping...
   ✓ Rows loaded: 1,438
   ✓ Table created: TX_AR_SiteID_Mapping

[3/3] Loading account mapping...
   ✓ Rows loaded: [TBD]
   ✓ Table created: TX_Account_Mapping

================================================================================
VERIFICATION:
================================================================================

✅ Tables created:
   1. TX_battery_discharge_v3: [TBD] rows
   2. TX_AR_SiteID_Mapping: 1,438 rows
   3. TX_Account_Mapping: [TBD] rows

✅ LOADING COMPLETE!
```

**Verify:**
- [ ] All 3 tables created successfully
- [ ] Row counts match expected values
- [ ] No errors in output

---

## ✅ **STEP 5: RUN EXPORT SCRIPT** (3 minutes)

### **Script:** `Export_TX_Final_Results_v3.py`

**Actions:**
1. [ ] In same or new Fabric Notebook cell
2. [ ] Copy/paste entire `Export_TX_Final_Results_v3.py`
3. [ ] Run cell ▶️
4. [ ] Wait for "✅ ALL DONE!"

**Expected Output:**
```
================================================================================
EXPORTING TX FINAL RESULTS V3 - ALL ROWS
================================================================================

[1/4] Joining battery discharge V3 with AR Site ID and account mapping...
   ✓ Total rows: [TBD]
   ✓ Unique sites: [TBD]
   ✅ All sites have AR_Site_ID
   ✅ All sites have Account_Number

[2/4] Sample data (first 5 rows):
[Shows 15 columns including AR_Site_ID and Account_Number]

[3/4] Exporting to CSV...
   ✓ Exported to: Files/DI-925/TX_final_result_v3_COMPLETE.csv

[4/4] Verifying export...
   ✓ CSV file created: part-00000-xxx.csv
   ✓ File size: ~XX MB
   ✓ Rows in exported file: [TBD]
   ✅ SUCCESS! All rows exported correctly!

✅ ALL DONE!
```

**Verify:**
- [ ] All rows exported
- [ ] All sites have AR_Site_ID (100% coverage)
- [ ] All sites have Account_Number (check for warnings)
- [ ] File size reasonable

---

## ✅ **STEP 6: DOWNLOAD FINAL FILE** (2 minutes)

**Actions:**
1. [ ] Go to Lakehouse
2. [ ] Click "Files" in left navigation
3. [ ] Navigate to: `DI-925` → `TX_final_result_v3_COMPLETE.csv`
4. [ ] **You'll see a FOLDER** (not a file) - click into it
5. [ ] Find the CSV file (name starts with `part-00000-`)
6. [ ] Download the file
7. [ ] Rename to: `TX_sites_battery_discharge_data_v3_FINAL.csv`

**Verify Downloaded File:**
- [ ] File size: ~XX MB
- [ ] Open in Excel/text editor
- [ ] Check header row has 15 columns
- [ ] Check first data row has values in all columns
- [ ] Verify AR_Site_ID column has battery inverter IDs (not solar)

---

## 📊 **FINAL VALIDATION**

### **Before Delivering to Client:**

**File Checks:**
- [ ] File name: `TX_sites_battery_discharge_data_v3_FINAL.csv`
- [ ] Row count: [TBD] (plus 1 header)
- [ ] Column count: 15 columns
- [ ] File size: ~XX MB

**Data Checks:**
- [ ] All rows have AR_Site_ID (no blanks)
- [ ] All rows have Account_Number (or acceptable missing count)
- [ ] AR_Site_ID shows battery inverter IDs (check sites with multiple OEMs)
- [ ] Date range: March 2025 - February 2026
- [ ] Unique sites: [TBD]

**Column Order:**
1. Month
2. Year
3. Hour
4. Weekdays
5. AR_Site_ID ← Battery inverter ID
6. Battery_OEM
7. OEM_Site_ID ← Q.CELLS ID
8. Avg_Battery_Discharge_Wh
9. Avg_Battery_Charge_Wh
10. Avg_Battery_SOC_Percent
11. Avg_Grid_Export_Wh
12. Avg_Grid_Import_Wh
13. Avg_Solar_Production_Wh
14. Day_Count
15. Account_Number

---

## 🎯 **KEY CHANGES IN V3**

1. ✅ **Negative value filtering** - Values outside 0-7500 Wh → NULL
2. ✅ **AR_Site_ID = BATTERY inverter** - Uses LAST OEM (not first)
3. ✅ **OEM_Site_ID = Q.CELLS ID** - Internal site ID
4. ✅ **Account_Number included** - Customer account numbers

---

## 🔧 **IF SOMETHING GOES WRONG**

### **Issue: File not found error**
- Check file paths in Load script match uploaded file locations
- Verify `TX_accounts_mapping` exists in root `Files/` folder

### **Issue: Schema mismatch**
- Already handled with `.option("overwriteSchema", "true")`
- If still occurs, delete the table and re-run Load script

### **Issue: Missing AR_Site_ID**
- Verify AR mapping query ran successfully
- Check that AR mapping CSV was uploaded correctly
- Re-run Load script

### **Issue: Wrong AR_Site_ID (shows solar inverter)**
- Make sure you're using the UPDATED `TX_AR_SiteID_Mapping_Simple.kql`
- The query should use "LAST OEM" logic
- Re-run the AR mapping query

---

## ✅ **COMPLETION CHECKLIST**

- [ ] Step 0: Cleanup complete
- [ ] Step 1: Main query executed and CSV downloaded
- [ ] Step 2: AR mapping query executed and CSV downloaded
- [ ] Step 3: Both CSVs uploaded to Lakehouse
- [ ] Step 4: Load script executed successfully
- [ ] Step 5: Export script executed successfully
- [ ] Step 6: Final file downloaded and renamed
- [ ] Final validation passed
- [ ] File ready for client delivery

---

**Total Time:** ~25 minutes  
**Status:** ✅ Ready to execute  
**Next:** Start with Step 0 (Cleanup)


# IL V3 Execution Steps - Following Old Pattern

## 📋 **TWO-SCRIPT APPROACH (Like V2)**

---

## ✅ **STEP 1: Run Load Script** (2 minutes)

### **Script:** `Load_IL_Results_to_Lakehouse_v3.py`

**What it does:**
- Loads 3 CSV files to Lakehouse **TABLES**:
  1. `IL_battery_discharge_v3` (from KQL query output)
  2. `IL_AR_SiteID_Mapping` (AR Site ID mapping)
  3. `IL_account_mapping` (Account numbers)

**How to run:**
1. Open Fabric Notebook
2. Create new Python cell
3. Copy/paste entire `Load_IL_Results_to_Lakehouse_v3.py`
4. Run it ▶️
5. Wait for "✅ LOADING COMPLETE!"

**Expected output:**
```
✅ Tables created:
   1. IL_battery_discharge_v3: 162,517 rows
   2. IL_AR_SiteID_Mapping: 595 rows
   3. IL_account_mapping: 596 rows
```

---

## ✅ **STEP 2: Run Export Script** (3 minutes)

### **Script:** `Export_IL_Final_Results_v3.py`

**What it does:**
- Joins the 3 tables using SQL
- Adds AR_Site_ID column
- Adds Account_Number column
- Exports final CSV to Lakehouse Files

**How to run:**
1. In same Fabric Notebook (or new cell)
2. Copy/paste entire `Export_IL_Final_Results_v3.py`
3. Run it ▶️
4. Wait for "✅ ALL DONE!"

**Expected output:**
```
✓ Total rows: 162,517
✓ Unique sites: 524
✅ All sites have AR_Site_ID
✅ All sites have Account_Number
✅ SUCCESS! All rows exported correctly!
```

---

## ✅ **STEP 3: Download Final File** (1 minute)

1. Go to Lakehouse
2. Click "Files" in left navigation
3. Navigate to: `DI-925` → `IL_final_result_v3_COMPLETE.csv`
4. **You'll see a FOLDER** (not a file)
5. Click into the folder
6. Download the `.csv` file (name starts with `part-`)
7. Rename it to: `IL_sites_battery_discharge_data_v3_FINAL.csv`

---

## 📊 **FINAL FILE STRUCTURE:**

**File:** `IL_sites_battery_discharge_data_v3_FINAL.csv`

**Columns (15 total):**
1. Month
2. Year
3. Hour
4. Weekdays
5. **AR_Site_ID** ← Vendor's site ID (e.g., "4464147")
6. Battery_OEM
7. **OEM_Site_ID** ← Q.CELLS site ID (e.g., "400002025")
8. Avg_Battery_Discharge_Wh ← Nulls for values outside 0-7500
9. Avg_Battery_Charge_Wh ← Nulls for values outside 0-7500
10. Avg_Battery_SOC_Percent
11. Avg_Grid_Export_Wh ← Nulls for values outside 0-7500
12. Avg_Grid_Import_Wh ← Nulls for values outside 0-7500
13. Avg_Solar_Production_Wh ← Nulls for values outside 0-7500
14. Day_Count
15. **Account_Number** ← Customer account (e.g., "APPTPO-2506753783")

---

## 🔍 **TROUBLESHOOTING:**

### **Issue: "File not found" for account mapping**

**Solution:** Update line 67 in `Load_IL_Results_to_Lakehouse_v3.py`:

Try these paths in order:
```python
# Option 1 (default):
"Files/IL_account_mapping.csv"

# Option 2:
"Files/DI-925/IL_account_mapping.csv"

# Option 3 (check your actual path):
"Files/YOUR_ACTUAL_PATH/IL_account_mapping.csv"
```

---

## ✅ **FILES NEEDED IN LAKEHOUSE:**

Before running, make sure these files exist:

- [ ] `Files/DI-925/IL_battery_discharge_data_v3.csv` ← From KQL query
- [ ] `Files/DI-925/IL_AR_SiteID_Mapping.csv.csv` ← From AR mapping query
- [ ] `Files/IL_account_mapping.csv` ← Account mapping (check path!)

---

## 📝 **COMPARISON WITH OLD APPROACH:**

| Step | V2 (Old) | V3 (New) |
|------|----------|----------|
| **Load Script** | `Load_IL_Results_to_Lakehouse_v2.py` | `Load_IL_Results_to_Lakehouse_v3.py` |
| **Export Script** | `Export_IL_Final_Results_v2.py` | `Export_IL_Final_Results_v3.py` |
| **Tables Created** | 2 (battery + account) | 3 (battery + AR mapping + account) |
| **Final File** | `IL_final_result_v2_COMPLETE.csv` | `IL_final_result_v3_COMPLETE.csv` |

**Same pattern, just updated for V3 changes!** ✅

---

**Created:** 2026-03-10  
**Author:** Jagan Murikinati


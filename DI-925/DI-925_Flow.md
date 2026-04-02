# DI-925: Complete Workflow Documentation

## 📋 Overview
Extract and analyze battery discharge patterns for IL PJM VPP sites (March 2025 - Feb 2026)

---

## 🔄 Complete Workflow

### **Step 1: Extract Data from Fabric Eventhouse**

**Tool:** Microsoft Fabric Eventhouse (Production Workspace - Read-only)

**File:** `IL_QUERY.kql`

**Actions:**
1. Open Fabric Eventhouse in Production workspace
2. Copy `IL_QUERY.kql` content
3. Paste into KQL query editor
4. Run query (queries 595 IL sites from `silverCommDataSite` table)
5. Wait for results (~161K rows from 524 sites with data)
6. Export results to CSV
7. Download CSV file (e.g., `IL_battery_discharge_data.csv`)

**Output:** Raw battery discharge data (without Account Numbers)

---

### **Step 2: Upload Files to Lakehouse**

**Tool:** Microsoft Fabric Lakehouse

**Files to Upload:**
1. `IL_battery_discharge_data.csv` (query results from Step 1)
2. `IL_account_mapping.csv` (AR Site ID → Account Number mapping)

**Upload Location:** `Files/DI-925/` folder in Lakehouse

**Actions:**
1. Navigate to Lakehouse → Files
2. Create folder: `DI-925`
3. Upload both CSV files to this folder

---

### **Step 3: Load Query Results to Lakehouse Table**

**Tool:** Fabric Notebook (PySpark)

**File:** `Load_IL_Results_to_Lakehouse.py`

**What it does:**
- Reads `IL_battery_discharge_data.csv` from Files folder
- Fixes data types (converts strings to int/double)
- Handles NULL values and "NaN" strings
- Cleans Year column (removes comma separators)
- Saves to lakehouse table: `IL_battery_discharge`

**Actions:**
1. Open Fabric Notebook
2. Copy `Load_IL_Results_to_Lakehouse.py` script
3. Run the script
4. Verify: ~161K rows loaded successfully

**Output:** Lakehouse table `IL_battery_discharge` (without Account Numbers)

---

### **Step 4: Load Account Mapping to Lakehouse Table**

**Tool:** Fabric Notebook (PySpark)

**Manual Step (or create script):**
```python
# Load account mapping CSV to table
df_mapping = spark.read.csv(
    "Files/DI-925/IL_account_mapping.csv",
    header=True,
    inferSchema=True
)

df_mapping.write.mode("overwrite").saveAsTable("IL_account_mapping")
```

**Actions:**
1. Run above code in Fabric Notebook
2. Verify: 595 rows loaded (one per site)

**Output:** Lakehouse table `IL_account_mapping`

---

### **Step 5: Join Data and Export Final Results**

**Tool:** Fabric Notebook (PySpark)

**File:** `Export_IL_Final_Results.py`

**What it does:**
- Joins `IL_battery_discharge` with `IL_account_mapping` (LEFT JOIN on AR_Site_ID)
- Adds Account_Number column to results
- Sorts by Year, Month, AR_Site_ID, Weekdays, Hour
- Exports to CSV in Files folder

**Actions:**
1. Open Fabric Notebook
2. Copy `Export_IL_Final_Results.py` script
3. Run the script
4. Navigate to: Files → DI-925 → IL_final_result_COMPLETE.csv (folder)
5. Download the CSV file (name starts with `part-`)
6. Rename to: `IL_battery_discharge_data.csv`

**Output:** Final CSV with all columns including Account_Number

---

## 📊 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: Fabric Eventhouse (Production)                         │
│ ─────────────────────────────────────────────────────────────── │
│ IL_QUERY.kql → silverCommDataSite table                         │
│ ↓                                                                │
│ IL_battery_discharge_data.csv (161K rows, NO Account Number)   │
└─────────────────────────────────────────────────────────────────┘
                          ↓ Download & Upload
┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: Lakehouse Files                                         │
│ ─────────────────────────────────────────────────────────────── │
│ Files/DI-925/IL_battery_discharge_data.csv                      │
│ Files/DI-925/IL_account_mapping.csv                             │
└─────────────────────────────────────────────────────────────────┘
                          ↓ Load to Tables
┌─────────────────────────────────────────────────────────────────┐
│ STEP 3 & 4: Lakehouse Tables                                    │
│ ─────────────────────────────────────────────────────────────── │
│ Load_IL_Results_to_Lakehouse.py                                 │
│ ↓                                                                │
│ Table: IL_battery_discharge (161K rows)                         │
│ Table: IL_account_mapping (595 rows)                            │
└─────────────────────────────────────────────────────────────────┘
                          ↓ Join & Export
┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: Final Export                                            │
│ ─────────────────────────────────────────────────────────────── │
│ Export_IL_Final_Results.py                                      │
│ ↓                                                                │
│ LEFT JOIN on AR_Site_ID                                         │
│ ↓                                                                │
│ Files/DI-925/IL_final_result_COMPLETE.csv/part-*.csv            │
│ ↓ Download & Rename                                             │
│ IL_battery_discharge_data.csv (FINAL - with Account Numbers)    │
└─────────────────────────────────────────────────────────────────┘
                          ↓ Share with Client
┌─────────────────────────────────────────────────────────────────┐
│ DELIVERABLE: Sent to Shuai Zhang                                │
│ ─────────────────────────────────────────────────────────────── │
│ IL_battery_discharge_data.csv                                   │
│ - 161,751 rows                                                  │
│ - 524 unique sites                                              │
│ - 15 columns (including Account_Number)                         │
│ - Time period: March 2025 - Feb 2026                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Key Files

| File | Purpose | Location |
|------|---------|----------|
| `IL_QUERY.kql` | Extract data from Fabric | Run in Eventhouse |
| `IL_account_mapping.csv` | Site ID → Account Number mapping | Upload to Lakehouse |
| `Load_IL_Results_to_Lakehouse.py` | Load CSV to table | Run in Notebook |
| `Export_IL_Final_Results.py` | Join & export final results | Run in Notebook |
| `IL_battery_discharge_data.csv` | Final deliverable | Download from Lakehouse |

---

## 🎯 Final Output Columns

1. Month (3-12, 1-2)
2. Year (2025, 2026)
3. Hour (0-23 UTC)
4. Weekdays (Yes/No)
5. AR_Site_ID
6. **Account_Number** ← Added via join
7. Battery_OEM
8. OEM_Site_ID
9. Avg_Battery_Discharge_Wh
10. Avg_Battery_Charge_Wh
11. Avg_Battery_SOC_Percent
12. Avg_Grid_Export_Wh
13. Avg_Grid_Import_Wh
14. Avg_Solar_Production_Wh
15. Day_Count

---

## ✅ Success Metrics

- ✅ 161,751 rows exported
- ✅ 524 unique sites (88.1% of 595 enrolled sites)
- ✅ All sites have Account_Number (via LEFT JOIN)
- ✅ 12 months of data (March 2025 - Feb 2026)
- ✅ Hourly aggregations for weekdays and weekends

---

**Author:** Jagan Murikinati  
**Date:** March 2026  
**Ticket:** DI-925


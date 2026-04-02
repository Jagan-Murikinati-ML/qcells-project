# DI-925 Version 2: Next Steps Guide

**Current Status:** ✅ V2 Query executed successfully  
**Output File:** `IL_sites_battery_discharge_data_v2.csv` (161,783 rows)

---

## 🎯 **What You Need to Do Now**

Follow these steps to complete the V2 workflow and deliver the final dataset to Shuai.

---

## **STEP 1: Upload V2 CSV to Lakehouse** 📤

### **Actions:**
1. Open **Microsoft Fabric Lakehouse**
2. Navigate to **Files** → **DI-925** folder
3. **Upload** the file: `IL_sites_battery_discharge_data_v2.csv`

### **Verification:**
- File should appear in `Files/DI-925/` directory
- File size: ~10-15 MB
- Rows: 161,783

---

## **STEP 2: Load V2 Data to Lakehouse Table** 🗄️

### **Actions:**
1. Open a **Fabric Notebook** in your lakehouse
2. Copy the script: `Load_IL_Results_to_Lakehouse_v2.py`
3. Paste into a new notebook cell
4. **Run the cell**

### **What it does:**
- Reads `IL_sites_battery_discharge_data_v2.csv`
- Fixes data types (Year, Month, Hour, numeric columns)
- Handles NULL values
- Creates table: `IL_battery_discharge_v2`

### **Expected Output:**
```
✓ Rows read from CSV: 161,783
✓ Rows after transformation: 161,783
✓ Table created: IL_battery_discharge_v2
✅ SUCCESS! All rows saved correctly!
```

### **Verification:**
- Table `IL_battery_discharge_v2` should exist in lakehouse
- Row count: 161,783
- Unique sites: 524

---

## **STEP 3: Verify Account Mapping Table Exists** ✅

### **Check if table exists:**
Run this in Fabric Notebook:
```python
# Check if IL_account_mapping table exists
spark.sql("SHOW TABLES").show()
```

### **If table DOES NOT exist:**
Run this to create it:
```python
# Load account mapping CSV to table
df_mapping = spark.read.csv(
    "Files/DI-925/IL_account_mapping.csv",
    header=True,
    inferSchema=True
)

df_mapping.write.mode("overwrite").saveAsTable("IL_account_mapping")
print(f"✓ Loaded {df_mapping.count()} account mappings")
```

### **Expected:**
- Table `IL_account_mapping` exists
- Row count: 595 (one per site)

---

## **STEP 4: Join and Export Final Results** 📊

### **Actions:**
1. In the same **Fabric Notebook**
2. Copy the script: `Export_IL_Final_Results_v2.py`
3. Paste into a new notebook cell
4. **Run the cell**

### **What it does:**
- Joins `IL_battery_discharge_v2` with `IL_account_mapping`
- Adds `Account_Number` column
- Exports to: `Files/DI-925/IL_final_result_v2_COMPLETE.csv/`

### **Expected Output:**
```
✓ Total rows: 161,783
✓ Unique sites: 524
✓ CSV file created: part-00000-xxxxx.csv
✅ SUCCESS! All 161,783 rows exported correctly!
```

---

## **STEP 5: Download Final CSV** ⬇️

### **Actions:**
1. In Fabric Lakehouse, navigate to: **Files** → **DI-925** → **IL_final_result_v2_COMPLETE.csv**
2. You'll see a **folder** (not a file)
3. Click into the folder
4. Find the CSV file (name starts with `part-00000-`)
5. **Download** the file
6. **Rename** it to: `IL_battery_discharge_data_v2_FINAL.csv`

### **Verification:**
- File size: ~10-15 MB
- Row count: 161,783 (plus 1 header row)
- Columns: 15 (including Account_Number)

---

## **STEP 6: Validate Final Output** ✅

### **Check the final CSV has all required columns:**

| # | Column Name | Source |
|---|-------------|--------|
| 1 | Month | Query |
| 2 | Year | Query |
| 3 | Hour | Query (Central Time) |
| 4 | Weekdays | Query |
| 5 | AR_Site_ID | Query |
| 6 | **Account_Number** | **Join** |
| 7 | Battery_OEM | Query |
| 8 | OEM_Site_ID | Query |
| 9 | Avg_Battery_Discharge_Wh | Query |
| 10 | Avg_Battery_Charge_Wh | Query |
| 11 | Avg_Battery_SOC_Percent | Query (hour-beginning) |
| 12 | Avg_Grid_Export_Wh | Query |
| 13 | Avg_Grid_Import_Wh | Query |
| 14 | Avg_Solar_Production_Wh | Query |
| 15 | Day_Count | Query |

### **Quick validation checks:**
```python
import pandas as pd

df = pd.read_csv("IL_battery_discharge_data_v2_FINAL.csv")

print(f"Total rows: {len(df):,}")
print(f"Unique sites: {df['AR_Site_ID'].nunique()}")
print(f"Columns: {list(df.columns)}")
print(f"Hour range: {df['Hour'].min()} - {df['Hour'].max()}")
print(f"Month range: {df['Month'].min()} - {df['Month'].max()}")
print(f"Sites with Account_Number: {df['Account_Number'].notna().sum()}")
```

**Expected:**
- Total rows: 161,783
- Unique sites: 524
- Hour range: 0 - 23
- Month range: 3 - 12, 1 - 2
- Sites with Account_Number: 161,783 (all rows)

---

## **STEP 7: Prepare Delivery to Shuai** 📧

### **Files to share:**

1. **IL_battery_discharge_data_v2_FINAL.csv** - Main deliverable
2. **DI-925_Requirements_Analysis_v2.md** - Analysis document
3. **negitive_discharge_count_req_2.csv** - Negative values analysis
4. **IL_QUERY_v2.kql** - Updated query (for reference)

### **Email summary:**

```
Subject: DI-925 - Version 2 Dataset Ready (Central Time + Hour-Beginning SOC)

Hi Shuai,

I've completed Version 2 of the IL dataset with the requested changes:

✅ Timezone: All hours now in Central Time (CT) with DST handling
✅ SOC: Hour-beginning values (earliest reading in each hour)
✅ Same aggregation methodology (sum per hour → average across days)

Dataset Summary:
- Total rows: 161,783
- Unique sites: 524 (88.1% of 595 enrolled sites)
- Time period: March 2025 - February 2026
- All 15 required columns included

Attached:
1. IL_battery_discharge_data_v2_FINAL.csv (main deliverable)
2. Analysis document with negative values investigation
3. Updated KQL query for reference

Please review and let me know if you need any adjustments.

Best regards,
Jagan
```

---

## 📊 **Key Differences: V1 vs V2**

| Aspect | V1 | V2 |
|--------|----|----|
| **Timezone** | UTC | Central Time (CT) |
| **DST Handling** | None | Mar 9 - Nov 2 = UTC-5, else UTC-6 |
| **SOC Calculation** | Avg within hour | Hour-beginning value |
| **Hour 0 in V1** | 00:00 UTC | - |
| **Hour 0 in V2** | - | 00:00 CT (6 hours later) |

---

## ⏱️ **Estimated Time**

- Step 1 (Upload): 2 minutes
- Step 2 (Load to table): 5 minutes
- Step 3 (Verify mapping): 2 minutes
- Step 4 (Export): 5 minutes
- Step 5 (Download): 2 minutes
- Step 6 (Validate): 3 minutes
- Step 7 (Prepare email): 5 minutes

**Total: ~25 minutes** ⚡

---

## 🚀 **You're Almost Done!**

Just follow these 7 steps and you'll have the final V2 dataset ready to deliver to Shuai!

**Start with Step 1 now!** 👍


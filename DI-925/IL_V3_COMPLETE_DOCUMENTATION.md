# Illinois (IL) V3 Battery Telemetry - Complete Technical Documentation

**Project:** DI-925 - IL PJM and TX ERS VPP Strategy  
**Version:** V3  
**Date:** 2026-03-10  
**Author:** Jagan Murikinati  

---

## 📋 **TABLE OF CONTENTS**

1. [Overview](#overview)
2. [V3 Changes Summary](#v3-changes-summary)
3. [Architecture & Workflow](#architecture--workflow)
4. [KQL Queries](#kql-queries)
5. [Python Scripts](#python-scripts)
6. [Execution Guide](#execution-guide)
7. [Output File Structure](#output-file-structure)
8. [Troubleshooting](#troubleshooting)

---

## 📊 **OVERVIEW**

### **Purpose**
Generate hourly battery telemetry data for 595 Illinois sites participating in the PJM VPP program, with:
- Negative value filtering (0-7500 Wh valid range)
- Vendor site IDs (AR_Site_ID) instead of internal IDs
- Customer account numbers
- Central Time (CT) timestamps
- Hour-beginning State of Charge (SOC)

### **Data Sources**
- **silverCommDataSite** - Battery telemetry data (Azure Data Explorer)
- **silverAdtPropertyEventsV2** - Vendor site ID mapping (Azure Data Explorer)
- **IL_accounts_mapping** - Customer account numbers (Lakehouse Files)

### **Output**
- **File:** `IL_sites_battery_discharge_data_v3_FINAL.csv`
- **Rows:** ~162,517 (524 sites with data)
- **Columns:** 15
- **Size:** ~19 MB

---

## 🔄 **V3 CHANGES SUMMARY**

### **What Changed from V2 to V3?**

| Change | V2 | V3 | Reason |
|--------|----|----|--------|
| **Negative Values** | Included | Filtered (0-7500 Wh) | Client requirement |
| **AR_Site_ID** | Same as OEM_Site_ID | Vendor's actual site ID | Client requirement |
| **OEM_Site_ID** | assetId | siteId | Clarification |
| **Data Cleaning** | None | Values outside range → NULL | Data quality |
| **Mapping Process** | None | Separate AR mapping query | New requirement |

### **Key Improvements**
1. ✅ **Data Quality:** Invalid values (negative, >7500 Wh) set to NULL
2. ✅ **Correct IDs:** AR_Site_ID now shows vendor's ID (e.g., SolarEdge ID "4477294")
3. ✅ **Clear Separation:** OEM_Site_ID = Q.CELLS ID, AR_Site_ID = Vendor ID
4. ✅ **Account Numbers:** Customer account numbers included

---

## 🏗️ **ARCHITECTURE & WORKFLOW**

### **High-Level Process**

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: DATA EXTRACTION (Azure Data Explorer - KQL)            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Query 1: IL_QUERY_v2.kql                                      │
│  ├─ Input: silverCommDataSite (595 IL sites)                   │
│  ├─ Filter: 0-7500 Wh range (negatives → NULL)                 │
│  ├─ Transform: UTC → Central Time                              │
│  ├─ Aggregate: Hourly averages                                 │
│  └─ Output: IL_battery_discharge_data_v3.csv                   │
│            (162,517 rows, 13 columns)                           │
│                                                                 │
│  Query 2: IL_AR_SiteID_Mapping_Simple.kql                      │
│  ├─ Input: silverAdtPropertyEventsV2 (595 IL sites)            │
│  ├─ Extract: oemInfo.0.oemSiteId (vendor IDs)                  │
│  └─ Output: IL_AR_SiteID_Mapping.csv.csv                       │
│            (595 rows, 2 columns)                                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: UPLOAD TO LAKEHOUSE (Manual)                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Files uploaded to Fabric Lakehouse:                            │
│  ├─ Files/DI-925/IL_battery_discharge_data_v3.csv              │
│  ├─ Files/DI-925/IL_AR_SiteID_Mapping.csv.csv                  │
│  └─ Files/IL_accounts_mapping (already exists)                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: LOAD TO TABLES (Python Script 1)                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Script: Load_IL_Results_to_Lakehouse_v3.py                    │
│  ├─ Read 3 CSV files from Lakehouse Files                      │
│  ├─ Fix data types (Year, Month, Hour, numeric columns)        │
│  ├─ Create 3 Lakehouse tables:                                 │
│  │  ├─ IL_battery_discharge_v3 (162,517 rows)                  │
│  │  ├─ IL_AR_SiteID_Mapping (595 rows)                         │
│  │  └─ IL_Account_Mapping (595 rows)                           │
│  └─ Validate row counts                                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: JOIN & EXPORT (Python Script 2)                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Script: Export_IL_Final_Results_v3.py                         │
│  ├─ Join 3 tables using Spark SQL:                             │
│  │  ├─ IL_battery_discharge_v3 (base)                          │
│  │  ├─ LEFT JOIN IL_AR_SiteID_Mapping (add AR_Site_ID)         │
│  │  └─ LEFT JOIN IL_Account_Mapping (add Account_Number)       │
│  ├─ Validate: Check for missing values                         │
│  ├─ Export to CSV: Files/DI-925/IL_final_result_v3_COMPLETE.csv│
│  └─ Verify: Row count matches                                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: DOWNLOAD & DELIVER (Manual)                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ├─ Navigate to Lakehouse Files                                │
│  ├─ Download: part-00000-xxx.csv                               │
│  ├─ Rename: IL_sites_battery_discharge_data_v3_FINAL.csv       │
│  └─ Deliver to client                                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📝 **KQL QUERIES**

### **Query 1: Main Battery Telemetry Query**

**File:** `IL_QUERY_v2.kql`

#### **Purpose**
Extract hourly battery telemetry data for 595 IL sites with negative value filtering.

#### **Key Features**
1. **Time Period:** March 2025 - February 2026 (12 months)
2. **Time Zone Conversion:** UTC → Central Time (handles DST)
3. **Negative Value Filtering:** Values outside 0-7500 Wh → NULL
4. **SOC Calculation:** Hour-beginning (earliest reading in each hour)
5. **Aggregation:** Two-level (hourly per day, then average across days)

#### **Input**
- **Table:** `silverCommDataSite`
- **Sites:** 595 IL sites (hardcoded list)
- **Date Range:** 2025-03-01 to 2026-02-28

#### **Output Columns (13)**

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| Month | int | Month number (1-12) | 3 |
| Year | int | Year | 2025 |
| Hour | int | Hour in Central Time (0-23) | 14 |
| Weekdays | string | "Yes" or "No" | "Yes" |
| OEM_Site_ID | string | Q.CELLS internal site ID | "400000225" |
| Battery_OEM | string | Battery manufacturer | "solaredge" |
| Avg_Battery_Discharge_Wh | double | Average hourly discharge (filtered) | 464.0 |
| Avg_Battery_Charge_Wh | double | Average hourly charge (filtered) | 0.0 |
| Avg_Battery_SOC_Percent | double | Average hour-beginning SOC | 8.73 |
| Avg_Grid_Export_Wh | double | Average hourly grid export (filtered) | 0.0 |
| Avg_Grid_Import_Wh | double | Average hourly grid import (filtered) | 677.0 |
| Avg_Solar_Production_Wh | double | Average hourly solar production (filtered) | 0.0 |
| Day_Count | int | Number of days averaged | 2 |

#### **Critical Code Sections**

**1. Negative Value Filtering (Lines 98-102)**
```kql
Hourly_Discharge = sum(iff(battery_200_IncWhExp < 0 or battery_200_IncWhExp > 7500,
                           real(null),
                           battery_200_IncWhExp)),
```
- **Logic:** If value < 0 OR value > 7500, set to NULL; otherwise use actual value
- **Applied to:** All 5 energy metrics (discharge, charge, grid export/import, solar)

**2. Central Time Conversion (Lines 82-86)**
```kql
LocalTimestamp = case(
    sourceTimestamp >= dstStart and sourceTimestamp < dstEnd,
        sourceTimestamp - 5h,  // CDT (UTC-5)
    sourceTimestamp - 6h       // CST (UTC-6)
)
```
- **DST Start:** March 9, 2025 at 2:00 AM CT
- **DST End:** November 2, 2025 at 2:00 AM CT

**3. Hour-Beginning SOC (Line 104)**
```kql
arg_min(MinuteOfHour, battery_713_SoC)
```
- **Logic:** Get SOC value from the earliest reading in each hour
- **Reason:** More representative of battery state at hour start

---

### **Query 2: AR Site ID Mapping**

**File:** `IL_AR_SiteID_Mapping_Simple.kql`

#### **Purpose**
Map Q.CELLS internal site IDs to vendor's actual site IDs.

#### **Key Features**
1. **Source:** `silverAdtPropertyEventsV2` table
2. **Extraction:** Uses `oemInfo.0.oemSiteId` (primary OEM only)
3. **Sites:** Same 595 IL sites as main query

#### **Input**
- **Table:** `silverAdtPropertyEventsV2`
- **Sites:** 595 IL sites (same list as main query)

#### **Output Columns (2)**

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| OEM_Site_ID | string | Q.CELLS internal site ID | "400000225" |
| AR_Site_ID | string | Vendor's site ID (SolarEdge, Tesla, etc.) | "4477294" |

#### **Code**
```kql
let ilSites = dynamic([...595 sites...]);

silverAdtPropertyEventsV2
| where siteId in (ilSites)
| where isnotnull(oemInfo) and array_length(oemInfo) > 0
| extend AR_Site_ID = tostring(oemInfo[0].oemSiteId)
| where isnotnull(AR_Site_ID) and AR_Site_ID != ""
| summarize arg_max(sourceTimestamp, AR_Site_ID) by OEM_Site_ID = tostring(siteId)
| project OEM_Site_ID, AR_Site_ID
| order by OEM_Site_ID asc
```

**Key Points:**
- Uses `oemInfo[0]` (first/primary OEM only)
- `arg_max` gets the latest AR_Site_ID if multiple values exist
- Filters out null/empty AR_Site_IDs

---

## 🐍 **PYTHON SCRIPTS**

### **Script 1: Load CSVs to Lakehouse Tables**

**File:** `Load_IL_Results_to_Lakehouse_v3.py`

#### **Purpose**
Load 3 CSV files from Lakehouse Files into Lakehouse Tables for SQL joining.

#### **Workflow**

```
┌─────────────────────────────────────────────────────────────┐
│ INPUT: 3 CSV Files in Lakehouse Files                      │
├─────────────────────────────────────────────────────────────┤
│ 1. Files/DI-925/IL_battery_discharge_data_v3.csv           │
│ 2. Files/DI-925/IL_AR_SiteID_Mapping.csv                   │
│ 3. Files/IL_accounts_mapping                               │
└─────────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────────┐
│ PROCESSING                                                  │
├─────────────────────────────────────────────────────────────┤
│ For each CSV:                                               │
│ 1. Read CSV with Spark                                     │
│ 2. Fix data types (Year, Month, Hour, numeric columns)     │
│ 3. Handle "NaN" strings → NULL                             │
│ 4. Save as Lakehouse table                                 │
│ 5. Validate row count                                      │
└─────────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────────┐
│ OUTPUT: 3 Lakehouse Tables                                  │
├─────────────────────────────────────────────────────────────┤
│ 1. IL_battery_discharge_v3 (162,517 rows)                  │
│ 2. IL_AR_SiteID_Mapping (595 rows)                         │
│ 3. IL_Account_Mapping (595 rows)                           │
└─────────────────────────────────────────────────────────────┘
```

#### **Key Code Sections**

**1. Data Type Fixing**
```python
# Fix Year column - remove comma separator
df = df.withColumn("Year", regexp_replace(col("Year"), ",", "").cast("int"))

# Fix numeric columns - replace "NaN" with NULL
for col_name in numeric_cols:
    df = df.withColumn(
        col_name,
        when(col(col_name) == "NaN", None)
        .otherwise(col(col_name).cast("double"))
    )
```

**2. Schema Overwrite**
```python
# Save to table with schema overwrite (handles previous versions)
df_account.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("IL_Account_Mapping")
```
- **Why needed:** Previous table versions may have different schemas
- **Effect:** Completely replaces old table structure

**3. Column Renaming**
```python
# Rename column to match (account file uses AR_Site_ID but contains OEM_Site_ID values)
df_account = df_account.withColumnRenamed("AR_Site_ID", "OEM_Site_ID")
```
- **Reason:** Account mapping file has wrong column name
- **Fix:** Rename to correct name for joining

#### **Validation**
- Row count verification after each load
- Sample data display for visual inspection
- Null count checks on key columns

---

### **Script 2: Join Tables and Export Final CSV**

**File:** `Export_IL_Final_Results_v3.py`

#### **Purpose**
Join 3 Lakehouse tables and export final CSV with all 15 columns.

#### **Workflow**

```
┌─────────────────────────────────────────────────────────────┐
│ INPUT: 3 Lakehouse Tables                                   │
├─────────────────────────────────────────────────────────────┤
│ 1. IL_battery_discharge_v3 (162,517 rows, 13 cols)         │
│ 2. IL_AR_SiteID_Mapping (595 rows, 2 cols)                 │
│ 3. IL_Account_Mapping (595 rows, 2 cols)                   │
└─────────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────────┐
│ PROCESSING: Spark SQL Join                                  │
├─────────────────────────────────────────────────────────────┤
│ SELECT                                                      │
│     b.Month, b.Year, b.Hour, b.Weekdays,                    │
│     ar.AR_Site_ID,          ← Added from mapping            │
│     b.Battery_OEM, b.OEM_Site_ID,                           │
│     b.Avg_Battery_Discharge_Wh, ...                         │
│     acc.Account_Number      ← Added from mapping            │
│ FROM IL_battery_discharge_v3 b                              │
│ LEFT JOIN IL_AR_SiteID_Mapping ar                           │
│     ON b.OEM_Site_ID = ar.OEM_Site_ID                       │
│ LEFT JOIN IL_Account_Mapping acc                            │
│     ON b.OEM_Site_ID = acc.OEM_Site_ID                      │
│ ORDER BY b.Year, b.Month, b.OEM_Site_ID, b.Weekdays, b.Hour │
└─────────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────────┐
│ OUTPUT: Final CSV File                                      │
├─────────────────────────────────────────────────────────────┤
│ Files/DI-925/IL_final_result_v3_COMPLETE.csv/               │
│ └─ part-00000-xxx.csv (162,517 rows, 15 cols, ~19 MB)      │
└─────────────────────────────────────────────────────────────┘
```

#### **Key Code Sections**

**1. SQL Join Query**
```python
final_df = spark.sql("""
    SELECT
        b.Month, b.Year, b.Hour, b.Weekdays,
        ar.AR_Site_ID,
        b.Battery_OEM, b.OEM_Site_ID,
        b.Avg_Battery_Discharge_Wh,
        b.Avg_Battery_Charge_Wh,
        b.Avg_Battery_SOC_Percent,
        b.Avg_Grid_Export_Wh,
        b.Avg_Grid_Import_Wh,
        b.Avg_Solar_Production_Wh,
        b.Day_Count,
        acc.Account_Number
    FROM IL_battery_discharge_v3 b
    LEFT JOIN IL_AR_SiteID_Mapping ar
        ON b.OEM_Site_ID = ar.OEM_Site_ID
    LEFT JOIN IL_Account_Mapping acc
        ON b.OEM_Site_ID = acc.OEM_Site_ID
    ORDER BY b.Year, b.Month, b.OEM_Site_ID, b.Weekdays, b.Hour
""")
```
- **Join Type:** LEFT JOIN (keeps all battery data even if mapping missing)
- **Join Key:** OEM_Site_ID (Q.CELLS internal ID)
- **Order:** Year → Month → Site → Weekday → Hour

**2. Missing Value Validation**
```python
missing_ar = final_df.filter(col("AR_Site_ID").isNull()).select("OEM_Site_ID").distinct().count()
missing_account = final_df.filter(col("Account_Number").isNull()).select("OEM_Site_ID").distinct().count()

if missing_ar > 0:
    print(f"   ⚠️  WARNING: {missing_ar} sites missing AR_Site_ID")
else:
    print(f"   ✅ All sites have AR_Site_ID")
```
- **Purpose:** Detect sites without AR_Site_ID or Account_Number
- **Expected:** 0 missing (all 524 sites should have both)

**3. Single CSV Export**
```python
final_df.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_path)
```
- **coalesce(1):** Combine all partitions into single CSV file
- **mode("overwrite"):** Replace existing file if present
- **option("header", "true"):** Include column headers

#### **Validation**
- Row count verification (should match input: 162,517)
- Missing value checks (AR_Site_ID, Account_Number)
- File size verification (~19 MB expected)
- Summary statistics by year

---

## 🚀 **EXECUTION GUIDE**

### **Prerequisites**
- Access to Azure Data Explorer (Fabric Eventhouse)
- Access to Fabric Lakehouse
- Fabric Notebook environment

### **Step-by-Step Execution**

#### **STEP 1: Execute KQL Queries** (10 minutes)

**1.1 Main Battery Telemetry Query**
1. Open Fabric Eventhouse
2. Copy/paste `IL_QUERY_v2.kql`
3. Run query (takes ~5 minutes)
4. Export results to CSV
5. Save as: `IL_battery_discharge_data_v3.csv`
6. Expected: ~162,517 rows

**1.2 AR Site ID Mapping Query**
1. In same Eventhouse
2. Copy/paste `IL_AR_SiteID_Mapping_Simple.kql`
3. Run query (takes ~1 minute)
4. Export results to CSV
5. Save as: `IL_AR_SiteID_Mapping.csv`
6. Expected: 595 rows

---

#### **STEP 2: Upload CSVs to Lakehouse** (5 minutes)

1. Go to Fabric Lakehouse
2. Click "Files" in left navigation
3. Navigate to `DI-925` folder (or create it)
4. Upload both CSV files:
   - `IL_battery_discharge_data_v3.csv`
   - `IL_AR_SiteID_Mapping.csv` (may have double .csv extension)
5. Verify `IL_accounts_mapping` exists in root `Files/` folder

---

#### **STEP 3: Run Load Script** (2 minutes)

1. Open Fabric Notebook
2. Create new Python cell
3. Copy/paste entire `Load_IL_Results_to_Lakehouse_v3.py`
4. Run cell ▶️
5. Wait for "✅ LOADING COMPLETE!"
6. Verify output:
   ```
   ✅ Tables created:
      1. IL_battery_discharge_v3: 162,517 rows
      2. IL_AR_SiteID_Mapping: 595 rows
      3. IL_Account_Mapping: 595 rows
   ```

---

#### **STEP 4: Run Export Script** (3 minutes)

1. In same or new Fabric Notebook cell
2. Copy/paste entire `Export_IL_Final_Results_v3.py`
3. Run cell ▶️
4. Wait for "✅ ALL DONE!"
5. Verify output:
   ```
   ✓ Total rows: 162,517
   ✓ Unique sites: 524
   ✅ All sites have AR_Site_ID
   ✅ All sites have Account_Number
   ✅ SUCCESS! All 162,517 rows exported correctly!
   ```

---

#### **STEP 5: Download Final File** (2 minutes)

1. Go to Lakehouse
2. Click "Files" in left navigation
3. Navigate to: `DI-925` → `IL_final_result_v3_COMPLETE.csv`
4. **You'll see a FOLDER** (not a file) - click into it
5. Download the CSV file (name starts with `part-00000-`)
6. Rename to: `IL_sites_battery_discharge_data_v3_FINAL.csv`
7. Verify file size: ~19 MB
8. Verify row count: 162,517 rows (plus 1 header)

---

## 📊 **OUTPUT FILE STRUCTURE**

### **Final Deliverable**

**File:** `IL_sites_battery_discharge_data_v3_FINAL.csv`

**Specifications:**
- **Rows:** 162,517 (data rows) + 1 (header)
- **Columns:** 15
- **Size:** ~19 MB
- **Format:** CSV with header
- **Encoding:** UTF-8

### **Column Definitions**

| # | Column Name | Data Type | Description | Example | Null Allowed |
|---|-------------|-----------|-------------|---------|--------------|
| 1 | Month | Integer | Month number (1-12) | 3 | No |
| 2 | Year | Integer | Year | 2025 | No |
| 3 | Hour | Integer | Hour in Central Time (0-23) | 14 | No |
| 4 | Weekdays | String | "Yes" (Mon-Fri) or "No" (Sat-Sun) | "Yes" | No |
| 5 | **AR_Site_ID** | String | **Vendor's site ID** (SolarEdge, Tesla, etc.) | "4477294" | No |
| 6 | Battery_OEM | String | Battery manufacturer | "solaredge" | No |
| 7 | **OEM_Site_ID** | String | **Q.CELLS internal site ID** | "400000225" | No |
| 8 | Avg_Battery_Discharge_Wh | Double | Average hourly discharge (0-7500 Wh) | 464.0 | Yes* |
| 9 | Avg_Battery_Charge_Wh | Double | Average hourly charge (0-7500 Wh) | 0.0 | Yes* |
| 10 | Avg_Battery_SOC_Percent | Double | Average hour-beginning SOC (0-100%) | 8.73 | Yes |
| 11 | Avg_Grid_Export_Wh | Double | Average hourly grid export (0-7500 Wh) | 0.0 | Yes* |
| 12 | Avg_Grid_Import_Wh | Double | Average hourly grid import (0-7500 Wh) | 677.0 | Yes* |
| 13 | Avg_Solar_Production_Wh | Double | Average hourly solar production (0-7500 Wh) | 0.0 | Yes* |
| 14 | Day_Count | Integer | Number of days averaged | 2 | No |
| 15 | **Account_Number** | String | **Customer account number** | "APPTPO-2409318223" | No |

**Notes:**
- *Columns 8, 9, 11, 12, 13: NULL if original value was < 0 or > 7500 Wh
- All 524 sites have both AR_Site_ID and Account_Number (100% coverage)

### **Sample Data**

```csv
Month,Year,Hour,Weekdays,AR_Site_ID,Battery_OEM,OEM_Site_ID,Avg_Battery_Discharge_Wh,Avg_Battery_Charge_Wh,Avg_Battery_SOC_Percent,Avg_Grid_Export_Wh,Avg_Grid_Import_Wh,Avg_Solar_Production_Wh,Day_Count,Account_Number
3,2025,0,No,4477294,solaredge,400000225,464.0,0.0,8.72829922,0.0,0.0,0.0,2,APPTPO-2409318223
3,2025,1,No,4477294,solaredge,400000225,121.0,0.0,3.0411569700000003,0.0,0.0,0.0,2,APPTPO-2409318223
3,2025,2,No,4477294,solaredge,400000225,0.0,0.0,3.13363072,0.0,0.0,0.0,2,APPTPO-2409318223
```

---

## 🔧 **TROUBLESHOOTING**

### **Common Issues**

#### **Issue 1: "File not found" for account mapping**

**Error:**
```
AnalysisException: [PATH_NOT_FOUND] Path does not exist:
abfss://.../Files/DI-925/IL_account_mapping.csv
```

**Solution:**
The account mapping file is in root `Files/` folder, not `DI-925/` subfolder.

Update line 82 in `Load_IL_Results_to_Lakehouse_v3.py`:
```python
df_account = spark.read.csv("Files/IL_accounts_mapping", header=True, inferSchema=True)
```

**Note:** File name is `IL_accounts_mapping` (plural, no .csv extension)

---

#### **Issue 2: Schema mismatch error**

**Error:**
```
AnalysisException: [_LEGACY_ERROR_TEMP_DELTA_0007] A schema mismatch detected
```

**Solution:**
Add `.option("overwriteSchema", "true")` when saving table:
```python
df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("TableName")
```

This is already included in the V3 scripts.

---

#### **Issue 3: Year column has commas**

**Symptom:**
Year shows as "2,025" instead of "2025"

**Solution:**
The Load script already handles this:
```python
df = df.withColumn("Year", regexp_replace(col("Year"), ",", "").cast("int"))
```

Make sure you're running the Load script before the Export script.

---

#### **Issue 4: Missing AR_Site_ID or Account_Number**

**Symptom:**
Export script shows warnings like:
```
⚠️  WARNING: 71 sites missing AR_Site_ID
```

**Possible Causes:**
1. AR mapping CSV not uploaded correctly
2. Account mapping file path incorrect
3. Sites in battery data not in mapping files

**Solution:**
1. Verify all 3 CSV files are uploaded to Lakehouse
2. Check file paths in Load script match actual locations
3. Re-run Load script to recreate tables
4. Check that mapping files contain all 595 sites

---

### **Validation Checklist**

Before delivering to client, verify:

- [ ] **Row count:** 162,517 rows (plus header)
- [ ] **Column count:** 15 columns
- [ ] **File size:** ~19 MB
- [ ] **AR_Site_ID:** All rows have values (no NULLs)
- [ ] **Account_Number:** All rows have values (no NULLs)
- [ ] **Date range:** March 2025 - February 2026
- [ ] **Sites:** 524 unique sites
- [ ] **Negative values:** Filtered (should see NULLs in energy columns)
- [ ] **Time zone:** Hours in Central Time (0-23)
- [ ] **File name:** `IL_sites_battery_discharge_data_v3_FINAL.csv`

---

## 📚 **APPENDIX**

### **File Inventory**

| File | Type | Purpose | Location |
|------|------|---------|----------|
| `IL_QUERY_v2.kql` | KQL | Main battery telemetry query | Local |
| `IL_AR_SiteID_Mapping_Simple.kql` | KQL | AR Site ID mapping query | Local |
| `Load_IL_Results_to_Lakehouse_v3.py` | Python | Load CSVs to tables | Local |
| `Export_IL_Final_Results_v3.py` | Python | Join tables and export | Local |
| `IL_battery_discharge_data_v3.csv` | CSV | Query output (intermediate) | Lakehouse Files |
| `IL_AR_SiteID_Mapping.csv.csv` | CSV | AR mapping (intermediate) | Lakehouse Files |
| `IL_accounts_mapping` | CSV | Account mapping (input) | Lakehouse Files |
| `IL_sites_battery_discharge_data_v3_FINAL.csv` | CSV | Final deliverable | Download |

---

### **Key Terminology**

| Term | Definition |
|------|------------|
| **AR_Site_ID** | Vendor's actual site ID (e.g., SolarEdge ID "4477294") |
| **OEM_Site_ID** | Q.CELLS internal site ID (e.g., "400000225") |
| **Account_Number** | Customer account number (e.g., "APPTPO-2409318223") |
| **Central Time (CT)** | CST (UTC-6) or CDT (UTC-5) depending on DST |
| **Hour-beginning SOC** | SOC value from earliest reading in each hour |
| **Negative value filtering** | Setting values < 0 or > 7500 Wh to NULL |
| **Lakehouse** | Microsoft Fabric data storage (Files + Tables) |
| **Eventhouse** | Microsoft Fabric Azure Data Explorer instance |

---

### **Contact & Support**

**Project Owner:** Jagan Murikinati
**Date Created:** 2026-03-10
**Version:** V3
**Status:** ✅ Complete and Tested

---

**END OF DOCUMENTATION**


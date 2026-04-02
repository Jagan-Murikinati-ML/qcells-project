"""
IL Battery Discharge Data - Join AR Site ID and Account Number
================================================================
Purpose: Join the battery discharge data with:
    1. AR Site ID mapping (vendor IDs)
    2. Account Number mapping

Date: 2026-03-10
Author: Jagan Mohan Reddy Murikinati
"""

import pandas as pd
from pyspark.sql import SparkSession

# ============================================================================
# STEP 1: Initialize Spark Session
# ============================================================================
print("Initializing Spark session...")
spark = SparkSession.builder.appName("IL_AR_SiteID_Account_Join").getOrCreate()

# ============================================================================
# STEP 2: Load Battery Discharge Data (from KQL query output)
# ============================================================================
print("\n" + "="*80)
print("STEP 2: Loading battery discharge data...")
print("="*80)

# TODO: Update this path to your actual file in Lakehouse
battery_data_path = "Files/DI-925/IL_battery_discharge_data_v3.csv"

try:
    df_battery = spark.read.csv(battery_data_path, header=True, inferSchema=True)
    print(f"✅ Loaded battery discharge data: {df_battery.count()} rows")
    print(f"   Columns: {df_battery.columns}")
    df_battery.show(5)
except Exception as e:
    print(f"❌ Error loading battery data: {e}")
    print(f"   Please update the path: {battery_data_path}")
    raise

# ============================================================================
# STEP 3: Load AR Site ID Mapping
# ============================================================================
print("\n" + "="*80)
print("STEP 3: Loading AR Site ID mapping...")
print("="*80)

ar_mapping_path = "Files/DI-925/IL_AR_SiteID_Mapping.csv.csv"

try:
    df_ar_mapping = spark.read.csv(ar_mapping_path, header=True, inferSchema=True)
    print(f"✅ Loaded AR Site ID mapping: {df_ar_mapping.count()} rows")
    print(f"   Columns: {df_ar_mapping.columns}")
    df_ar_mapping.show(5)
except Exception as e:
    print(f"❌ Error loading AR mapping: {e}")
    print(f"   Please verify the file exists at: {ar_mapping_path}")
    raise

# ============================================================================
# STEP 4: Load Account Number Mapping
# ============================================================================
print("\n" + "="*80)
print("STEP 4: Loading account number mapping...")
print("="*80)

# Try different possible paths for the account mapping file
# Option 1: In DI-925 subfolder
# account_mapping_path = "Files/DI-925/IL_account_mapping.csv"

# Option 2: Directly in Files folder (most common)
account_mapping_path = "Files/IL_account_mapping.csv"

# Option 3: If you uploaded it with a different name, update here
# account_mapping_path = "Files/YOUR_ACTUAL_FILENAME.csv"

try:
    df_account = spark.read.csv(account_mapping_path, header=True, inferSchema=True)
    print(f"✅ Loaded account mapping: {df_account.count()} rows")
    print(f"   Columns: {df_account.columns}")
    
    # IMPORTANT: The account mapping file uses AR_Site_ID as the column name,
    # but it actually contains OEM_Site_ID values (Q.CELLS site IDs)
    # We need to rename it for the join
    df_account = df_account.withColumnRenamed("AR_Site_ID", "OEM_Site_ID")
    print(f"   ⚠️  Renamed 'AR_Site_ID' → 'OEM_Site_ID' for correct join")
    df_account.show(5)
except Exception as e:
    print(f"❌ Error loading account mapping: {e}")
    print(f"   Please verify the file exists at: {account_mapping_path}")
    raise

# ============================================================================
# STEP 5: Join Battery Data with AR Site ID Mapping
# ============================================================================
print("\n" + "="*80)
print("STEP 5: Joining battery data with AR Site ID mapping...")
print("="*80)

df_with_ar = df_battery.join(
    df_ar_mapping,
    on="OEM_Site_ID",
    how="left"  # Keep all battery data rows, even if no AR_Site_ID match
)

print(f"✅ Join complete: {df_with_ar.count()} rows")
print(f"   Columns: {df_with_ar.columns}")

# Check for missing AR_Site_ID values
missing_ar = df_with_ar.filter(df_with_ar.AR_Site_ID.isNull()).select("OEM_Site_ID").distinct()
missing_count = missing_ar.count()
if missing_count > 0:
    print(f"   ⚠️  WARNING: {missing_count} sites missing AR_Site_ID:")
    missing_ar.show(10)
else:
    print(f"   ✅ All sites have AR_Site_ID!")

# ============================================================================
# STEP 6: Join with Account Number Mapping
# ============================================================================
print("\n" + "="*80)
print("STEP 6: Joining with account number mapping...")
print("="*80)

df_final = df_with_ar.join(
    df_account,
    on="OEM_Site_ID",
    how="left"  # Keep all rows, even if no account match
)

print(f"✅ Join complete: {df_final.count()} rows")
print(f"   Columns: {df_final.columns}")

# Check for missing Account_Number values
missing_account = df_final.filter(df_final.Account_Number.isNull()).select("OEM_Site_ID").distinct()
missing_count = missing_account.count()
if missing_count > 0:
    print(f"   ⚠️  WARNING: {missing_count} sites missing Account_Number:")
    missing_account.show(10)
else:
    print(f"   ✅ All sites have Account_Number!")

# ============================================================================
# STEP 7: Reorder Columns for Final Output
# ============================================================================
print("\n" + "="*80)
print("STEP 7: Reordering columns...")
print("="*80)

# Final column order (matching client's expected format)
final_columns = [
    "Month",
    "Year",
    "Hour",
    "Weekdays",
    "AR_Site_ID",           # Vendor's site ID (e.g., "4464147")
    "Battery_OEM",
    "OEM_Site_ID",          # Q.CELLS site ID (e.g., "400002025")
    "Avg_Battery_Discharge_Wh",
    "Avg_Battery_Charge_Wh",
    "Avg_Battery_SOC_Percent",
    "Avg_Grid_Export_Wh",
    "Avg_Grid_Import_Wh",
    "Avg_Solar_Production_Wh",
    "Day_Count",
    "Account_Number"
]

df_final = df_final.select(final_columns)

print(f"✅ Final column order:")
for i, col in enumerate(final_columns, 1):
    print(f"   {i:2d}. {col}")

# ============================================================================
# STEP 8: Show Sample Output
# ============================================================================
print("\n" + "="*80)
print("STEP 8: Sample output (first 10 rows):")
print("="*80)
df_final.show(10, truncate=False)

# ============================================================================
# STEP 9: Export to CSV
# ============================================================================
print("\n" + "="*80)
print("STEP 9: Exporting to CSV...")
print("="*80)

output_path = "Files/DI-925/IL_sites_battery_discharge_data_v3.csv"

# Convert to Pandas for easier CSV export
df_pandas = df_final.toPandas()

# Export to CSV
df_pandas.to_csv(output_path, index=False)

print(f"✅ Export complete!")
print(f"   File: {output_path}")
print(f"   Rows: {len(df_pandas)}")
print(f"   Columns: {len(df_pandas.columns)}")

# ============================================================================
# STEP 10: Summary Statistics
# ============================================================================
print("\n" + "="*80)
print("STEP 10: Summary Statistics")
print("="*80)

print(f"\n📊 Total Records: {len(df_pandas):,}")
print(f"📊 Unique Sites: {df_pandas['OEM_Site_ID'].nunique()}")
print(f"📊 Unique AR Site IDs: {df_pandas['AR_Site_ID'].nunique()}")
print(f"📊 Unique Accounts: {df_pandas['Account_Number'].nunique()}")
print(f"📊 Date Range: {df_pandas['Year'].min()}-{df_pandas['Month'].min():02d} to {df_pandas['Year'].max()}-{df_pandas['Month'].max():02d}")

print("\n✅ ALL DONE! Final dataset ready for delivery!")
print("="*80)


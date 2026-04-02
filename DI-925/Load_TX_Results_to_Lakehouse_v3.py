# ============================================================================
# Load TX Battery Discharge Results V3 to Lakehouse
# Purpose: Load 3 CSV files to Lakehouse tables for TX ERS VPP
# Author: Jagan Murikinati
# Date: 2026-03-10
# Ticket: DI-925
# ============================================================================

from pyspark.sql.functions import regexp_replace, col
from pyspark.sql.types import *

print("=" * 80)
print("LOADING TX BATTERY DISCHARGE RESULTS V3 TO LAKEHOUSE")
print("=" * 80)

# ============================================================================
# STEP 1: Load Battery Discharge Data V3
# ============================================================================

print("\n[1/3] Loading battery discharge data V3...")

df_battery = spark.read.csv(
    "Files/DI-925/TX_battery_discharge_data_v3.csv",
    header=True,
    inferSchema=False  # Read as strings first
)

# Fix Year column (remove commas if present)
df_battery = df_battery.withColumn("Year", regexp_replace(col("Year"), ",", "").cast("int"))

# Fix other numeric columns
df_battery = df_battery \
    .withColumn("Month", col("Month").cast("int")) \
    .withColumn("Hour", col("Hour").cast("int")) \
    .withColumn("Avg_Battery_Discharge_Wh", col("Avg_Battery_Discharge_Wh").cast("double")) \
    .withColumn("Avg_Battery_Charge_Wh", col("Avg_Battery_Charge_Wh").cast("double")) \
    .withColumn("Avg_Battery_SOC_Percent", col("Avg_Battery_SOC_Percent").cast("double")) \
    .withColumn("Avg_Grid_Export_Wh", col("Avg_Grid_Export_Wh").cast("double")) \
    .withColumn("Avg_Grid_Import_Wh", col("Avg_Grid_Import_Wh").cast("double")) \
    .withColumn("Avg_Solar_Production_Wh", col("Avg_Solar_Production_Wh").cast("double")) \
    .withColumn("Day_Count", col("Day_Count").cast("int"))

battery_count = df_battery.count()
print(f"   ✓ Rows loaded: {battery_count:,}")

# Write to Lakehouse table
df_battery.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("TX_battery_discharge_v3")
print(f"   ✓ Table created: TX_battery_discharge_v3")

# ============================================================================
# STEP 2: Load AR Site ID Mapping
# ============================================================================

print("\n[2/3] Loading AR Site ID mapping...")

df_ar = spark.read.csv(
    "Files/DI-925/TX_AR_SiteID_Mapping.csv",
    header=True,
    inferSchema=True
)

ar_count = df_ar.count()
print(f"   ✓ Rows loaded: {ar_count:,}")

# Write to Lakehouse table
df_ar.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("TX_AR_SiteID_Mapping")
print(f"   ✓ Table created: TX_AR_SiteID_Mapping")

# ============================================================================
# STEP 3: Load Account Mapping
# ============================================================================

print("\n[3/3] Loading account mapping...")

df_account = spark.read.csv(
    "Files/DI-925/TX_account_mapping.csv",  # Updated path - file is in DI-925 folder
    header=True,
    inferSchema=True
)

account_count = df_account.count()
print(f"   ✓ Rows loaded: {account_count:,}")

# Rename column to match (account file uses AR_Site_ID but contains OEM_Site_ID values)
df_account = df_account.withColumnRenamed("AR_Site_ID", "OEM_Site_ID")

# Save to table (with schema overwrite to handle any previous versions)
df_account.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("TX_Account_Mapping")
print(f"   ✓ Table created: TX_Account_Mapping")

# ============================================================================
# VERIFICATION
# ============================================================================

print("\n" + "=" * 80)
print("VERIFICATION:")
print("=" * 80)

print("\n✅ Tables created:")
print(f"   1. TX_battery_discharge_v3: {battery_count:,} rows")
print(f"   2. TX_AR_SiteID_Mapping: {ar_count:,} rows")
print(f"   3. TX_Account_Mapping: {account_count:,} rows")

print("\n✅ LOADING COMPLETE!")
print("=" * 80)
print("\nNext step: Run Export_TX_Final_Results_v3.py")
print("=" * 80)

# ============================================================================
# NOTES:
# - TX_battery_discharge_v3: Main telemetry data with OEM_Site_ID
# - TX_AR_SiteID_Mapping: Maps OEM_Site_ID → AR_Site_ID (battery inverter)
# - TX_Account_Mapping: Maps OEM_Site_ID → Account_Number
# ============================================================================


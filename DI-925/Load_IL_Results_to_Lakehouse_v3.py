# ============================================================================
# Load IL Battery Discharge Results to Lakehouse - VERSION 3
# Purpose: Load V3 CSV with negative value filtering + AR Site ID mapping
# Author: Jagan Murikinati
# Date: 2026-03-10
# ============================================================================

from pyspark.sql.functions import regexp_replace, col, when
from pyspark.sql.types import *

print("=" * 80)
print("LOADING IL BATTERY DISCHARGE RESULTS V3 TO LAKEHOUSE")
print("=" * 80)

# ============================================================================
# STEP 1: Load Battery Discharge Data (from KQL query)
# ============================================================================
print("\n[1/3] Loading battery discharge data V3...")

df_battery = spark.read.csv(
    "Files/DI-925/IL_battery_discharge_data_v3.csv",
    header=True,
    inferSchema=False,  # Read all as strings first
    quote='"',
    escape='"',
    mode="PERMISSIVE"
)

# Fix data types
df_battery = df_battery.withColumn("Year", regexp_replace(col("Year"), ",", "").cast("int"))
df_battery = df_battery.withColumn("Month", col("Month").cast("int"))
df_battery = df_battery.withColumn("Hour", col("Hour").cast("int"))
df_battery = df_battery.withColumn("Day_Count", col("Day_Count").cast("int"))

# Fix numeric columns
numeric_cols = [
    "Avg_Battery_Discharge_Wh",
    "Avg_Battery_Charge_Wh",
    "Avg_Battery_SOC_Percent",
    "Avg_Grid_Export_Wh",
    "Avg_Grid_Import_Wh",
    "Avg_Solar_Production_Wh"
]

for col_name in numeric_cols:
    df_battery = df_battery.withColumn(
        col_name,
        when(col(col_name) == "NaN", None)
        .otherwise(col(col_name).cast("double"))
    )

battery_count = df_battery.count()
print(f"   ✓ Rows loaded: {battery_count:,}")

# Save to table
df_battery.write.mode("overwrite").saveAsTable("IL_battery_discharge_v3")
print("   ✓ Table created: IL_battery_discharge_v3")

# ============================================================================
# STEP 2: Load AR Site ID Mapping
# ============================================================================
print("\n[2/3] Loading AR Site ID mapping...")

df_ar_mapping = spark.read.csv(
    "Files/DI-925/IL_AR_SiteID_Mapping.csv",
    header=True,
    inferSchema=True
)

ar_count = df_ar_mapping.count()
print(f"   ✓ Rows loaded: {ar_count:,}")

# Save to table
df_ar_mapping.write.mode("overwrite").saveAsTable("IL_AR_SiteID_Mapping")
print("   ✓ Table created: IL_AR_SiteID_Mapping")

# ============================================================================
# STEP 3: Load Account Mapping
# ============================================================================
print("\n[3/3] Loading account mapping...")

df_account = spark.read.csv(
    "Files/IL_accounts_mapping",  # Correct path - it's a folder in root Files/
    header=True,
    inferSchema=True
)

account_count = df_account.count()
print(f"   ✓ Rows loaded: {account_count:,}")

# Rename column to match (account file uses AR_Site_ID but contains OEM_Site_ID values)
df_account = df_account.withColumnRenamed("AR_Site_ID", "OEM_Site_ID")

# Save to table (with schema overwrite to handle any previous versions)
df_account.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("IL_Account_Mapping")
print("   ✓ Table created: IL_Account_Mapping")

# ============================================================================
# VERIFICATION
# ============================================================================
print("\n" + "=" * 80)
print("VERIFICATION:")
print("=" * 80)

print("\n✅ Tables created:")
print(f"   1. IL_battery_discharge_v3: {battery_count:,} rows")
print(f"   2. IL_AR_SiteID_Mapping: {ar_count:,} rows")
print(f"   3. IL_account_mapping: {account_count:,} rows")

print("\n📊 Sample from IL_battery_discharge_v3:")
spark.sql("SELECT * FROM IL_battery_discharge_v3 LIMIT 5").show(truncate=False)

print("\n📊 Sample from IL_AR_SiteID_Mapping:")
spark.sql("SELECT * FROM IL_AR_SiteID_Mapping LIMIT 5").show(truncate=False)

print("\n📊 Sample from IL_account_mapping:")
spark.sql("SELECT * FROM IL_account_mapping LIMIT 5").show(truncate=False)

print("\n" + "=" * 80)
print("✅ LOADING COMPLETE!")
print("=" * 80)
print("\nNEXT STEP:")
print("Run: Export_IL_Final_Results_v3.py")
print("=" * 80)


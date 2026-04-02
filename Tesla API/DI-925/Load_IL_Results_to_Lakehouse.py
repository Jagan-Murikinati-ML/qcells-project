# ============================================================================
# Load IL Battery Discharge Results to Lakehouse
# Purpose: Properly load CSV with correct parsing and data type handling
# Author: Jagan Murikinati
# Date: 2026-03-03
# ============================================================================

from pyspark.sql.functions import regexp_replace, col, when
from pyspark.sql.types import *

print("=" * 80)
print("LOADING IL BATTERY DISCHARGE RESULTS TO LAKEHOUSE")
print("=" * 80)

# Step 0: List available files
print("\n[0/5] Checking available files in lakehouse...")
try:
    files = mssparkutils.fs.ls("Files/")
    print(f"   ✓ Found {len(files)} files/folders in Files directory:")
    for f in files[:10]:  # Show first 10
        print(f"      - {f.name}")

    # Look for CSV files
    csv_files = [f for f in files if f.name.endswith('.csv')]
    if csv_files:
        print(f"\n   ✓ Found {len(csv_files)} CSV files:")
        for f in csv_files:
            print(f"      - {f.name}")
    else:
        print("\n   ⚠️  No CSV files found! Please upload IL_battery_discharge.csv first.")
except Exception as e:
    print(f"   ⚠️  Error listing files: {e}")

# Step 1: Read CSV with proper settings
print("\n[1/5] Reading CSV file...")

df = spark.read.csv(
    "Files/DI-925/IL_battery_discharge_data.csv",
    header=True,
    inferSchema=False,  # Read all as strings first to avoid parsing issues
    quote='"',          # Handle quoted fields
    escape='"',         # Handle escaped quotes
    multiLine=False,    # Each row is one line
    mode="PERMISSIVE"   # Don't skip malformed rows
)

initial_count = df.count()
print(f"   ✓ Rows read from CSV: {initial_count:,}")
print(f"   ℹ️  Note: Row count depends on data availability (two-level aggregation)")

# Step 2: Fix data types
print("\n[2/5] Fixing data types...")

# Fix Year column - remove comma separator
df = df.withColumn("Year", regexp_replace(col("Year"), ",", "").cast("int"))

# Fix Month and Hour
df = df.withColumn("Month", col("Month").cast("int"))
df = df.withColumn("Hour", col("Hour").cast("int"))

# Weekdays stays as string
# AR_Site_ID stays as string
# Battery_OEM stays as string
# OEM_Site_ID stays as string

# Fix numeric columns - replace "NaN" with NULL
numeric_cols = [
    "Avg_Battery_Discharge_Wh",
    "Avg_Battery_Charge_Wh",
    "Avg_Battery_SOC_Percent",
    "Avg_Grid_Export_Wh",
    "Avg_Grid_Import_Wh",
    "Avg_Solar_Production_Wh"
]

for col_name in numeric_cols:
    df = df.withColumn(
        col_name,
        when(col(col_name) == "NaN", None)
        .otherwise(col(col_name).cast("double"))
    )

# Fix Day_Count (NEW - not Record_Count!)
df = df.withColumn("Day_Count", col("Day_Count").cast("int"))

print("   ✓ Data types fixed")

# Step 3: Validate data
print("\n[3/5] Validating data...")

final_count = df.count()
print(f"   ✓ Rows after transformation: {final_count:,}")

if final_count != initial_count:
    print(f"   ⚠️  WARNING: Lost {initial_count - final_count:,} rows during transformation!")
else:
    print(f"   ✅ No rows lost during transformation")

# Check for nulls in key columns
from pyspark.sql.functions import sum as spark_sum

null_checks = df.select(
    [col(c).isNull().cast("int").alias(c) for c in ["Month", "Year", "Hour", "AR_Site_ID"]]
).agg(*[spark_sum(c).alias(c) for c in ["Month", "Year", "Hour", "AR_Site_ID"]])

print("\n   Null counts in key columns:")
for row in null_checks.collect():
    for col_name in ["Month", "Year", "Hour", "AR_Site_ID"]:
        print(f"      {col_name}: {row[col_name]}")

# Step 4: Save to table
print("\n[4/5] Saving to lakehouse table...")

df.write.mode("overwrite").saveAsTable("IL_battery_discharge")

print("   ✓ Table created: IL_battery_discharge")

# Step 5: Verify saved table
print("\n[5/5] Verifying saved table...")

saved_df = spark.sql("SELECT * FROM IL_battery_discharge")
saved_count = saved_df.count()

print(f"   ✓ Rows in saved table: {saved_count:,}")

if saved_count == 117493:
    print("   ✅ SUCCESS! All rows saved correctly!")
elif saved_count == initial_count:
    print("   ✅ All rows from CSV saved to table")
else:
    print(f"   ❌ ERROR: Expected {initial_count:,} rows but table has {saved_count:,}")

# Show sample data
print("\n" + "=" * 80)
print("SAMPLE DATA (First 5 rows):")
print("=" * 80)
saved_df.orderBy("AR_Site_ID", "Year", "Month", "Hour", "Weekdays").show(5, truncate=False)

print("\n" + "=" * 80)
print("SUMMARY STATISTICS:")
print("=" * 80)
spark.sql("""
    SELECT 
        COUNT(*) as Total_Rows,
        COUNT(DISTINCT AR_Site_ID) as Unique_Sites,
        MIN(Year) as Min_Year,
        MAX(Year) as Max_Year,
        MIN(Month) as Min_Month,
        MAX(Month) as Max_Month
    FROM IL_battery_discharge
""").show()

print("\n✅ LOADING COMPLETE!")
print("=" * 80)


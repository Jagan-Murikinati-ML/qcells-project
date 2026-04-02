# ============================================================================
# Export IL Final Results V3 - Complete Data with AR Site ID and Account Numbers
# Purpose: Export V3 results with negative value filtering and correct AR Site IDs
# Author: Jagan Murikinati
# Date: 2026-03-10
# ============================================================================

from pyspark.sql.functions import col

print("=" * 80)
print("EXPORTING IL FINAL RESULTS V3 - ALL ROWS")
print("=" * 80)

# Step 1: Join the tables using SQL
print("\n[1/4] Joining battery discharge V3 with AR Site ID and account mapping...")

final_df = spark.sql("""
    SELECT
        b.Month,
        b.Year,
        b.Hour,
        b.Weekdays,
        ar.AR_Site_ID,
        b.Battery_OEM,
        b.OEM_Site_ID,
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

row_count = final_df.count()
unique_sites = final_df.select("OEM_Site_ID").distinct().count()

print(f"   ✓ Total rows: {row_count:,}")
print(f"   ✓ Unique sites: {unique_sites:,}")

# Check for missing values
missing_ar = final_df.filter(col("AR_Site_ID").isNull()).select("OEM_Site_ID").distinct().count()
missing_account = final_df.filter(col("Account_Number").isNull()).select("OEM_Site_ID").distinct().count()

if missing_ar > 0:
    print(f"   ⚠️  WARNING: {missing_ar} sites missing AR_Site_ID")
else:
    print(f"   ✅ All sites have AR_Site_ID")

if missing_account > 0:
    print(f"   ⚠️  WARNING: {missing_account} sites missing Account_Number")
else:
    print(f"   ✅ All sites have Account_Number")

# Step 2: Show sample
print("\n[2/4] Sample data (first 5 rows):")
final_df.show(5, truncate=False)

# Step 3: Export to CSV in Files directory
print("\n[3/4] Exporting to CSV...")

output_path = "Files/DI-925/IL_final_result_v3_COMPLETE.csv"

# Use coalesce(1) to create a single CSV file (not multiple parts)
final_df.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_path)

print(f"   ✓ Exported to: {output_path}")

# Step 4: Verify export and find the actual CSV file
print("\n[4/4] Verifying export...")

files = mssparkutils.fs.ls(output_path)
csv_file = None

for f in files:
    if f.name.endswith('.csv'):
        csv_file = f.name
        size_mb = f.size / (1024 * 1024)
        print(f"   ✓ CSV file created: {f.name}")
        print(f"   ✓ File size: {size_mb:.2f} MB")
        
        # Verify row count in exported file
        exported_df = spark.read.csv(f"{output_path}/{f.name}", header=True)
        exported_count = exported_df.count()
        print(f"   ✓ Rows in exported file: {exported_count:,}")
        
        if exported_count == row_count:
            print(f"   ✅ SUCCESS! All {row_count:,} rows exported correctly!")
        else:
            print(f"   ❌ ERROR: Row count mismatch!")

print("\n" + "=" * 80)
print("EXPORT COMPLETE!")
print("=" * 80)
print("\nNEXT STEPS:")
print("1. Go to your lakehouse")
print("2. Click 'Files' in left navigation")
print("3. Navigate to: DI-925 → IL_final_result_v3_COMPLETE.csv")
print("4. You'll see a folder - click into it")
print("5. Download the .csv file (name starts with 'part-')")
print("6. Rename it to: IL_sites_battery_discharge_data_v3_FINAL.csv")
print("=" * 80)

# Summary statistics
print("\n" + "=" * 80)
print("SUMMARY STATISTICS:")
print("=" * 80)
final_df.groupBy("Year").agg(
    {"OEM_Site_ID": "count", "Avg_Battery_Discharge_Wh": "avg"}
).orderBy("Year").show()

print("\nSites with and without Account Numbers:")
final_df.groupBy(
    (final_df.Account_Number.isNotNull()).alias("Has_Account_Number")
).count().show()

print("\nSites with and without AR_Site_ID:")
final_df.groupBy(
    (final_df.AR_Site_ID.isNotNull()).alias("Has_AR_Site_ID")
).count().show()

print("\n" + "=" * 80)
print("V3 CHANGES SUMMARY:")
print("=" * 80)
print("✅ Negative value filtering applied (0-7500 Wh range)")
print("✅ AR_Site_ID now contains vendor's site ID (not Q.CELLS ID)")
print("✅ OEM_Site_ID contains Q.CELLS internal site ID")
print("✅ Account_Number joined from account mapping")
print("✅ Hours are in Central Time (CT) - NOT UTC")
print("✅ SOC values are hour-beginning (earliest reading in each hour)")
print("=" * 80)

print("\n✅ ALL DONE!")


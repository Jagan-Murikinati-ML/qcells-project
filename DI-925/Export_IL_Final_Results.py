# ============================================================================
# Export IL Final Results - Complete Data with Account Numbers
# Purpose: Export complete joined results (bypasses 1,000 row SQL display limit)
# Author: Jagan Murikinati
# Date: 2026-03-03
# Updated: For two-level aggregation with Day_Count
# ============================================================================

print("=" * 80)
print("EXPORTING IL FINAL RESULTS - ALL ROWS")
print("=" * 80)

# Step 1: Join the tables in Python (not SQL)
print("\n[1/4] Joining battery discharge with account mapping...")

final_df = spark.sql("""
    SELECT
        r.Month,
        r.Year,
        r.Hour,
        r.Weekdays,
        r.AR_Site_ID,
        m.Account_Number,
        r.Battery_OEM,
        r.OEM_Site_ID,
        r.Avg_Battery_Discharge_Wh,
        r.Avg_Battery_Charge_Wh,
        r.Avg_Battery_SOC_Percent,
        r.Avg_Grid_Export_Wh,
        r.Avg_Grid_Import_Wh,
        r.Avg_Solar_Production_Wh,
        r.Day_Count
    FROM IL_battery_discharge r
    LEFT JOIN IL_account_mapping m
        ON r.AR_Site_ID = m.AR_Site_ID
    ORDER BY r.Year, r.Month, r.AR_Site_ID, r.Weekdays, r.Hour
""")

row_count = final_df.count()
unique_sites = final_df.select("AR_Site_ID").distinct().count()

print(f"   ✓ Total rows: {row_count:,}")
print(f"   ✓ Unique sites: {unique_sites:,}")

# Step 2: Show sample
print("\n[2/4] Sample data (first 5 rows):")
final_df.show(5, truncate=False)

# Step 3: Export to CSV in Files directory
print("\n[3/4] Exporting to CSV...")

output_path = "Files/DI-925/IL_final_result_COMPLETE.csv"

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
print("3. Navigate to: DI-925 → IL_final_result_COMPLETE.csv")
print("4. You'll see a folder - click into it")
print("5. Download the .csv file (name starts with 'part-')")
print("6. Rename it to: IL_final_result.csv")
print("=" * 80)

# Summary statistics
print("\n" + "=" * 80)
print("SUMMARY STATISTICS:")
print("=" * 80)
final_df.groupBy("Year").agg(
    {"AR_Site_ID": "count", "Avg_Battery_Discharge_Wh": "avg"}
).orderBy("Year").show()

print("\nSites with and without Account Numbers:")
final_df.groupBy(
    (final_df.Account_Number.isNotNull()).alias("Has_Account_Number")
).count().show()

print("\n✅ ALL DONE!")


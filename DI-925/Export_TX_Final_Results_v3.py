# ============================================================================
# Export TX Final Results V3 - Complete Dataset
# Purpose: Join battery discharge, AR Site ID, and account mapping for TX ERS
# Author: Jagan Murikinati
# Date: 2026-03-10
# Ticket: DI-925
# ============================================================================

from pyspark.sql.functions import col

print("=" * 80)
print("EXPORTING TX FINAL RESULTS V3 - ALL ROWS")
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
    FROM TX_battery_discharge_v3 b
    LEFT JOIN TX_AR_SiteID_Mapping ar
        ON b.OEM_Site_ID = ar.OEM_Site_ID
    LEFT JOIN TX_Account_Mapping acc
        ON b.OEM_Site_ID = acc.OEM_Site_ID
    ORDER BY b.Year, b.Month, ar.AR_Site_ID, b.Hour, b.Weekdays
""")

total_rows = final_df.count()
unique_sites = final_df.select("OEM_Site_ID").distinct().count()

print(f"   ✓ Total rows: {total_rows:,}")
print(f"   ✓ Unique sites: {unique_sites}")

# Check for missing AR_Site_ID or Account_Number
missing_ar = final_df.filter(col("AR_Site_ID").isNull()).count()
missing_account = final_df.filter(col("Account_Number").isNull()).count()

if missing_ar > 0:
    print(f"   ⚠ WARNING: {missing_ar} rows missing AR_Site_ID")
else:
    print(f"   ✅ All sites have AR_Site_ID")

if missing_account > 0:
    print(f"   ⚠ WARNING: {missing_account} rows missing Account_Number")
else:
    print(f"   ✅ All sites have Account_Number")

# Step 2: Show sample data
print("\n[2/4] Sample data (first 5 rows):")
final_df.show(5, truncate=False)

# Step 3: Export to CSV
print("\n[3/4] Exporting to CSV...")

output_path = "Files/DI-925/TX_final_result_v3_COMPLETE.csv"

final_df.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_path)

print(f"   ✓ Exported to: {output_path}")

# Step 4: Verify export and find the actual CSV file
print("\n[4/4] Verifying export...")

files = mssparkutils.fs.ls(output_path)
csv_file = None

for f in files:
    if f.name.startswith("part-") and f.name.endswith(".csv"):
        csv_file = f.name
        size_mb = f.size / (1024 * 1024)
        print(f"   ✓ CSV file created: {f.name}")
        print(f"   ✓ File size: {size_mb:.2f} MB")
        
        # Verify row count in exported file
        exported_df = spark.read.csv(f"{output_path}/{f.name}", header=True)
        exported_count = exported_df.count()
        print(f"   ✓ Rows in exported file: {exported_count:,}")
        
        if exported_count == total_rows:
            print(f"   ✅ SUCCESS! All {total_rows:,} rows exported correctly!")
        else:
            print(f"   ⚠ WARNING: Row count mismatch! Expected {total_rows:,}, got {exported_count:,}")
        break

print("\n" + "=" * 80)
print("✅ ALL DONE!")
print("=" * 80)

print(f"""
NEXT STEPS:
1. Go to Lakehouse → Files → DI-925 → TX_final_result_v3_COMPLETE.csv
2. Click into the folder
3. Download the file: {csv_file if csv_file else 'part-*.csv'}
4. Rename to: TX_sites_battery_discharge_data_v3_FINAL.csv
5. Deliver to client!

FINAL OUTPUT SPECS:
- Rows: {total_rows:,}
- Columns: 15
- Unique sites: {unique_sites}
- File size: ~{size_mb:.2f} MB (if csv_file exists)
""")

print("=" * 80)

# ============================================================================
# OUTPUT COLUMNS (15 total):
# 1. Month
# 2. Year
# 3. Hour
# 4. Weekdays
# 5. AR_Site_ID (Battery inverter ID - LAST OEM)
# 6. Battery_OEM
# 7. OEM_Site_ID (Q.CELLS internal ID)
# 8. Avg_Battery_Discharge_Wh
# 9. Avg_Battery_Charge_Wh
# 10. Avg_Battery_SOC_Percent
# 11. Avg_Grid_Export_Wh
# 12. Avg_Grid_Import_Wh
# 13. Avg_Solar_Production_Wh
# 14. Day_Count
# 15. Account_Number
# ============================================================================


# ============================================================================
# Export TX Final Results with Account Numbers
# Purpose: Join battery discharge data with account mapping and export
# Author: Jagan Murikinati
# Date: 2026-03-03
# ============================================================================

print("=" * 80)
print("EXPORTING TX FINAL RESULTS WITH ACCOUNT NUMBERS")
print("=" * 80)

# Step 1: Read tables
print("\n[1/4] Reading tables from lakehouse...")

battery_df = spark.sql("SELECT * FROM TX_battery_discharge")
mapping_df = spark.sql("SELECT * FROM TX_account_mapping")

battery_count = battery_df.count()
mapping_count = mapping_df.count()

print(f"   ✓ Battery discharge records: {battery_count:,}")
print(f"   ✓ Account mappings: {mapping_count:,}")

# Step 2: Join tables
print("\n[2/4] Joining battery data with account mapping...")

final_df = battery_df.join(
    mapping_df,
    battery_df.AR_Site_ID == mapping_df.AR_Site_ID,
    "left"
).select(
    battery_df.Month,
    battery_df.Year,
    battery_df.Hour,
    battery_df.Weekdays,
    battery_df.AR_Site_ID,
    mapping_df.Account_Number,
    battery_df.Battery_OEM,
    battery_df.OEM_Site_ID,
    battery_df.Avg_Battery_Discharge_Wh,
    battery_df.Avg_Battery_Charge_Wh,
    battery_df.Avg_Battery_SOC_Percent,
    battery_df.Avg_Grid_Export_Wh,
    battery_df.Avg_Grid_Import_Wh,
    battery_df.Avg_Solar_Production_Wh,
    battery_df.Day_Count
)

# Sort chronologically: Year → Month → Site → Weekdays → Hour
final_df = final_df.orderBy("Year", "Month", "AR_Site_ID", "Weekdays", "Hour")

final_count = final_df.count()
print(f"   ✓ Final joined records: {final_count:,}")

if final_count != battery_count:
    print(f"   ⚠️  WARNING: Row count changed after join!")
else:
    print(f"   ✅ Row count matches - join successful!")

# Check for missing account numbers
null_accounts = final_df.filter(final_df.Account_Number.isNull()).count()
if null_accounts > 0:
    print(f"   ⚠️  WARNING: {null_accounts} rows have NULL Account_Number")
else:
    print(f"   ✅ All rows have Account Numbers")

# Step 3: Show sample
print("\n[3/4] Sample of final data:")
final_df.show(5, truncate=False)

# Step 4: Export to CSV
print("\n[4/4] Exporting to CSV...")

output_path = "Files/DI-925/TX_final_result_COMPLETE.csv"

# Use coalesce(1) to create single CSV file
final_df.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_path)

print(f"   ✓ Exported to: {output_path}")
print(f"   ✓ Total rows exported: {final_count:,}")

# Summary statistics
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
    FROM TX_battery_discharge
""").show()

# Sites by month
print("\nSites with data by month:")
spark.sql("""
    SELECT 
        Year,
        Month,
        COUNT(DISTINCT AR_Site_ID) as Unique_Sites,
        COUNT(*) as Total_Rows
    FROM TX_battery_discharge
    GROUP BY Year, Month
    ORDER BY Year, Month
""").show(12)

print("\n" + "=" * 80)
print("✅ TX FINAL RESULTS EXPORTED SUCCESSFULLY!")
print("=" * 80)
print(f"Output file: {output_path}")
print(f"Total rows: {final_count:,}")
print("=" * 80)
print("\nNext steps:")
print("1. Download the CSV from lakehouse Files folder")
print("2. Review the data")
print("3. Send to manager for validation")
print("=" * 80)


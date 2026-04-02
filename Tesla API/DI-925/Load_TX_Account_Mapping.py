# ============================================================================
# Load TX Account Mapping to Lakehouse
# Purpose: Load TX account mapping CSV to lakehouse table
# Author: Jagan Murikinati
# Date: 2026-03-03
# ============================================================================

print("=" * 80)
print("LOADING TX ACCOUNT MAPPING TO LAKEHOUSE")
print("=" * 80)

# Read the account mapping CSV from local DI-925 folder
# Note: You need to upload TX_account_mapping.csv to Files/DI-925/ first

print("\n[1/3] Reading TX_account_mapping.csv...")

df = spark.read.csv(
    "Files/DI-925/TX_account_mapping.csv",
    header=True,
    inferSchema=True
)

row_count = df.count()
print(f"   ✓ Rows read: {row_count:,}")

# Show sample
print("\n[2/3] Sample data:")
df.show(5, truncate=False)

# Save as table
print("\n[3/3] Saving to lakehouse table...")

spark.sql("DROP TABLE IF EXISTS TX_account_mapping")
df.write.mode("overwrite").saveAsTable("TX_account_mapping")

print("   ✓ Table created: TX_account_mapping")

# Verify
saved_count = spark.sql("SELECT COUNT(*) as count FROM TX_account_mapping").collect()[0]['count']
print(f"   ✓ Rows in table: {saved_count:,}")

if saved_count == row_count:
    print("   ✅ SUCCESS! All rows saved correctly!")
else:
    print(f"   ❌ ERROR: Row count mismatch!")

print("\n" + "=" * 80)
print("✅ TX ACCOUNT MAPPING LOADED!")
print("=" * 80)


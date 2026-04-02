# ============================================================================
# Compare Two IL Battery Discharge Files - LOCAL VERSION
# Purpose: Verify if old file (sent to clients) matches new file (from prod)
# Author: Jagan Murikinati
# Date: 2026-03-04
# ============================================================================

import pandas as pd
import numpy as np

print("=" * 80)
print("COMPARING IL BATTERY DISCHARGE FILES")
print("=" * 80)

# ============================================================================
# STEP 1: LOAD FILES
# ============================================================================

print("\n[1/6] Loading files...")

# File paths
old_file = "DI-925/IL_battery_discharge_data.csv"  # File sent to clients
new_file = "DI-925/export (1).csv"  # Fresh from production

try:
    df_old = pd.read_csv(old_file, low_memory=False)
    df_new = pd.read_csv(new_file, low_memory=False)

    print(f"   ✓ Old file rows: {len(df_old):,}")
    print(f"   ✓ New file rows: {len(df_new):,}")
except Exception as e:
    print(f"   ❌ Error loading files: {e}")
    print("\n   Please make sure both files exist in DI-925/ folder:")
    print("   - IL_battery_discharge_data.csv (sent to clients)")
    print("   - export (1).csv (fresh from production)")
    raise

# ============================================================================
# STEP 2: BASIC COMPARISON
# ============================================================================

print("\n[2/6] Basic comparison...")

print(f"\n   Row Count:")
print(f"      Old: {len(df_old):,}")
print(f"      New: {len(df_new):,}")
print(f"      Difference: {len(df_new) - len(df_old):,}")

print(f"\n   Unique Sites:")
old_sites = df_old['AR_Site_ID'].nunique()
new_sites = df_new['AR_Site_ID'].nunique()
print(f"      Old: {old_sites}")
print(f"      New: {new_sites}")
print(f"      Difference: {new_sites - old_sites}")

print(f"\n   Columns:")
print(f"      Old: {list(df_old.columns)}")
print(f"      New: {list(df_new.columns)}")

if list(df_old.columns) == list(df_new.columns):
    print(f"      ✅ Column names match")
else:
    print(f"      ⚠️  Column names differ!")

# ============================================================================
# STEP 3: SITE-LEVEL COMPARISON
# ============================================================================

print("\n[3/6] Site-level comparison...")

old_site_set = set(df_old['AR_Site_ID'].unique())
new_site_set = set(df_new['AR_Site_ID'].unique())

only_in_old = old_site_set - new_site_set
only_in_new = new_site_set - old_site_set
in_both = old_site_set & new_site_set

print(f"\n   Sites only in OLD file: {len(only_in_old)}")
if len(only_in_old) > 0 and len(only_in_old) <= 20:
    print(f"      {sorted(only_in_old)}")

print(f"\n   Sites only in NEW file: {len(only_in_new)}")
if len(only_in_new) > 0 and len(only_in_new) <= 20:
    print(f"      {sorted(only_in_new)}")

print(f"\n   Sites in BOTH files: {len(in_both)}")

# ============================================================================
# STEP 4: ROW-BY-ROW COMPARISON
# ============================================================================

print("\n[4/6] Row-by-row comparison...")

# Create composite key for matching
df_old['key'] = (df_old['AR_Site_ID'].astype(str) + '_' + 
                 df_old['Year'].astype(str) + '_' + 
                 df_old['Month'].astype(str) + '_' + 
                 df_old['Hour'].astype(str) + '_' + 
                 df_old['Weekdays'].astype(str))

df_new['key'] = (df_new['AR_Site_ID'].astype(str) + '_' + 
                 df_new['Year'].astype(str) + '_' + 
                 df_new['Month'].astype(str) + '_' + 
                 df_new['Hour'].astype(str) + '_' + 
                 df_new['Weekdays'].astype(str))

old_keys = set(df_old['key'])
new_keys = set(df_new['key'])

only_in_old_keys = old_keys - new_keys
only_in_new_keys = new_keys - old_keys
common_keys = old_keys & new_keys

print(f"\n   Rows only in OLD: {len(only_in_old_keys):,}")
print(f"   Rows only in NEW: {len(only_in_new_keys):,}")
print(f"   Rows in BOTH: {len(common_keys):,}")

# ============================================================================
# STEP 5: VALUE COMPARISON FOR COMMON ROWS
# ============================================================================

print("\n[5/6] Comparing values for common rows...")

# Merge on key
merged = df_old[df_old['key'].isin(common_keys)].merge(
    df_new[df_new['key'].isin(common_keys)],
    on='key',
    suffixes=('_old', '_new')
)

print(f"\n   Merged {len(merged):,} common rows")

# Compare numeric columns
numeric_cols = ['Avg_Battery_Discharge_Wh', 'Avg_Battery_Charge_Wh', 
                'Avg_Battery_SOC_Percent', 'Avg_Grid_Export_Wh',
                'Avg_Grid_Import_Wh', 'Avg_Solar_Production_Wh', 'Day_Count']

differences_found = False

for col in numeric_cols:
    if f'{col}_old' in merged.columns and f'{col}_new' in merged.columns:
        # Convert to numeric, handling any string values
        old_vals = pd.to_numeric(merged[f'{col}_old'], errors='coerce').fillna(0)
        new_vals = pd.to_numeric(merged[f'{col}_new'], errors='coerce').fillna(0)

        # Calculate difference
        diff = new_vals - old_vals

        # Count differences (tolerance of 0.01 for floating point)
        significant_diff = abs(diff) > 0.01
        num_diff = significant_diff.sum()

        if num_diff > 0:
            differences_found = True
            max_diff = abs(diff).max()
            print(f"\n   ⚠️  {col}:")
            print(f"      Rows with differences: {num_diff:,} ({num_diff/len(merged)*100:.2f}%)")
            print(f"      Max difference: {max_diff:.2f}")
        else:
            print(f"\n   ✅ {col}: All values match")

# ============================================================================
# STEP 6: FINAL VERDICT
# ============================================================================

print("\n" + "=" * 80)
print("FINAL VERDICT")
print("=" * 80)

if len(df_old) == len(df_new) and not differences_found and len(only_in_old_keys) == 0 and len(only_in_new_keys) == 0:
    print("\n✅ FILES ARE IDENTICAL!")
    print("   The data you sent to clients is correct.")
    print("   No action needed.")
else:
    print("\n⚠️  FILES ARE DIFFERENT!")
    print(f"\n   Summary:")
    print(f"   - Row count difference: {len(df_new) - len(df_old):,}")
    print(f"   - Rows only in old: {len(only_in_old_keys):,}")
    print(f"   - Rows only in new: {len(only_in_new_keys):,}")
    print(f"   - Value differences: {'Yes' if differences_found else 'No'}")
    print(f"\n   ⚠️  ACTION REQUIRED:")
    print(f"   1. Notify your manager about the discrepancy")
    print(f"   2. Send corrected data to clients")
    print(f"   3. Explain the difference")

print("\n" + "=" * 80)


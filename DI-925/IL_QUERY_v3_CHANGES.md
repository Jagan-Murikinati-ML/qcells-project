# IL_QUERY_v2.kql - Version 3 Changes

## 📅 Date: 2026-03-10

## 🎯 Purpose
Updated IL query to address client feedback from Shuai Zhang regarding:
1. Negative energy values
2. AR Site ID vs OEM Site ID confusion

---

## ✅ CHANGES MADE:

### **1. Negative Value Filtering (Lines 95-108)**

**OLD (v2):**
```kql
| summarize
    Hourly_Discharge = sum(battery_200_IncWhExp),
    Hourly_Charge = sum(battery_200_IncWhImp),
    Hourly_Grid_Export = sum(grid_200_IncWhExp),
    Hourly_Grid_Import = sum(grid_200_IncWhImp),
    Hourly_Solar = sum(pv_200_IncWhExp),
```

**NEW (v3):**
```kql
| summarize
    Hourly_Discharge = sum(iff(battery_200_IncWhExp < 0 or battery_200_IncWhExp > 7500, real(null), battery_200_IncWhExp)),
    Hourly_Charge = sum(iff(battery_200_IncWhImp < 0 or battery_200_IncWhImp > 7500, real(null), battery_200_IncWhImp)),
    Hourly_Grid_Export = sum(iff(grid_200_IncWhExp < 0 or grid_200_IncWhExp > 7500, real(null), grid_200_IncWhExp)),
    Hourly_Grid_Import = sum(iff(grid_200_IncWhImp < 0 or grid_200_IncWhImp > 7500, real(null), grid_200_IncWhImp)),
    Hourly_Solar = sum(iff(pv_200_IncWhExp < 0 or pv_200_IncWhExp > 7500, real(null), pv_200_IncWhExp)),
```

**What it does:**
- ✅ Values < 0 or > 7500 Wh → set to `null`
- ✅ Keeps valid values in other columns (doesn't drop entire row)
- ✅ Follows LEAP reporting standards (per Juan/Sanjeev)

---

### **2. Removed AR_Site_ID from Query Output**

**OLD (v2):**
```kql
by Month, Year, Day, Hour, IsWeekday, AR_Site_ID = siteId, Battery_OEM = oem, OEM_Site_ID = assetId
```

**NEW (v3):**
```kql
by Month, Year, Day, Hour, IsWeekday, OEM_Site_ID = siteId, Battery_OEM = oem
```

**Why:**
- ❌ OLD: `AR_Site_ID = siteId` was WRONG (AR_Site_ID should be vendor's ID, not Q.CELLS ID)
- ❌ OLD: `OEM_Site_ID = assetId` was redundant (assetId = siteId)
- ✅ NEW: AR_Site_ID will be added via Python join from `IL_AR_SiteID_Mapping.csv`

---

### **3. Updated Final Output Columns**

**OLD (v2):**
```kql
| project
    Month, Year, Hour, Weekdays = IsWeekday,
    AR_Site_ID,        ← REMOVED
    Battery_OEM,
    OEM_Site_ID,
    Avg_Battery_Discharge_Wh,
    ...
```

**NEW (v3):**
```kql
| project
    Month, Year, Hour, Weekdays = IsWeekday,
    OEM_Site_ID,       ← Q.CELLS site ID (e.g., 400002025)
    Battery_OEM,
    Avg_Battery_Discharge_Wh,
    ...
```

---

## 📊 COLUMN DEFINITIONS:

| Column | Source | Example | Description |
|--------|--------|---------|-------------|
| **OEM_Site_ID** | `silverCommDataSite.siteId` | "400002025" | Q.CELLS internal site ID |
| **AR_Site_ID** | `silverAdtPropertyEventsV2.Value` | "4464147" | Vendor's site ID (added in Python) |
| **Battery_OEM** | `silverCommDataSite.oem` | "SolarEdge" | Battery manufacturer |

---

## 🔄 NEW WORKFLOW:

### **Step 1: Run Updated Query**
- Execute `IL_QUERY_v2.kql` (now v3)
- Export to: `IL_battery_discharge_data_v3.csv`
- **Has:** OEM_Site_ID, Battery_OEM, metrics (with nulls for out-of-range values)
- **Missing:** AR_Site_ID (will be added in Python)

### **Step 2: Python Join**
- Load `IL_battery_discharge_data_v3.csv`
- JOIN with `IL_AR_SiteID_Mapping.csv.csv` on OEM_Site_ID → Add AR_Site_ID
- JOIN with `IL_account_mapping.csv` on OEM_Site_ID → Add Account_Number
- Export: `IL_sites_battery_discharge_data_v3.csv` (FINAL)

---

## ✅ VALIDATION:

**Before running, verify:**
- ✅ All 595 IL sites in the query (lines 13-73)
- ✅ Negative value filtering applied to all 5 energy metrics
- ✅ OEM_Site_ID uses `siteId` (not `assetId`)
- ✅ AR_Site_ID removed from query output
- ✅ `IL_AR_SiteID_Mapping.csv.csv` uploaded to Lakehouse

---

## 📝 NEXT STEPS:

1. ✅ **DONE:** Updated IL_QUERY_v2.kql with negative filtering
2. ⏳ **TODO:** Run updated query in Fabric Eventhouse
3. ⏳ **TODO:** Create Python join script
4. ⏳ **TODO:** Execute Python script to generate final output

---

## 📌 REFERENCES:

- **Business Rules:** `Negative_Values_and_OEM_SiteID_Solution.md`
- **Multiple OEMs Decision:** `Decision_Multiple_OEMs.md`
- **AR Site ID Mapping Query:** `IL_AR_SiteID_Mapping_Simple.kql`
- **AR Site ID Mapping Data:** `IL_AR_SiteID_Mapping.csv.csv` (595 rows)

---

**Updated by:** AI Assistant  
**Date:** 2026-03-10  
**Approved by:** Jagan (pending execution)


# Solution Guide: Negative Values Handling + OEM Site ID Extraction

**Date:** 2026-03-09  
**Ticket:** DI-925  
**Source:** Juan Camilo Gonzalez Angarita & Sanjeev Lakkaraju

---

## 📋 **PART 1: NEGATIVE VALUES HANDLING**

### **Business Rules from Juan/Sanjeev:**

#### **Rule 1: Handle Negative Values by Column**
- ❌ **DON'T** remove entire row if one column is negative
- ✅ **DO** set only the negative column to `null`
- ✅ **KEEP** the positive values in other columns

#### **Rule 2: Range Validation (0 to 7500)**
- Any value **> 7500** → Set to `null`
- Any value **< 0** → Set to `null`
- Valid range: **0 to 7500 Wh**

---

### **Examples from Juan/Sanjeev:**

| pv | batt | Action | pv_calc | batt_calc | Reason |
|-----|------|--------|---------|-----------|--------|
| 1 | 384 | ✅ Keep both | 1 | 384 | Both positive, both valid |
| 56 | -67 | ⚠️ Nullify batt | 56 | **null** | PV good, battery negative |
| -20 | 46 | ⚠️ Nullify pv | **null** | 46 | Battery good, PV negative |
| -3 | -7 | ⚠️ Nullify both | **null** | **null** | Both negative |
| 7510 | 7 | ⚠️ Nullify pv | **null** | 7 | PV exceeds 7500 limit |
| 0 | 7500 | ✅ Keep both | 0 | 7500 | Both at valid boundaries |

---

### **Implementation Logic:**

```python
# For each metric (discharge, charge, solar, etc.)
def clean_value(value):
    if value is None or value == "":
        return None
    if value < 0:
        return None  # Negative → null
    if value > 7500:
        return None  # Exceeds limit → null
    return value  # Valid → keep

# Apply to each column independently
df['Avg_Battery_Discharge_Wh'] = df['Avg_Battery_Discharge_Wh'].apply(clean_value)
df['Avg_Battery_Charge_Wh'] = df['Avg_Battery_Charge_Wh'].apply(clean_value)
df['Avg_Solar_Production_Wh'] = df['Avg_Solar_Production_Wh'].apply(clean_value)
df['Avg_Grid_Export_Wh'] = df['Avg_Grid_Export_Wh'].apply(clean_value)
df['Avg_Grid_Import_Wh'] = df['Avg_Grid_Import_Wh'].apply(clean_value)
```

---

## 📋 **PART 2: OEM SITE ID EXTRACTION**

### **Solution from Juan/Sanjeev:**

❌ **DON'T use:** `silverCommDataSite` table (assetId = siteId)  
✅ **DO use:** `silverAdtPropertyEventsV2` table

---

### **Table Structure: `silverAdtPropertyEventsV2`**

**Columns:**
- `Id` = AR Site ID (e.g., "400002025")
- `Key` = Property name (e.g., "oemInfo.0.oemSiteId")
- `Value` = Property value (e.g., "4464147")

**Key-Value Pairs for Site 400002025:**

| Key | Value | Meaning |
|-----|-------|---------|
| `siteId` | "400002025" | AR Site ID |
| `oemInfo.0.oemName` | "SolarEdge" | OEM Name |
| `oemInfo.0.oemSiteId` | **"4464147"** | **OEM Site ID** ← THIS! |

---

### **Extraction Logic:**

#### **Step 1: Get OEM Site ID for each AR Site ID**

```kql
silverAdtPropertyEventsV2
| where Id in (ilSites)  // or txSites
| where Key == "oemInfo.0.oemSiteId"
| summarize arg_max(TimeStamp, Value) by Id  // Get latest value
| project 
    AR_Site_ID = Id,
    OEM_Site_ID = Value
```

**Expected Output:**
```
AR_Site_ID    OEM_Site_ID
400002025     4464147
400045928     1234567
...
```

---

### **⚠️ IMPORTANT: Handling Multiple OEM Entries**

#### **Issue: What if there are multiple oemInfo entries?**

Some sites might have:
- `oemInfo.0.oemSiteId` = "4464147"
- `oemInfo.1.oemSiteId` = "9876543"  ← Multiple OEMs?

#### **Solution Options:**

**Option A: Take the FIRST entry (oemInfo.0.oemSiteId)** ✅ RECOMMENDED
```kql
| where Key == "oemInfo.0.oemSiteId"
```
**Reason:** Primary OEM is typically at index 0

**Option B: Take the LATEST entry**
```kql
| where Key startswith "oemInfo." and Key endswith ".oemSiteId"
| summarize arg_max(TimeStamp, Value) by Id
```
**Reason:** Most recent OEM configuration

**Option C: Check with Juan/Sanjeev**
Ask: "If a site has multiple oemInfo entries (oemInfo.0, oemInfo.1), which one should I use?"

---

### **Recommended Approach:**

**Use Option A (oemInfo.0.oemSiteId) UNLESS you find sites with multiple entries**

**Verification Query:**
```kql
// Check if any sites have multiple oemInfo entries
silverAdtPropertyEventsV2
| where Id in (ilSites)
| where Key startswith "oemInfo." and Key endswith ".oemSiteId"
| summarize OEM_Entries = make_set(Key) by Id
| where array_length(OEM_Entries) > 1
```

**If this returns rows:** Ask Juan/Sanjeev which index to use  
**If this returns empty:** Use `oemInfo.0.oemSiteId` safely

---

## 🚀 **IMPLEMENTATION PLAN**

### **Step 1: Create OEM Site ID Mapping Query**

File: `IL_OEM_SiteID_Mapping.kql`

```kql
// Extract OEM Site IDs from silverAdtPropertyEventsV2
let ilSites = dynamic([
    "400045928", "400048175", ... // All 595 IL sites
]);

silverAdtPropertyEventsV2
| where Id in (ilSites)
| where Key == "oemInfo.0.oemSiteId"
| summarize arg_max(TimeStamp, Value) by Id
| project 
    AR_Site_ID = Id,
    OEM_Site_ID = Value
| order by AR_Site_ID asc
```

---

### **Step 2: Update IL Query to Join with OEM Mapping**

**Current approach:** Use `assetId` (wrong)  
**New approach:** Join with OEM mapping table

---

### **Step 3: Apply Negative Value Cleaning**

**In Python (after export):**
```python
# Clean negative and out-of-range values
def clean_metric(value):
    if pd.isna(value) or value == "":
        return None
    if value < 0 or value > 7500:
        return None
    return value

# Apply to all energy metrics
energy_columns = [
    'Avg_Battery_Discharge_Wh',
    'Avg_Battery_Charge_Wh',
    'Avg_Solar_Production_Wh',
    'Avg_Grid_Export_Wh',
    'Avg_Grid_Import_Wh'
]

for col in energy_columns:
    df[col] = df[col].apply(clean_metric)
```

---

## ✅ **NEXT STEPS**

1. **Create OEM Site ID mapping query** for IL sites
2. **Run verification query** to check for multiple oemInfo entries
3. **Update IL_QUERY_v3.kql** to use correct OEM Site IDs
4. **Create TX OEM Site ID mapping query**
5. **Update TX_QUERY_v3.kql** to use correct OEM Site IDs
6. **Apply negative value cleaning** in Python export scripts
7. **Re-deliver both IL and TX** with corrected data

---

**Ready to implement!** 🎯


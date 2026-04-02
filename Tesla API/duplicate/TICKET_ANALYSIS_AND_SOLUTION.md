# JIRA Ticket DI-915: Data Extraction for Oct 30th 2025 VPP Event

## 📋 TICKET SUMMARY

**Problem**: Duplicate timestamp entries in Fabric data causing **double-counting** of battery discharge energy during Oct 30th, 2025 VPP event, leading to overreporting of performance and incorrect revenue calculations.

**Impact**: 
- Data already submitted to Leap for DSGS payments
- May need to resubmit corrected data to CEC before payments go out
- Affects 120+ sites showing over-performance

---

## 🎯 YOUR TASK

Extract **RAW battery telemetry data** for the Oct 30th VPP event to help the team investigate the duplicate data issue.

---

## 📊 DATA REQUIREMENTS

### 1. **Time Period (UTC)**
```
Start: 2025-10-30 23:45:00 UTC
End:   2025-10-31 02:15:00 UTC
Duration: 2 hours 30 minutes
```
**Why these times?**
- Actual event: 5-7 PM Pacific Time on Oct 30th
- Converted to UTC: ~midnight (next day)
- Added 15-minute buffer before and after

### 2. **Columns to Extract**
| Column Name | Description |
|-------------|-------------|
| `Timestamp` | sourceTimestamp from the table |
| `AR Site ID` | siteId |
| `OEM` | oem (Tesla, SolarEdge, etc.) |
| `OEM Site ID` | assetId (manufacturer's site identifier) |
| `battery_200_IncWhExp` | Incremental Watt-hours Exported (discharge) |
| `battery_200_TotWhExp` | Total cumulative Watt-hours Exported |
| `battery_200_IncWhImp` | Incremental Watt-hours Imported (charge) |
| `battery_200_TotWhImp` | Total cumulative Watt-hours Imported |

### 3. **Site Filter**
- **Total Sites**: 5,137 sites from Excel file
- **File**: `duplicate/Oct Enrolled Asset_Offline_new version.xlsx`
- **Column**: `AR Site ID`
- Filter data for ONLY these site IDs

---

## 🗄️ DATA SOURCE

**Database**: Fabric Eventhouse Database  
**Table**: `silverCommDataSite` (KQL table)

**Key Columns in Table**:
- `siteId` → AR Site ID
- `assetId` → OEM Site ID  
- `oem` → Manufacturer name
- `sourceTimestamp` → Timestamp
- `battery_200_IncWhExp`, `battery_200_TotWhExp`
- `battery_200_IncWhImp`, `battery_200_TotWhImp`

---

## 🔍 THE DUPLICATE PROBLEM

**Example from conversation** (Site 400012874):
```
siteId      timestamp               oem        IncWhExp  TotWhExp
400012874   10/31/2025 1:00:00 AM   solaredge  1,318     1,849,717  ← Original
400012874   10/31/2025 1:00:00 AM   solaredge  1,318     1,849,717  ← DUPLICATE

400012874   10/31/2025 1:15:00 AM   solaredge  1,318     1,851,035  ← Original
400012874   10/31/2025 1:15:00 AM   solaredge  1,318     1,851,035  ← DUPLICATE
```

**Result**: When summing discharge energy, duplicates cause **double-counting**
- Reported: 11.7 kWh
- Actual: ~8.13 kWh
- Error: ~44% overreporting

---

## ✅ SOLUTION APPROACH

### **Step 1: Write KQL Query**

Create a KQL query to extract data from `silverCommDataSite` table:

```kql
// Load site list from Excel
let enrolledSites = // [You'll need to load the 5,137 site IDs]

// Define time range
let startTime = datetime(2025-10-30 23:45:00);
let endTime = datetime(2025-10-31 02:15:00);

// Extract data
silverCommDataSite
| where siteId in (enrolledSites)
| where sourceTimestamp between (startTime .. endTime)
| project 
    Timestamp = sourceTimestamp,
    AR_Site_ID = siteId,
    OEM = oem,
    OEM_Site_ID = assetId,
    battery_200_IncWhExp,
    battery_200_TotWhExp,
    battery_200_IncWhImp,
    battery_200_TotWhImp
| order by AR_Site_ID asc, Timestamp asc
```

### **Step 2: Execute Query in Fabric**

You'll need to run this query in Microsoft Fabric (Azure Data Explorer/KQL environment).

### **Step 3: Export Results**

Export the raw data (including duplicates) to the format requested by the team.

---

## ❓ QUESTIONS TO ASK YOUR TEAM

Before proceeding, confirm these details:

### **1. Output Format**
> "What format should I deliver the extracted data in?"
- [ ] CSV
- [ ] Excel (.xlsx)
- [ ] Parquet
- [ ] JSON
- [ ] Other: ___________

### **2. Duplicate Handling**
> "How should I handle the duplicate records?"
- [ ] **Option A**: Provide RAW data as-is (duplicates included)
- [ ] **Option B**: Provide deduplicated data only
- [ ] **Option C**: Provide BOTH raw and deduplicated versions
- [ ] **Option D**: Provide raw data with a "duplicate_flag" column

### **3. Additional Columns**
> "Do you need any additional columns beyond the 8 specified?"
- [ ] State of Charge (SOC)?
- [ ] Battery capacity?
- [ ] Duplicate count/flag?
- [ ] Row number for each timestamp?

---

## 📝 NEXT STEPS

1. ✅ **Confirm requirements** with team (output format, duplicate handling)
2. ⏳ **Write KQL query** to extract data
3. ⏳ **Test query** on a small subset of sites first
4. ⏳ **Execute full extraction** for all 5,137 sites
5. ⏳ **Export and deliver** results to team

---

## 📌 IMPORTANT NOTES

- **DO NOT** deduplicate unless explicitly asked
- **DO NOT** filter out any data - provide complete raw data
- The team needs to see the duplicates to investigate root cause
- This is URGENT - impacts revenue settlement
- Sep 30th event data was fine (no duplicates)
- Issue appears specific to Oct 30th event

---

## 🔗 REFERENCE FILES

- Excel Site List: `duplicate/Oct Enrolled Asset_Offline_new version.xlsx`
- Juan Pablo's Code: `duplicate/juan_pablo_code` (reference for similar queries)
- JIRA Ticket: DI-915


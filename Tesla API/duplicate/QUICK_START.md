# ⚡ QUICK START - Get This Done in 30 Minutes!

## 🎯 **YOUR MISSION**

Extract battery data from Fabric for 5,137 sites during Oct 30th VPP event → Export to CSV → Send to team

**NO CODING REQUIRED!** Just copy-paste KQL query in Fabric UI.

---

## 📋 **3-STEP PROCESS**

### **STEP 1: Test Query (10 min)**

1. Open browser → `https://app.fabric.microsoft.com/`
2. Go to: **Workspace → Eventhouse → KQL Queryset**
3. Open file: `duplicate/DRAFT_KQL_QUERY.kql`
4. Copy **QUERY 1** (the test query with 10 sites)
5. Paste in Fabric query editor
6. Click **RUN** button
7. ✅ Verify you get results with 8 columns

---

### **STEP 2: Upload Site List (10 min)**

1. In Fabric workspace, click **+ New → Upload → Files**
2. Upload: `Oct Enrolled Asset_Offline_new version.xlsx`
3. Click on uploaded file → **Load to table**
4. Name it: `EnrolledSitesOct2025`
5. ✅ Verify table created (run: `EnrolledSitesOct2025 | take 10`)

---

### **STEP 3: Full Extract & Export (10 min)**

1. Open `duplicate/DRAFT_KQL_QUERY.kql`
2. Find **QUERY 2 - OPTION A** (line 52)
3. **Uncomment** it (remove `/*` and `*/`)
4. Copy entire query
5. Paste in Fabric editor
6. Click **RUN** (wait 1-5 min)
7. Click **EXPORT → CSV**
8. Save as: `DI915_Oct30_VPP_Event_Raw_Data.csv`
9. ✅ Email CSV to team

---

## 📝 **COPY-PASTE QUERIES**

### **Test Query (Use First):**

```kql
let startTime = datetime("2025-10-30 23:45:00");
let endTime = datetime("2025-10-31 02:15:00");

let testSites = dynamic([400023140, 400034689, 400028258, 400000771, 400003349,
                         400000144, 400000463, 400000641, 400001563, 400011929]);

silverCommDataSite
| where siteId in (testSites)
| where sourceTimestamp >= startTime and sourceTimestamp <= endTime
| project
    sourceTimestamp,           // Original timestamp from OEM
    createdAtUTC,              // When data arrived in Fabric
    AR_Site_ID = siteId,
    OEM = oem,
    OEM_Site_ID = assetId,
    battery_200_IncWhExp,
    battery_200_TotWhExp,
    battery_200_IncWhImp,
    battery_200_TotWhImp
| order by AR_Site_ID asc, sourceTimestamp asc
```

### **Full Query (Use After Test Works):**

```kql
let startTime = datetime("2025-10-30 23:45:00");
let endTime = datetime("2025-10-31 02:15:00");

let enrolledSites =
    EnrolledSitesOct2025
    | project siteId = tolong(['AR Site ID']);

silverCommDataSite
| where siteId in (enrolledSites)
| where sourceTimestamp >= startTime and sourceTimestamp <= endTime
| project
    sourceTimestamp,           // Original timestamp from OEM
    createdAtUTC,              // When data arrived in Fabric
    AR_Site_ID = siteId,
    OEM = oem,
    OEM_Site_ID = assetId,
    battery_200_IncWhExp,
    battery_200_TotWhExp,
    battery_200_IncWhImp,
    battery_200_TotWhImp
| order by AR_Site_ID asc, sourceTimestamp asc
```

---

## 📧 **EMAIL TEMPLATE**

```
Subject: DI-915 Data Extraction Complete

Hi Team,

Data extraction complete for Oct 30th VPP event.

File: DI915_Oct30_VPP_Event_Raw_Data.csv
Rows: [insert count from results]
Sites: 5,137 enrolled sites
Time: 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC
Format: CSV with 8 columns
Duplicates: Included (raw data)

Ready for analysis.

Thanks,
Jagan
```

---

## 🚨 **TROUBLESHOOTING**

| Problem | Solution |
|---------|----------|
| Can't find Eventhouse | Ask team for workspace/database name |
| Table not found error | Check spelling: `silverCommDataSite` |
| No results | Verify time range, check site IDs |
| Query timeout | Reduce sites in test, contact admin |
| Can't export | Use "Export to CSV" button in results |

---

## ✅ **CHECKLIST**

- [ ] Logged into Fabric
- [ ] Ran test query (10 sites)
- [ ] Uploaded Excel to table
- [ ] Ran full query (5,137 sites)
- [ ] Exported to CSV
- [ ] Emailed to team

---

## 📚 **NEED MORE HELP?**

Read these files in order:
1. `README.md` - Overview
2. `FABRIC_UI_TUTORIAL.md` - Detailed step-by-step
3. `TICKET_ANALYSIS_AND_SOLUTION.md` - Full context

---

**GO! You can do this! 🚀**


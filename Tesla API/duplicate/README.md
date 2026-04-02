# DI-915: Oct 30th 2025 VPP Event - Duplicate Data Investigation

## 📁 Folder Contents

| File | Purpose |
|------|---------|
| `QUICK_START.md` | **⚡ START HERE!** - 30-minute quick guide |
| `FABRIC_UI_TUTORIAL.md` | **Step-by-step Fabric UI tutorial** - Detailed walkthrough |
| `TICKET_ANALYSIS_AND_SOLUTION.md` | **Complete ticket analysis** - Full context |
| `EMAIL_TO_TEAM.md` | **Email template** to send to your team for clarifications |
| `DRAFT_KQL_QUERY.kql` | **KQL query template** - Copy-paste ready queries |
| `EXECUTION_CHECKLIST.md` | **Detailed checklist** - Track your progress |
| `Oct Enrolled Asset_Offline_new version.xlsx` | **Site list** (5,137 sites enrolled in Oct 2025) |
| `juan_pablo_code` | Reference code from Juan Pablo (similar query structure) |

---

## 🚀 Quick Start Guide

### **🆕 NEW TO FABRIC? START HERE!**

**Read this first:** `QUICK_START.md` (⚡ 30-minute guide)

Then follow: `FABRIC_UI_TUTORIAL.md` (📖 Detailed step-by-step)

---

### **EXPERIENCED WITH FABRIC?**

### **1. Understand the Problem** (5 minutes)
Read: `TICKET_ANALYSIS_AND_SOLUTION.md`

**TL;DR**: Duplicate timestamp entries in Fabric data are causing double-counting of battery discharge energy during the Oct 30th VPP event. You need to extract raw data so the team can investigate.

---

### **2. Execute the Query** (20 minutes)

**Simple 3-step process:**

1. **Test Query** (5 min)
   - Open Fabric → KQL Queryset
   - Copy QUERY 1 from `DRAFT_KQL_QUERY.kql`
   - Run with 10 test sites
   - Verify results

2. **Upload Site List** (5 min)
   - Upload Excel to Fabric
   - Create table: `EnrolledSitesOct2025`
   - Verify table created

3. **Full Extraction** (10 min)
   - Copy QUERY 2 from `DRAFT_KQL_QUERY.kql`
   - Run for all 5,137 sites
   - Export to CSV
   - Send to team

**Detailed instructions:** See `FABRIC_UI_TUTORIAL.md`

---

## 🎯 The Core Problem (Visual)

```
BEFORE (Correct):
Site 400012874 @ 1:00 AM → 1,318 Wh → Count once ✅

CURRENT (Duplicate Issue):
Site 400012874 @ 1:00 AM → 1,318 Wh → Count once
Site 400012874 @ 1:00 AM → 1,318 Wh → Count again ❌

RESULT: 2,636 Wh instead of 1,318 Wh (100% overreporting!)
```

---

## 📊 Data Extraction Specs

| Specification | Value |
|---------------|-------|
| **Database** | Fabric Eventhouse Database |
| **Table** | `silverCommDataSite` (KQL table) |
| **Time Range** | 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC |
| **Duration** | 2.5 hours |
| **Sites** | 5,137 sites (from Excel) |
| **Columns** | 8 columns (Timestamp, AR Site ID, OEM, OEM Site ID, 4 battery metrics) |
| **Expected Rows** | ~50,000-100,000 rows (depends on data frequency) |

---

## ⚠️ Critical Notes

1. **DO NOT deduplicate** unless team explicitly asks
2. **DO NOT filter** any data - provide complete raw data
3. **This is URGENT** - impacts revenue settlement
4. **Test first** with a small subset of sites
5. **Validate** time range and column names before full extraction

---

## 🔍 What You're Looking For

The team suspects duplicate entries like this:

```
AR_Site_ID  Timestamp               OEM        IncWhExp  TotWhExp
400012874   2025-10-31 01:00:00     solaredge  1,318     1,849,717
400012874   2025-10-31 01:00:00     solaredge  1,318     1,849,717  ← DUPLICATE
400012874   2025-10-31 01:15:00     solaredge  1,318     1,851,035
400012874   2025-10-31 01:15:00     solaredge  1,318     1,851,035  ← DUPLICATE
```

Your extraction will help them:
- Identify which sites have duplicates
- Determine if it's a data ingestion issue or processing issue
- Calculate correct discharge energy
- Resubmit corrected data to CEC if needed

---

## 📞 Who to Contact

- **Naveen Swamy** - Team lead, coordinating investigation
- **Shuai Zhang** - Identified the issue, has OEM comparison data
- **Stefan Nagy** - Investigated Tesla data
- **Kaifeng Xu** - Working on SolarEdge analysis

---

## ✅ Success Criteria

You'll know you're done when:
- [ ] Team confirms output format and duplicate handling approach
- [ ] KQL query successfully extracts data for all 5,137 sites
- [ ] Data covers the full time range (2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC)
- [ ] All 8 columns are present and correctly mapped
- [ ] Data is exported in requested format
- [ ] Team receives the file and confirms it's usable

---

## 🎓 Learning Points

This ticket teaches you:
- How to extract data from Fabric KQL tables
- How to handle duplicate data issues
- How VPP event performance is measured
- How battery discharge energy is calculated
- The importance of data quality in revenue settlement

---

**Good luck! You've got this! 💪**


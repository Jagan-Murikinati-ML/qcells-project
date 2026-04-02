# DI-915 Execution Checklist

## 📋 Pre-Execution (Before Writing Code)

### Understanding Phase
- [ ] Read `TICKET_ANALYSIS_AND_SOLUTION.md` completely
- [ ] Understand the duplicate data problem
- [ ] Understand why this is urgent (revenue settlement)
- [ ] Review the example duplicate data from the conversation
- [ ] Check the Excel file has 5,137 sites

### Clarification Phase
- [ ] Copy email template from `EMAIL_TO_TEAM.md`
- [ ] Send email to team asking:
  - [ ] Output format (CSV/Excel/Parquet/JSON)
  - [ ] Duplicate handling approach (raw vs deduplicated)
  - [ ] Any additional columns needed
- [ ] Wait for team response before proceeding

---

## 🔧 Development Phase (After Team Responds)

### Query Preparation
- [ ] Open `DRAFT_KQL_QUERY.kql`
- [ ] Decide how to load 5,137 site IDs:
  - [ ] Option A: Upload Excel to Fabric staging table
  - [ ] Option B: Convert Excel to dynamic array (if feasible)
  - [ ] Option C: Use existing table with site list
- [ ] Update the `enrolledSites` variable in the query
- [ ] Verify time range is correct:
  - Start: `2025-10-30 23:45:00` UTC
  - End: `2025-10-31 02:15:00` UTC
- [ ] Verify column mappings:
  - [ ] `sourceTimestamp` → `Timestamp`
  - [ ] `siteId` → `AR_Site_ID`
  - [ ] `oem` → `OEM`
  - [ ] `assetId` → `OEM_Site_ID`
  - [ ] `battery_200_IncWhExp`
  - [ ] `battery_200_TotWhExp`
  - [ ] `battery_200_IncWhImp`
  - [ ] `battery_200_TotWhImp`

### Testing Phase
- [ ] Create a test query with 10-20 sites only
- [ ] Run test query in Fabric
- [ ] Verify results:
  - [ ] Time range is correct (check min/max timestamps)
  - [ ] All 8 columns are present
  - [ ] Data looks reasonable (no all-nulls)
  - [ ] Can see some duplicate timestamps (expected)
  - [ ] OEM values are correct (tesla, solaredge, etc.)
- [ ] Check row count (should be reasonable for 10-20 sites)
- [ ] If test fails, debug and retry

---

## 🚀 Execution Phase (After Successful Test)

### Full Extraction
- [ ] Update query to use all 5,137 sites
- [ ] Run full extraction query
- [ ] Monitor query execution (may take several minutes)
- [ ] Check for errors or timeouts
- [ ] Verify row count is reasonable:
  - Expected: ~50,000-100,000 rows
  - (5,137 sites × ~10-20 timestamps each)

### Data Validation
- [ ] Check total row count
- [ ] Check unique site count (should be ≤ 5,137)
- [ ] Check time range coverage:
  - [ ] Min timestamp ≥ `2025-10-30 23:45:00`
  - [ ] Max timestamp ≤ `2025-10-31 02:15:00`
- [ ] Check for null values in key columns
- [ ] Spot-check a few sites manually
- [ ] Verify duplicates exist (this is expected!)

### Export
- [ ] Export to format requested by team:
  - [ ] CSV: Use appropriate delimiter and encoding
  - [ ] Excel: Check row limit (1,048,576 max)
  - [ ] Parquet: Verify compression
  - [ ] JSON: Check file size
- [ ] Name file appropriately:
  - Example: `DI915_Oct30_VPP_Event_Raw_Data_20260217.csv`
- [ ] Save to `duplicate/` folder
- [ ] Verify file size is reasonable

---

## 📊 Delivery Phase

### Quality Check
- [ ] Open exported file and spot-check data
- [ ] Verify all columns are present
- [ ] Check first 10 rows look correct
- [ ] Check last 10 rows look correct
- [ ] Verify file can be opened without errors

### Documentation
- [ ] Create a summary document with:
  - [ ] Total rows extracted
  - [ ] Unique sites count
  - [ ] Time range covered
  - [ ] Any issues encountered
  - [ ] File name and location
- [ ] Note any anomalies or concerns

### Delivery
- [ ] Send file to team (email/SharePoint/Teams)
- [ ] Include summary in email:
  ```
  Hi Team,
  
  I've completed the data extraction for DI-915. Here are the details:
  
  - File: [filename]
  - Total Rows: [count]
  - Unique Sites: [count]
  - Time Range: 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC
  - Format: [CSV/Excel/etc.]
  - Duplicates: Included as-is (raw data)
  
  Please let me know if you need any modifications.
  
  Thanks,
  Jagan
  ```
- [ ] Wait for team confirmation

---

## ✅ Post-Delivery

### Follow-up
- [ ] Team confirms file is usable
- [ ] Team confirms data looks correct
- [ ] Address any questions or issues
- [ ] Provide additional extractions if needed

### Documentation
- [ ] Update JIRA ticket with:
  - [ ] Data extraction completed
  - [ ] File location
  - [ ] Any findings or notes
- [ ] Save all queries and scripts for future reference
- [ ] Document any lessons learned

---

## 🚨 Troubleshooting

### If Query Fails
- [ ] Check table name is correct: `silverCommDataSite`
- [ ] Check column names match exactly
- [ ] Check time range format
- [ ] Check site ID format (numeric vs string)
- [ ] Try smaller subset of sites
- [ ] Check Fabric connection/permissions

### If Data Looks Wrong
- [ ] Verify time zone (should be UTC)
- [ ] Check column mappings
- [ ] Verify site IDs are correct
- [ ] Check for data type mismatches
- [ ] Compare with Juan Pablo's code for reference

### If File is Too Large
- [ ] Use Parquet instead of CSV
- [ ] Compress the file
- [ ] Split into multiple files by OEM or date
- [ ] Upload to SharePoint/cloud storage instead of email

---

## 📞 Emergency Contacts

If you get stuck:
- **Naveen Swamy** - Team lead
- **Stefan Nagy** - Technical support
- **Juan Pablo** - Reference code author

---

## 🎯 Success Criteria

You're done when:
- ✅ All 5,137 sites are included
- ✅ Time range is exactly 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC
- ✅ All 8 columns are present and correct
- ✅ Duplicates are included (not removed)
- ✅ File is in requested format
- ✅ Team confirms data is usable
- ✅ JIRA ticket is updated

---

**Print this checklist and check off items as you go! 📝**


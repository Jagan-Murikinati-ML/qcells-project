# How to Run the Production Query

## ✅ **FINAL QUERY IS READY!**

**File:** `duplicate/FINAL_PROD_QUERY.kql`

This file contains the complete KQL query with all **5,137 site IDs** embedded as a dynamic array.

---

## 🚀 **STEP-BY-STEP INSTRUCTIONS**

### **STEP 1: Open the Query File**

1. Open `duplicate/FINAL_PROD_QUERY.kql` in VS Code or any text editor
2. **Select All** (Ctrl+A)
3. **Copy** (Ctrl+C)

---

### **STEP 2: Go to Production Workspace**

1. Open Microsoft Fabric in your browser
2. Navigate to **Production Workspace** (`qcells-es-api-workspace-production`)
3. Find the **EventHouse** database
4. Click on **New** → **KQL Queryset** (or open existing queryset)

---

### **STEP 3: Paste and Run the Query**

1. **Paste** the entire query (Ctrl+V)
2. **Review** the query:
   - Time range: `2025-10-30 23:45:00` to `2025-10-31 02:15:00`
   - Site count: 5,137 sites
   - Output columns: 10 columns (sourceTimestamp, createdAtUTC, AR_Site_ID, OEM, OEM_Site_ID, 4 battery metrics)
3. **Click RUN** (or press Shift+Enter)
4. **Wait** for results (may take 1-5 minutes depending on data volume)

---

### **STEP 4: Export Results**

1. Once query completes, click **Export** button
2. Select **Export to CSV**
3. Save the file (suggested name: `DI-915_Oct30_VPP_Event_Data.csv`)

---

### **STEP 5: Verify Results**

Before sending to the team, quickly verify:

✅ **Check row count** - Should have data for multiple sites  
✅ **Check time range** - All timestamps should be between Oct 30 23:45 and Oct 31 02:15  
✅ **Check for duplicates** - Look for same `AR_Site_ID` + `sourceTimestamp` appearing multiple times  
✅ **Check columns** - Should have exactly 10 columns  

---

## 📊 **EXPECTED OUTPUT**

### **Columns (10 total):**

1. `sourceTimestamp` - Original timestamp from OEM
2. `createdAtUTC` - When data arrived in Fabric
3. `AR_Site_ID` - Site ID (renamed from siteId)
4. `OEM` - OEM name (tesla, solaredge, etc.)
5. `OEM_Site_ID` - OEM's site identifier (renamed from assetId)
6. `battery_200_IncWhExp` - Incremental Wh Exported (discharge)
7. `battery_200_TotWhExp` - Total Wh Exported
8. `battery_200_IncWhImp` - Incremental Wh Imported (charge)
9. `battery_200_TotWhImp` - Total Wh Imported

### **Data Characteristics:**

- **Sorted by:** AR_Site_ID (ascending), then sourceTimestamp (ascending)
- **Duplicates:** Included (raw data - do NOT remove duplicates)
- **Time zone:** UTC
- **Format:** CSV

---

## 🎯 **WHAT TO DO IF...**

### **Query returns 0 rows:**

This could mean:
- No data for these sites during this time period
- Sites might not have been active during the event
- Check if the time range is correct

**Troubleshooting query:**

```kql
// Check if ANY sites have data in this time range
silverCommDataSite
| where sourceTimestamp between (datetime("2025-10-30 23:45:00") .. datetime("2025-10-31 02:15:00"))
| summarize SiteCount = dcount(siteId), RowCount = count()
```

---

### **Query takes too long (>10 minutes):**

- This is normal for 5,137 sites
- Let it run - it should complete eventually
- If it times out, contact your Fabric admin

---

### **Query fails with error:**

**Common errors:**

1. **"Table not found"** → Make sure you're connected to the correct EventHouse database
2. **"Syntax error"** → Make sure you copied the entire query including the closing `]);`
3. **"Permission denied"** → Verify you have read access to prod workspace

---

## 📧 **SEND TO TEAM**

Once you have the CSV file:

1. **Email subject:** `DI-915: Oct 30th VPP Event Data Extraction - Complete`
2. **Attach:** The CSV file
3. **Include in email:**
   - Total row count
   - Time range extracted
   - Number of unique sites in results
   - Any observations about duplicates

---

## ✅ **SUMMARY**

**What you're doing:**
- Extracting battery telemetry data for 5,137 sites
- Time period: Oct 30, 2025 VPP event (23:45 to 02:15 UTC)
- Purpose: Investigate duplicate data issue causing overreporting

**Why this approach:**
- Cross-workspace queries blocked by callout policy
- No write permissions in prod workspace
- Solution: Embedded all site IDs as dynamic array in query

**File ready to use:**
- `duplicate/FINAL_PROD_QUERY.kql`
- 5,137 site IDs included
- Complete and ready to run

---

**Good luck! 🚀**


# 🎓 Fabric UI Tutorial: Execute KQL Query & Export to CSV

## 📌 **SOLUTION SUMMARY**

**What you'll do:**
1. ✅ Open Fabric UI in browser
2. ✅ Create/Open KQL Queryset
3. ✅ Copy-paste simple KQL query
4. ✅ Click "Run" button
5. ✅ Export results to CSV

**No Python scripts needed! No complex coding! Just simple KQL query in Fabric UI.**

---

## 🚀 **STEP-BY-STEP GUIDE**

### **STEP 1: Access Fabric** (2 minutes)

1. Open browser (Chrome/Edge recommended)
2. Go to: `https://app.fabric.microsoft.com/`
3. Sign in with your Microsoft credentials
4. You should see your **Fabric Home** page

---

### **STEP 2: Navigate to Your Eventhouse** (2 minutes)

1. On the left sidebar, click **Workspaces**
2. Find and click your workspace (where your data is stored)
3. Look for your **Eventhouse** (database icon)
   - It should contain the `silverCommDataSite` table
4. Click on the Eventhouse name

---

### **STEP 3: Create a KQL Queryset** (3 minutes)

**Option A: If you already have a KQL Queryset**
- Click on it to open the query editor
- Skip to Step 4

**Option B: Create a new one**
1. Click the **+ New** button (top left or center)
2. Select **KQL Queryset** from the menu
3. Give it a name: `DI915_Oct30_Extraction`
4. Select your Eventhouse database from dropdown
5. Click **Create**

You should now see a **query editor** with:
- Query input area (top)
- Results area (bottom)
- Run button (top right)

---

### **STEP 4: Test with Small Query First** (5 minutes)

1. **Open** the file `duplicate/DRAFT_KQL_QUERY.kql`
2. **Copy** the entire **QUERY 1** section (lines 11-35):

```kql
// Define time range (UTC)
let startTime = datetime(2025-10-30 23:45:00);
let endTime = datetime(2025-10-31 02:15:00);

// Test with just 10 sites first
let testSites = dynamic([400023140, 400034689, 400028258, 400000771, 400003349, 
                         400000144, 400000463, 400000641, 400001563, 400011929]);

// Extract data
silverCommDataSite
| where siteId in (testSites)
| where sourceTimestamp >= startTime and sourceTimestamp <= endTime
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

3. **Paste** it into the Fabric query editor
4. Click the **Run** button (or press Shift+Enter)
5. Wait for results (should take 5-30 seconds)

**Expected Results:**
- You should see a table with 8 columns
- Multiple rows of data (could be 0-500 rows depending on sites)
- Check if columns look correct

**If you get an error:**
- Check table name: `silverCommDataSite` (case-sensitive!)
- Check column names: `siteId`, `sourceTimestamp`, `oem`, `assetId`
- Verify you're connected to the right database

---

### **STEP 5: Prepare for Full Extraction** (10 minutes)

Now you need to load all 5,137 sites. You have **2 options**:

#### **OPTION A: Upload Excel to Fabric (RECOMMENDED)**

**5a. Upload Excel File:**
1. Go back to your Fabric workspace (click workspace name in breadcrumb)
2. Click **+ New** → **Upload** → **Files**
3. Select `Oct Enrolled Asset_Offline_new version.xlsx`
4. Click **Upload**
5. Wait for upload to complete

**5b. Convert Excel to Table:**
1. Click on the uploaded Excel file
2. Look for **"Load to table"** or **"Get data"** option
3. Select the sheet with site IDs
4. Map the column `AR Site ID` 
5. Give table a name: `EnrolledSitesOct2025`
6. Click **Load** or **Create**
7. Wait for table creation (may take 1-2 minutes)

**5c. Verify Table:**
1. Go back to your KQL Queryset
2. Run this quick test:
```kql
EnrolledSitesOct2025
| take 10
```
3. You should see 10 rows with site IDs

#### **OPTION B: Use Python to Generate Dynamic Array (Alternative)**

If Option A doesn't work, I can help you create a Python script to convert Excel to a KQL dynamic array.

---

### **STEP 6: Run Full Extraction** (5 minutes)

1. **Open** `duplicate/DRAFT_KQL_QUERY.kql`
2. **Find** QUERY 2 - OPTION A (lines 52-71)
3. **Uncomment** the query (remove `/*` and `*/`)
4. **Update** the table name if different from `EnrolledSitesOct2025`
5. **Copy** the entire query
6. **Paste** into Fabric query editor (replace the test query)
7. Click **Run**

**This query will:**
- Load all 5,137 site IDs from your uploaded table
- Filter data for Oct 30th event time range
- Extract 8 columns
- Sort by site ID and timestamp

**Expected:**
- Query may take 1-5 minutes to run
- Results: 50,000-150,000 rows (estimate)
- 8 columns as specified

---

### **STEP 7: Export to CSV** (3 minutes)

Once you see the results:

1. Look for **Export** button (usually top right of results area)
   - Icon looks like a download arrow or "⬇"
   
2. Click **Export** → **Export to CSV**

3. Choose options:
   - ✅ Include headers
   - ✅ All rows (not just visible)
   
4. Click **Download** or **Export**

5. Save file as: `DI915_Oct30_VPP_Event_Raw_Data_YYYYMMDD.csv`
   - Example: `DI915_Oct30_VPP_Event_Raw_Data_20260217.csv`

6. Save to your `duplicate/` folder

---

### **STEP 8: Verify CSV File** (2 minutes)

1. Open the CSV file in Excel or text editor
2. Check:
   - ✅ 8 columns present
   - ✅ Column headers correct
   - ✅ Data looks reasonable
   - ✅ Multiple sites present
   - ✅ Timestamps in correct range
   - ✅ Some duplicate timestamps visible (expected!)

---

### **STEP 9: Deliver to Team** (5 minutes)

1. **Create summary email:**

```
Subject: DI-915 Data Extraction Complete - Oct 30th VPP Event

Hi Team,

I've completed the data extraction for the Oct 30th VPP event duplicate investigation.

File Details:
- Filename: DI915_Oct30_VPP_Event_Raw_Data_20260217.csv
- Total Rows: [insert count]
- Unique Sites: [insert count]
- Time Range: 2025-10-30 23:45:00 to 2025-10-31 02:15:00 UTC
- Format: CSV
- Duplicates: Included as-is (raw data for investigation)

Columns:
1. Timestamp
2. AR_Site_ID
3. OEM
4. OEM_Site_ID
5. battery_200_IncWhExp
6. battery_200_TotWhExp
7. battery_200_IncWhImp
8. battery_200_TotWhImp

The file is ready for analysis. Please let me know if you need any modifications.

Thanks,
Jagan
```

2. Attach the CSV file
3. Send to team

---

## 🎯 **QUICK REFERENCE**

### **Query Execution:**
```
Fabric Home → Workspace → Eventhouse → KQL Queryset → Paste Query → Run → Export CSV
```

### **Key Buttons in Fabric UI:**
- **Run**: Execute the query (Shift+Enter)
- **Export**: Download results
- **Save**: Save your query for later
- **Share**: Share queryset with team

---

## 🚨 **Troubleshooting**

### **Error: "Table not found"**
- Check spelling: `silverCommDataSite` (case-sensitive)
- Verify you're connected to correct Eventhouse
- Check database name in connection

### **Error: "Column not found"**
- Check column names: `siteId`, `sourceTimestamp`, `oem`, `assetId`
- Use this query to see all columns:
```kql
silverCommDataSite | getschema
```

### **No results returned**
- Check time range (might be no data for those dates)
- Check site IDs are correct format (numeric)
- Try with a known site ID that has data

### **Query timeout**
- Reduce number of sites in test
- Add `| take 10000` to limit results
- Contact Fabric admin for query timeout settings

### **Can't export - file too large**
- Export in chunks (by OEM or date range)
- Use Parquet format instead of CSV
- Save to OneLake instead of downloading

---

## 📞 **Need Help?**

If you get stuck:
1. Check Fabric documentation: https://learn.microsoft.com/fabric/
2. Ask your team (Naveen, Stefan, Juan Pablo)
3. Check if someone else has done similar extractions

---

## ✅ **Success Checklist**

- [ ] Logged into Fabric UI
- [ ] Found Eventhouse with silverCommDataSite table
- [ ] Created/opened KQL Queryset
- [ ] Tested with 10 sites (Query 1)
- [ ] Uploaded Excel to Fabric table
- [ ] Ran full extraction (Query 2)
- [ ] Exported to CSV
- [ ] Verified CSV file
- [ ] Sent to team

---

**You've got this! Follow the steps and you'll be done in 30-45 minutes! 🚀**


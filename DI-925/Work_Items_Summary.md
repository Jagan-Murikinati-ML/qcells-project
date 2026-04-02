# Work Items Summary - Based on Shuai's Feedback

---

## 🚨 **URGENT - Priority 1**

### **1. Fix OEM Site ID Issue**

**Problem:**
> "For the OEM Site ID, it's different from the AR Site ID. Currently it's showing the AR Site ID."

**Current Issue:**
- Query uses: `OEM_Site_ID = assetId`
- But `assetId` is showing the same value as `siteId` (AR Site ID)
- Example: Both AR_Site_ID and OEM_Site_ID show "400000225"

**Action Required:**
1. ✅ Identify the correct field in `silverCommDataSite` table for OEM-specific site ID
2. ✅ Update IL_QUERY_v2.kql to use the correct field
3. ✅ Re-run the query
4. ✅ Re-process through lakehouse
5. ✅ Send corrected dataset to Shuai

**Possible Fields to Check:**
- `oemSiteId` (if exists)
- `externalSiteId` (if exists)
- `vendorSiteId` (if exists)
- Need to query the table schema or ask Sanjeev/Juan

**Timeline:** ASAP (before starting TX work)

---

## ⚠️ **HIGH PRIORITY - Priority 2**

### **2. Investigate Negative Energy Values**

**Shuai's Request:**
> "Please investigate further on the negative energy values (@김명균(Myungkyoon Kim) might have insights on this)"

**Current Status:**
- ✅ Preliminary analysis completed (0.15% of SolarEdge records)
- ✅ Confirmed it's in raw data, not aggregation logic
- ⏳ Need deeper investigation

**Action Required:**
1. ✅ Contact Myungkyoon Kim for insights
2. ✅ Investigate specific sites with high frequency of negative values
3. ✅ Determine root cause:
   - CT sensor installation issues?
   - OEM API reporting issues?
   - Meter configuration errors?
4. ✅ Provide detailed report to Shuai with:
   - Root cause analysis
   - List of affected sites
   - Recommended remediation
   - Whether to filter negative values or keep as-is

**Timeline:** This week (before TX extraction)

---

## 📋 **MEDIUM PRIORITY - Priority 3**

### **3. Extract TX Data**

**Shuai's Request:**
> "Work on extracting the TX data following the similar format next week."

**Requirements:**
- Same format as IL dataset
- Same columns (Month, Year, Hour, Weekdays, AR_Site_ID, Account_Number, Battery_OEM, OEM_Site_ID, etc.)
- Same aggregation methodology (sum → average)
- **Use Central Time for TX** (likely same as IL - Central Time)
- **Use hour-beginning SOC** (same as IL V2)
- **Fix OEM Site ID issue** (use correct field from the start)

**Action Required:**
1. ✅ Review TX site list (1,439 sites)
2. ✅ Create TX_QUERY_v2.kql based on IL_QUERY_v2.kql
3. ✅ Ensure OEM Site ID is correct (learn from IL mistake)
4. ✅ Run query and extract data
5. ✅ Process through lakehouse
6. ✅ Join with TX account mapping
7. ✅ Deliver to Shuai

**Timeline:** Next week (after fixing IL OEM Site ID and investigating negative values)

---

## ✅ **COMPLETED**

- ✅ IL dataset V2 with Central Time
- ✅ IL dataset V2 with hour-beginning SOC
- ✅ Aggregation methodology confirmed
- ✅ Enphase investigation (no sites in IL)
- ✅ Preliminary negative values analysis

---

## 📅 **Recommended Timeline**

### **This Week (Week of March 10):**
1. **Monday-Tuesday:** Fix OEM Site ID issue for IL
   - Identify correct field
   - Update query
   - Re-run and deliver corrected IL dataset
2. **Wednesday-Thursday:** Investigate negative values
   - Contact Myungkyoon Kim
   - Analyze root cause
   - Prepare detailed report
3. **Friday:** Prepare for TX extraction
   - Review TX site list
   - Create TX query template
   - Ensure OEM Site ID is correct

### **Next Week (Week of March 17):**
1. **Monday-Tuesday:** Extract TX data
   - Run TX query
   - Process through lakehouse
2. **Wednesday:** Join with TX account mapping and deliver
3. **Thursday-Friday:** Buffer for any issues or follow-up

---

## 🎯 **Immediate Next Steps (Today/Tomorrow)**

### **Step 1: Identify Correct OEM Site ID Field**

**Option A: Ask Sanjeev or Juan**
- They likely know the correct field name
- Fastest solution

**Option B: Query the table schema**
```kql
silverCommDataSite
| getschema
```

**Option C: Check sample data**
```kql
silverCommDataSite
| where siteId == "400000225"
| take 1
```
Look for fields that might contain OEM-specific IDs (different from siteId)

### **Step 2: Update Query**

Once you know the correct field, update line 105 in IL_QUERY_v2.kql:
```kql
// OLD:
by Month, Year, Day, Hour, IsWeekday, AR_Site_ID = siteId, Battery_OEM = oem, OEM_Site_ID = assetId

// NEW (example):
by Month, Year, Day, Hour, IsWeekday, AR_Site_ID = siteId, Battery_OEM = oem, OEM_Site_ID = oemSiteId
```

### **Step 3: Re-run Everything**

1. Re-run IL_QUERY_v2.kql
2. Upload new CSV to lakehouse
3. Run Load_IL_Results_to_Lakehouse_v2.py
4. Run Export_IL_Final_Results_v2.py
5. Download and send corrected dataset to Shuai

---

## 📧 **Communication Plan**

### **To Shuai (after fixing OEM Site ID):**
> "Hi Shuai,
> 
> I've corrected the OEM Site ID issue and re-delivered the IL dataset. The OEM_Site_ID column now shows the OEM-specific site identifier instead of the AR Site ID.
> 
> I'm also working with Myungkyoon Kim on investigating the negative energy values and will provide a detailed report by [date].
> 
> I'll begin TX data extraction next week as discussed.
> 
> Best,
> Jagan"

### **To Myungkyoon Kim (for negative values investigation):**
> "Hi Myungkyoon,
> 
> Shuai mentioned you might have insights on negative energy values in battery telemetry data. I'm investigating why ~0.15% of SolarEdge records show negative discharge/charge values.
> 
> I've attached preliminary analysis showing 402 out of 439 SolarEdge sites are affected. Could you help me understand:
> 1. Is this a known issue with SolarEdge integrations?
> 2. What's the typical root cause (CT sensors, API, meter config)?
> 3. Should we filter these values or keep them for data quality tracking?
> 
> Happy to schedule a call if that's easier.
> 
> Thanks,
> Jagan"

---

## 🚀 **Priority Order:**

1. 🚨 **Fix OEM Site ID** (URGENT - blocks IL delivery)
2. ⚠️ **Investigate negative values** (HIGH - Shuai specifically asked)
3. 📋 **Extract TX data** (MEDIUM - next week)

---

**Start with OEM Site ID fix today!**


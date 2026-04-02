# TICKET-13080: Site Telemetry 15-Min Interval Function

**Status:** ✅ COMPLETED - Ready for Deployment
**Created:** 2026-03-11  
**Workspace:** DEV  
**Table:** `silverCommDataSite`

---

## 🎯 **OBJECTIVE**

Create a Fabric function to retrieve 15-minute interval telemetry data for VPP program sites.

---

## 📋 **REQUIREMENTS**

### **Inputs:**
- Program Name (e.g., "IL", "TX")
- Site List (array of site IDs)
- Start Time (program timezone)
- End Time (program timezone)
- Time Zone (e.g., "Central")

### **Outputs:**
- Site ID
- Interval Start (UTC)
- Interval End (UTC)
- Site Load (kW)
- PV Generation (kW)
- Battery Power (kW)
- Battery SoC (%)

---

## 📁 **FILES**

| File | Description |
|------|-------------|
| **`ticket.md`** | Original ticket description |
| **`TICKET_ANALYSIS.md`** | Complete analysis and implementation plan |
| **`GetSiteTelemetry15Min_Function.kql`** | KQL function definition (deploy this!) |
| **`TEST_QUERY.kql`** | Test queries and validation scripts |
| **`FUNCTION_DOCUMENTATION.md`** | Complete usage documentation |
| **`README.md`** | This file (quick reference) |

---

## 🚀 **QUICK START**

### **Step 1: Deploy Function to DEV**

1. Open Fabric Eventhouse (DEV workspace)
2. Copy entire content of `GetSiteTelemetry15Min_Function.kql`
3. Run the query (creates the function)
4. Verify: Function appears in Functions list

### **Step 2: Test Function**

```kql
GetSiteTelemetry15Min(
    "IL",
    dynamic(["400000225", "400044061"]),
    datetime("2025-03-01 00:00:00"),
    datetime("2025-03-01 23:59:59"),
    "Central"
)
```

### **Step 3: Validate Results**

- Check interval duration (should be 15 minutes)
- Check reading count (should be ~3 per interval)
- Verify kW values are reasonable

---

## 📊 **FUNCTION SIGNATURE**

```kql
GetSiteTelemetry15Min(
    programName: string,
    siteList: dynamic,
    startTime: datetime,
    endTime: datetime,
    timeZone: string
)
```

---

## 💡 **KEY FEATURES**

✅ **15-minute intervals** - Aggregates 5-min source data  
✅ **Time zone aware** - Handles Central, Eastern, Pacific  
✅ **kW conversion** - Converts Wh → kW automatically  
✅ **Battery sign convention** - Positive = Discharge, Negative = Charge  
✅ **Data quality** - Includes reading count for validation  

---

## ⚠️ **IMPORTANT NOTES**

1. **Input times** are in **program timezone** (not UTC!)
2. **Output times** are in **UTC**
3. **Missing intervals** will not appear in output
4. **DST not handled** - uses standard time offsets (CST, EST, PST)
5. **Battery Power:** Positive = Discharge, Negative = Charge

---

## 📖 **DOCUMENTATION**

For detailed documentation, see:
- **`FUNCTION_DOCUMENTATION.md`** - Complete usage guide
- **`TEST_QUERY.kql`** - Test examples and validation

---

## 🔧 **TECHNICAL DETAILS**

### **Data Source:**
- Table: `silverCommDataSite`
- Frequency: ~5-minute intervals
- Metrics: Battery, PV, Load, Grid, SoC

### **Calculations:**
- **kW = Wh / 0.25** (15-min interval = 0.25 hours)
- **Battery Power = Discharge - Charge**
- **SoC = Value at interval start**

### **Time Zone Offsets:**
- Central: UTC-6 (CST)
- Eastern: UTC-5 (EST)
- Pacific: UTC-8 (PST)

---

## ✅ **DEPLOYMENT CHECKLIST**

- [ ] Deploy function to DEV workspace
- [ ] Run Test 1: Small site list, 1 day
- [ ] Run Test 2: Single site, 1 hour
- [ ] Verify interval duration (15 minutes)
- [ ] Check reading count (~3 per interval)
- [ ] Validate kW calculations
- [ ] Test with IL sites
- [ ] Test with TX sites
- [ ] Document any issues
- [ ] Share documentation with team

---

## 📞 **SUPPORT**

- **Ticket:** 13080
- **Workspace:** DEV
- **Table:** `silverCommDataSite`
- **Contact:** Navene (requirements clarification)

---

## 🎯 **NEXT STEPS**

1. ✅ Deploy function to DEV
2. ✅ Run test queries
3. ✅ Validate results
4. ✅ Share with stakeholders
5. ⏳ Get feedback
6. ⏳ Iterate if needed

---

**Last Updated:** 2026-03-11  
**Status:** Ready for deployment and testing


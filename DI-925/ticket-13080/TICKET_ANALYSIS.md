# TICKET-13080 ANALYSIS & IMPLEMENTATION PLAN

**Date:** 2026-03-11  
**Ticket:** Create Fabric Function to Fetch Site Telemetry Data for Program within Time Range (15-Min Interval)

---

## 📋 **TICKET REQUIREMENTS**

### **Goal:**
Create a Fabric function to retrieve 15-minute interval telemetry data for VPP programs

### **Input Parameters:**
1. **Program Name** (string) - e.g., "IL", "TX"
2. **Site List** (array) - e.g., ["400000225", "400044061", ...]
3. **Start Time** (datetime) - e.g., "2025-03-01 00:00:00"
4. **End Time** (datetime) - e.g., "2025-03-31 23:59:59"
5. **Time Zone** (string) - e.g., "Central", "Eastern"

### **Output Fields:**
1. **Site ID** - Site identifier
2. **Interval Start (UTC)** - 15-min interval start time in UTC
3. **Interval End (UTC)** - 15-min interval end time in UTC
4. **Site Load (kW)** - Total site load
5. **PV Generation (kW)** - Solar generation
6. **Battery Power (kW)** - Battery charge/discharge (positive = discharge, negative = charge)
7. **Battery State of Charge (SoC %)** - Battery SoC percentage

---

## 🔍 **DATA SOURCE ANALYSIS**

### **Table:** `silverCommDataSite`

**Available Columns (from sample data):**
- `siteId` - Site identifier
- `sourceTimestamp` - UTC timestamp
- `oem` - Battery OEM (solaredge, tesla, enphase, etc.)
- **Battery metrics:**
  - `battery_200_IncWhExp` - Battery discharge (Wh incremental)
  - `battery_200_IncWhImp` - Battery charge (Wh incremental)
  - `battery_713_SoC` - State of Charge (%)
- **PV metrics:**
  - `pv_200_IncWhExp` - Solar production (Wh incremental)
- **Grid metrics:**
  - `grid_200_IncWhExp` - Grid export (Wh)
  - `grid_200_IncWhImp` - Grid import (Wh)
- **Load metrics:**
  - `load_200_IncWhExp` - Load consumption (Wh)

**Data Frequency:** ~5-minute intervals (varies by OEM)

---

## 🎯 **IMPLEMENTATION APPROACH**

### **Option 1: KQL Function** ✅ **RECOMMENDED**

**Pros:**
- ✅ Native to Eventhouse
- ✅ Fast query performance
- ✅ Easy to parameterize
- ✅ Can be called from notebooks or other queries
- ✅ Handles time zone conversion well

**Cons:**
- ❌ Limited to KQL syntax
- ❌ May need separate function per program (if site lists are hardcoded)

---

### **Option 2: Python/Spark Function**

**Pros:**
- ✅ More flexible
- ✅ Can handle complex logic
- ✅ Can integrate with other data sources

**Cons:**
- ❌ Slower than KQL
- ❌ More complex to maintain
- ❌ Requires Lakehouse/Notebook environment

---

## 📐 **TECHNICAL DESIGN**

### **15-Minute Interval Aggregation Logic:**

1. **Bin timestamps** into 15-minute intervals
2. **Sum incremental values** (Wh) within each interval
3. **Convert Wh → kW** (divide by interval duration in hours)
4. **Get SoC** at interval start (or average)

### **Formula:**
```
Power (kW) = Energy (Wh) / (Interval Duration in hours)
For 15-min interval: kW = Wh / 0.25
```

### **Time Zone Handling:**
- Input times are in **program time zone**
- Convert to **UTC** for querying
- Output intervals in **UTC**
- Handle DST transitions

---

## 🔧 **IMPLEMENTATION PLAN**

### **Phase 1: Create KQL Function** ✅

**Function Name:** `GetSiteTelemetry15Min`

**Parameters:**
- `@programName: string`
- `@siteList: dynamic` (array of site IDs)
- `@startTime: datetime` (in program timezone)
- `@endTime: datetime` (in program timezone)
- `@timeZone: string` ("Central", "Eastern", etc.)

**Output Schema:**
```
Site_ID: string
Interval_Start_UTC: datetime
Interval_End_UTC: datetime
Site_Load_kW: real
PV_Generation_kW: real
Battery_Power_kW: real
Battery_SoC_Percent: real
```

---

### **Phase 2: Testing**

1. Test with small site list (5-10 sites)
2. Test with 1-day time range
3. Verify 15-minute intervals
4. Verify time zone conversion
5. Verify kW calculations

---

### **Phase 3: Validation**

1. Compare with existing DI-925 hourly data
2. Verify data completeness
3. Check for missing intervals
4. Validate SoC values

---

## ✅ **CONFIRMED REQUIREMENTS** (from Navene's call)

### **1. Workspace:**
- ✅ **DEV** (no write permission on PRODUCTION)

### **2. Site Load Calculation:**
- ✅ Use `load_200_IncWhExp` directly

### **3. Battery Power Sign Convention:**
- ✅ **Positive = Discharge** (standard convention)

### **4. Missing Data Handling:**
- ✅ Handle missing intervals (intervals with no data will not appear in output)

---

## 🚀 **IMPLEMENTATION STATUS**

1. ✅ **Requirements clarified** (Navene's call)
2. ✅ **KQL function created** (`GetSiteTelemetry15Min_Function.kql`)
3. ✅ **Test queries created** (`TEST_QUERY.kql`)
4. ✅ **Documentation created** (`FUNCTION_DOCUMENTATION.md`)
5. ⏳ **Deploy to DEV workspace** (next step)
6. ⏳ **Test with sample data**
7. ⏳ **Validate results**

---

## 📁 **FILES CREATED**

1. **`GetSiteTelemetry15Min_Function.kql`** - KQL function definition
2. **`TEST_QUERY.kql`** - Test queries and validation
3. **`FUNCTION_DOCUMENTATION.md`** - Complete usage documentation
4. **`TICKET_ANALYSIS.md`** - This file (analysis and plan)

---

**Ready for deployment and testing!** 🎯


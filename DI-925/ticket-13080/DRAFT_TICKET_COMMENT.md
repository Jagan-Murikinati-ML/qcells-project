# Draft Ticket Comment - Questions for Clarification

---

## 📋 **TICKET-13080 UPDATE**

Hi Team,

I've started implementing the Fabric function for 15-minute interval telemetry data. After discussion with Juan, we need clarification on the following technical details before finalizing the implementation:

---

## ❓ **QUESTIONS REQUIRING CLARIFICATION:**

### **1. Battery State of Charge (SoC) Aggregation**
For each 15-minute interval, should we use:
- **A.** Earliest reading (SoC at interval start)
- **B.** Latest reading (SoC at interval end)
- **C.** Average across all readings in interval
- **D.** Median value

**Current implementation:** Earliest reading (interval start)

---

### **2. Program Timezone Handling**
How should the function determine the program's timezone?
- **A.** User provides timezone as parameter (e.g., "Central", "Eastern")
- **B.** Lookup timezone from program name (IL → Central, TX → Central)
- **C.** Always use UTC (no timezone conversion)

**Current implementation:** User provides timezone parameter

---

### **3. Input Timestamp Format**
Will input timestamps (startTime, endTime) be provided in:
- **A.** Program timezone (function converts to UTC for querying)
- **B.** UTC (no conversion needed)

**Current implementation:** Assumes program timezone, converts to UTC

---

### **4. Site Load - Sign Convention**
What does positive Site Load represent?
- **A.** Positive = Consumption (standard convention)
- **B.** Positive = Export

**Current implementation:** Positive = Consumption

---

### **5. Battery Power - Sign Convention**
What does positive Battery Power represent?
- **A.** Positive = Discharge (battery providing power), Negative = Charge
- **B.** Positive = Charge, Negative = Discharge

**Current implementation:** Positive = Discharge (standard convention)

---

### **6. Battery Power - Net vs Export Only**
Should Battery Power be:
- **A.** Net power (Discharge - Charge)
- **B.** Export only (Discharge only, ignore charging)
- **C.** Separate columns for Discharge and Charge

**Current implementation:** Net (Discharge - Charge)

**Follow-up:** If net, should we also include separate Discharge and Charge columns?

---

### **7. Site Load - Calculation Method**
Should Site Load use:
- **A.** Export only: `load_200_IncWhExp`
- **B.** Net: `load_200_IncWhExp - load_200_IncWhImp`
- **C.** Both columns

**Current implementation:** Export only (`load_200_IncWhExp`)

**Follow-up:** What does `load_200_IncWhImp` represent in the context of site load?

---

## 📊 **CURRENT IMPLEMENTATION STATUS:**

✅ **Completed:**
- KQL function draft created
- Test queries prepared
- Documentation written
- Using `silverCommDataSite` table in DEV workspace

⏳ **Pending:**
- Clarification on above questions
- Final testing based on confirmed requirements
- Deployment to DEV workspace

---

## 🎯 **NEXT STEPS:**

Once we receive answers to these questions, I will:
1. Update the function based on confirmed requirements
2. Run comprehensive tests
3. Deploy to DEV workspace
4. Share results for validation

---

Please advise on the above questions so we can proceed with the final implementation.

Thanks!


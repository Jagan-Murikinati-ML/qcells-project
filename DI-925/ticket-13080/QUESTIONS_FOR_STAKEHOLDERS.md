# TICKET-13080: Questions for Clarification

**Date:** 2026-03-11  
**From:** Juan's Review  
**Status:** Awaiting Clarification

---

## ❓ **QUESTIONS REQUIRING CLARIFICATION**

---

### **1. Battery State of Charge (SoC) Aggregation**

**Question:** What aggregation method should be used for SoC within each 15-minute interval?

**Options:**
- **A.** Earliest reading (SoC at interval start)
- **B.** Latest reading (SoC at interval end)
- **C.** Average across all readings in interval
- **D.** Median value

**Current Implementation:** Earliest reading (interval start)

**Recommendation:** ?

---

### **2. Program Timezone Handling**

**Question:** How should the function determine the program's timezone?

**Options:**
- **A.** User provides timezone as parameter (e.g., "Central", "Eastern")
- **B.** Lookup timezone from program name (IL → Central, TX → Central, etc.)
- **C.** Always use UTC (no timezone conversion)

**Current Implementation:** User provides timezone parameter

**Recommendation:** ?

---

### **3. Input Timestamp Format**

**Question:** Will input timestamps (startTime, endTime) be provided in program timezone or UTC?

**Options:**
- **A.** Program timezone (function converts to UTC for querying)
- **B.** UTC (no conversion needed)

**Current Implementation:** Assumes program timezone, converts to UTC

**Recommendation:** ?

---

### **4. Site Load - Sign Convention**

**Question:** What does positive Site Load represent?

**Options:**
- **A.** Positive = Consumption (standard convention)
- **B.** Positive = Export

**Current Implementation:** Positive = Consumption

**Recommendation:** ?

---

### **5. Battery Power - Sign Convention**

**Question:** What does positive Battery Power represent?

**Options:**
- **A.** Positive = Discharge (battery providing power), Negative = Charge
- **B.** Positive = Charge, Negative = Discharge

**Current Implementation:** Positive = Discharge (standard convention)

**Recommendation:** ?

---

### **6. Battery Power - Net vs Export Only**

**Question:** Should Battery Power be net (discharge - charge) or export only?

**Options:**
- **A.** Net power (Discharge - Charge)
- **B.** Export only (Discharge only, ignore charging)
- **C.** Separate columns for Discharge and Charge

**Current Implementation:** Net (Discharge - Charge)

**Recommendation:** ?

**Follow-up:** If net, should we also include separate Discharge and Charge columns?

---

### **7. Site Load - Calculation Method**

**Question:** Should Site Load use export only or net (export - import)?

**Current columns available:**
- `load_200_IncWhExp` - Load export/consumption
- `load_200_IncWhImp` - Load import (if applicable)

**Options:**
- **A.** Export only: `load_200_IncWhExp`
- **B.** Net: `load_200_IncWhExp - load_200_IncWhImp`
- **C.** Both columns

**Current Implementation:** Export only (`load_200_IncWhExp`)

**Recommendation:** ?

**Follow-up:** What does `load_200_IncWhImp` represent in the context of site load?

---

## 📊 **CURRENT IMPLEMENTATION SUMMARY**

| Aspect | Current Implementation |
|--------|----------------------|
| **SoC Aggregation** | Earliest reading (interval start) |
| **Timezone Handling** | User provides timezone parameter |
| **Input Timestamps** | Program timezone (converted to UTC) |
| **Site Load Sign** | Positive = Consumption |
| **Battery Power Sign** | Positive = Discharge, Negative = Charge |
| **Battery Power Calc** | Net (Discharge - Charge) |
| **Site Load Calc** | Export only (`load_200_IncWhExp`) |

---

## 🎯 **NEXT STEPS**

1. **Stakeholders review** these questions
2. **Provide answers** for each question
3. **Update function** based on confirmed requirements
4. **Re-test** with new specifications
5. **Deploy** to DEV workspace

---

## 📞 **AWAITING RESPONSE FROM:**

- [ ] Navene (requirements owner)
- [ ] Juan (technical review)
- [ ] Stakeholders (business requirements)

---

**Please provide answers to these questions so we can finalize the implementation.**


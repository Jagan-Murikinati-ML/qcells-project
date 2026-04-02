# Tracing the -258.0 Calculation for Weekend Hour 0

## Output Row We're Analyzing:
```
Month,Year,Hour,Weekdays,AR_Site_ID,Account_Number,Battery_OEM,OEM_Site_ID,Avg_Battery_Discharge_Wh,Avg_Battery_Charge_Wh,Avg_Battery_SOC_Percent,Avg_Grid_Export_Wh,Avg_Grid_Import_Wh,Avg_Solar_Production_Wh,Day_Count
3,2025,0,No,400000225,APPTPO-2409318223,solaredge,400000225,,0.0,68.5447575,3.0,2.5,-258.0,2
```

**Key Values:**
- **Month:** 3 (March)
- **Hour:** 0 (00:00-00:59 UTC)
- **Weekdays:** No (Weekend = Saturday or Sunday)
- **Avg_Solar_Production_Wh:** -258.0
- **Day_Count:** 2 (means 2 weekend days had data for Hour 0)

---

## March 2025 Calendar

```
Sun Mon Tue Wed Thu Fri Sat
                        1
2   3   4   5   6   7   8
9   10  11  12  13  14  15
16  17  18  19  20  21  22
23  24  25  26  27  28  29
30  31
```

**Weekends in March 2025:**
- March 1 (Saturday)
- March 2 (Sunday)
- March 8 (Saturday)
- March 9 (Sunday)
- March 15 (Saturday)
- March 16 (Sunday)
- March 22 (Saturday)
- March 23 (Sunday)
- March 29 (Saturday) ← **Has data**
- March 30 (Sunday) ← **Has data**

**Day_Count = 2** means only 2 weekend days had data for Hour 0.

---

## Raw Data from `data_validate_negative.csv`

### **March 29, 2025 (Saturday) - Hour 0 (00:00-00:59 UTC)**

| Timestamp | pv_200_IncWhExp | Notes |
|-----------|-----------------|-------|
| 2025-03-29 00:03:20 | "" (empty/null) | No data |
| 2025-03-29 00:18:37 | "" (empty/null) | No data |
| 2025-03-29 00:31:47 | "" (empty/null) | No data |
| 2025-03-29 00:48:19 | "" (empty/null) | No data |

**March 29, Hour 0 Total:** All nulls → **sum = 0** (or null)

---

### **March 30, 2025 (Sunday) - Hour 0 (00:00-00:59 UTC)**

| Timestamp | pv_200_IncWhExp | Notes |
|-----------|-----------------|-------|
| 2025-03-30 00:01:59 | "" (empty/null) | No data |
| 2025-03-30 00:15:00 | **-148** | ❌ Negative |
| 2025-03-30 00:30:00 | **-159** | ❌ Negative |
| 2025-03-30 00:45:00 | **-209** | ❌ Negative |

**March 30, Hour 0 Total:** -148 + (-159) + (-209) = **-516 Wh**

---

## Two-Level Aggregation Logic

### **STEP 1: Sum per hour per day**

```kql
| summarize
    Hourly_Solar = sum(pv_200_IncWhExp),
    ...
    by Month, Year, Day, Hour, IsWeekday, AR_Site_ID, Battery_OEM, OEM_Site_ID
```

**Results after Step 1:**

| Month | Year | Day | Hour | IsWeekday | AR_Site_ID | Hourly_Solar |
|-------|------|-----|------|-----------|------------|--------------|
| 3 | 2025 | 29 | 0 | No | 400000225 | 0 (or null) |
| 3 | 2025 | 30 | 0 | No | 400000225 | **-516** |

---

### **STEP 2: Average across all days**

```kql
| summarize
    Avg_Solar_Production_Wh = avg(Hourly_Solar),
    Day_Count = count()
    by Month, Year, Hour, IsWeekday, AR_Site_ID, Battery_OEM, OEM_Site_ID
```

**Calculation:**

```
Avg_Solar_Production_Wh = avg(Hourly_Solar for all weekend days in Hour 0)
                        = avg(0, -516)
                        = (0 + (-516)) / 2
                        = -516 / 2
                        = -258.0 Wh
```

**Day_Count = 2** (March 29 and March 30)

---

## Final Result

```
Month: 3
Year: 2025
Hour: 0
Weekdays: No (Weekend)
AR_Site_ID: 400000225
Avg_Solar_Production_Wh: -258.0
Day_Count: 2
```

✅ **This matches your output exactly!**

---

## Summary

**The -258.0 value comes from:**

1. **March 29 (Saturday), Hour 0:** All null values → sum = 0
2. **March 30 (Sunday), Hour 0:** Three negative readings (-148, -159, -209) → sum = -516
3. **Average of the two days:** (0 + (-516)) / 2 = **-258.0**

**Your aggregation logic is 100% correct!** The negative values are in the source data.


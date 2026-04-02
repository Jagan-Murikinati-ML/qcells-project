# Exact Rows That Produce -258.0

## 🎯 Target Output Row

```csv
Month,Year,Hour,Weekdays,AR_Site_ID,Avg_Solar_Production_Wh,Day_Count
3,2025,0,No,400000225,-258.0,2
```

---

## 📅 March 2025 Weekends - Hour 0 Data

### **Weekend Day 1: March 29, 2025 (Saturday)**

**Raw data rows from `data_validate_negative.csv`:**

```csv
sourceTimestamp,pv_200_IncWhExp
"2025-03-29 00:03:20.000",""
"2025-03-29 00:18:37.000",""
"2025-03-29 00:31:47.000",""
"2025-03-29 00:48:19.000",""
```

**Step 1 Calculation (Sum per hour per day):**
```
Hourly_Solar (March 29, Hour 0) = sum(null, null, null, null) = 0 or null
```

---

### **Weekend Day 2: March 30, 2025 (Sunday)**

**Raw data rows from `data_validate_negative.csv`:**

```csv
sourceTimestamp,pv_200_IncWhExp
"2025-03-30 00:01:59.000",""
"2025-03-30 00:15:00.000","-148"    ← NEGATIVE!
"2025-03-30 00:30:00.000","-159"    ← NEGATIVE!
"2025-03-30 00:45:00.000","-209"    ← NEGATIVE!
```

**Step 1 Calculation (Sum per hour per day):**
```
Hourly_Solar (March 30, Hour 0) = sum(null, -148, -159, -209)
                                 = -148 + (-159) + (-209)
                                 = -516 Wh
```

---

## 🔢 Two-Level Aggregation

### **After Step 1: Hourly totals per day**

| Month | Year | Day | Hour | IsWeekday | AR_Site_ID | Hourly_Solar |
|-------|------|-----|------|-----------|------------|--------------|
| 3 | 2025 | 29 | 0 | No | 400000225 | 0 |
| 3 | 2025 | 30 | 0 | No | 400000225 | **-516** |

---

### **Step 2: Average across days**

```
Avg_Solar_Production_Wh = avg(Hourly_Solar)
                        = avg(0, -516)
                        = (0 + (-516)) / 2
                        = -258.0 Wh

Day_Count = count(days with data)
          = 2
```

---

## ✅ Final Output

```csv
Month,Year,Hour,Weekdays,AR_Site_ID,Avg_Solar_Production_Wh,Day_Count
3,2025,0,No,400000225,-258.0,2
```

---

## 📊 Visual Breakdown

```
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Sum per hour per day                                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  March 29 (Sat), Hour 0:                                    │
│  ┌──────────────────────────────────────────────┐           │
│  │ 00:03 → null                                 │           │
│  │ 00:18 → null                                 │           │
│  │ 00:31 → null                                 │           │
│  │ 00:48 → null                                 │           │
│  └──────────────────────────────────────────────┘           │
│  SUM = 0                                                     │
│                                                              │
│  March 30 (Sun), Hour 0:                                    │
│  ┌──────────────────────────────────────────────┐           │
│  │ 00:01 → null                                 │           │
│  │ 00:15 → -148  ❌                             │           │
│  │ 00:30 → -159  ❌                             │           │
│  │ 00:45 → -209  ❌                             │           │
│  └──────────────────────────────────────────────┘           │
│  SUM = -516                                                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Average across days                                 │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Days with data: 2 (March 29, March 30)                     │
│                                                              │
│  Average = (0 + (-516)) / 2                                 │
│          = -516 / 2                                          │
│          = -258.0 Wh                                         │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Key Insights

1. **Only 2 weekend days** in March 2025 had data for Hour 0 (March 29 & 30)
2. **March 29 had all null values** → treated as 0 in aggregation
3. **March 30 had 3 negative readings** → sum = -516
4. **Average of 2 days:** (0 + (-516)) / 2 = **-258.0**

---

## ❌ Root Cause

The **negative values exist in the raw source data** at these specific timestamps:

- `2025-03-30 00:15:00` → `-148 Wh`
- `2025-03-30 00:30:00` → `-159 Wh`
- `2025-03-30 00:45:00` → `-209 Wh`

**Your aggregation logic is correct!** This is a **SolarEdge data quality issue**.


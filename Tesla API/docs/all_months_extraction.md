# 📋 All Months Extraction - Review Document

**Purpose:** Extract energy production data for all months of 2025 (January - December)  
**Date:** 2026-01-20  
**Status:** 🔍 Under Review

---

## 🎯 Objective

Create a new script that extracts Tesla energy production data for **all 12 months of 2025** without modifying the existing working `extract_january_auto_refresh.py` script.

---

## 📊 Current Situation

### ✅ What We Have

- **Working script:** `extract_january_auto_refresh.py`
- **Extracts:** January 2025 data only
- **Output:** `january_2025_extraction_20260120_1617.json`
- **Status:** Working perfectly ✅

### 🎯 What We Need

- **New script:** `extract_all_months_2025.py`
- **Extracts:** January - December 2025 (12 months)
- **Output:** 12 separate JSON files (one per month)
- **Conversion:** 12 CSV files (one per month)

---

## 🗓️ Month Configuration

### Month Details for 2025

| Month | Number | Name | Start Date | End Date | Days |
|-------|--------|------|------------|----------|------|
| Jan | 1 | January | 2025-01-01 | 2025-01-31 | 31 |
| Feb | 2 | February | 2025-02-01 | 2025-02-28 | 28 (not leap year) |
| Mar | 3 | March | 2025-03-01 | 2025-03-31 | 31 |
| Apr | 4 | April | 2025-04-01 | 2025-04-30 | 30 |
| May | 5 | May | 2025-05-01 | 2025-05-31 | 31 |
| Jun | 6 | June | 2025-06-01 | 2025-06-30 | 30 |
| Jul | 7 | July | 2025-07-01 | 2025-07-31 | 31 |
| Aug | 8 | August | 2025-08-01 | 2025-08-31 | 31 |
| Sep | 9 | September | 2025-09-01 | 2025-09-30 | 30 |
| Oct | 10 | October | 2025-10-01 | 2025-10-31 | 31 |
| Nov | 11 | November | 2025-11-01 | 2025-11-30 | 30 |
| Dec | 12 | December | 2025-12-01 | 2025-12-31 | 31 |

**Note:** 2025 is NOT a leap year, so February has 28 days.

---

## 🔄 Proposed Approach

### **Option 1: Loop Through Months** ⭐ **RECOMMENDED**

**Concept:**
```python
months = [
    (1, 'January', '2025-01-01', '2025-01-31'),
    (2, 'February', '2025-02-01', '2025-02-28'),
    (3, 'March', '2025-03-01', '2025-03-31'),
    # ... etc
]

for month_num, month_name, start_date, end_date in months:
    extract_month_data(month_num, month_name, start_date, end_date)
```

**Pros:**
- ✅ Single script run extracts all months
- ✅ Consistent token management across months
- ✅ One log file for entire process
- ✅ Easy to monitor progress

**Cons:**
- ❌ Long execution time (~4-5 hours for all months)
- ❌ If script crashes, need to resume from specific month

---

### **Option 2: Dynamic Date Calculation**

**Concept:**
```python
from calendar import monthrange

for month in range(1, 13):  # 1 to 12
    year = 2025
    start_date = f"{year}-{month:02d}-01"
    last_day = monthrange(year, month)[1]  # Auto-calculate last day
    end_date = f"{year}-{month:02d}-{last_day}"
    
    extract_month_data(month, start_date, end_date)
```

**Pros:**
- ✅ Automatically calculates month end dates
- ✅ Handles leap years automatically
- ✅ Less hardcoding

**Cons:**
- ❌ Slightly more complex
- ❌ Same long execution time

---

### **Option 3: Separate Script Per Month**

**Concept:**
- Create 12 copies of the script
- Manually run each month separately

**Pros:**
- ✅ Can run months in parallel
- ✅ Easy to resume if one fails

**Cons:**
- ❌ 12 separate scripts to maintain
- ❌ Manual effort to run each
- ❌ Not scalable

---

## 🎯 Recommended Solution: **Option 1 + Option 2 Hybrid**

**Best of both worlds:**
- Use dynamic date calculation (Option 2)
- Loop through all months (Option 1)
- Add resume capability (start from specific month)

---

## 📝 Script Design

### **New Script: `extract_all_months_2025.py`**

#### **Key Features:**

1. **Month Loop:** Iterate through months 1-12
2. **Dynamic Dates:** Auto-calculate start/end dates using `calendar.monthrange()`
3. **Resume Capability:** Start from specific month if needed
4. **Token Management:** Refresh token every 80 sites (same as current)
5. **Separate Output Files:** One JSON per month
6. **Progress Tracking:** Log which month is being processed
7. **Summary Report:** Final summary of all months

---

### **Configuration Section**

```python
# ============================================================================
# CONFIGURATION
# ============================================================================
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

# Extraction settings
YEAR = 2025
START_MONTH = 1      # Start from January (1-12)
END_MONTH = 12       # End at December (1-12)
START_INDEX = 0      # Site index to start from (for resume)

# Token refresh settings
TOKEN_REFRESH_INTERVAL = 80
# ============================================================================
```

**Flexibility:**
- Extract specific months: `START_MONTH = 2, END_MONTH = 6` (Feb-Jun only)
- Resume from specific month: `START_MONTH = 5` (if crashed at May)
- Resume from specific site: `START_INDEX = 450`

---

## 🔧 Core Functions

### **Function 1: `get_month_dates(year, month)`**

**Purpose:** Calculate start and end dates for any month

```python
from calendar import monthrange

def get_month_dates(year, month):
    """
    Get start and end dates for a given month

    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)

    Returns:
        tuple: (start_date, end_date, month_name)
    """
    month_names = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]

    # Get last day of month
    last_day = monthrange(year, month)[1]

    # Format dates
    start_date = f"{year}-{month:02d}-01T00:00:00Z"
    end_date = f"{year}-{month:02d}-{last_day}T23:59:59Z"
    month_name = month_names[month - 1]

    return start_date, end_date, month_name
```

**Example usage:**
```python
start, end, name = get_month_dates(2025, 2)
# Returns: ('2025-02-01T00:00:00Z', '2025-02-28T23:59:59Z', 'February')

start, end, name = get_month_dates(2025, 4)
# Returns: ('2025-04-01T00:00:00Z', '2025-04-30T23:59:59Z', 'April')
```

**Why `monthrange()`?**
- Automatically handles different month lengths (28, 30, 31 days)
- Handles leap years automatically
- No need to hardcode month end dates

---

### **Function 2: `extract_month_data(year, month, site_ids)`**

**Purpose:** Extract data for a single month (all sites)

```python
def extract_month_data(year, month, site_ids):
    """
    Extract energy data for all sites for a specific month

    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)
        site_ids: List of site IDs to process

    Returns:
        list: Results for all sites
    """
    # Get month dates
    start_date, end_date, month_name = get_month_dates(year, month)

    logging.info(f"\n{'='*70}")
    logging.info(f"EXTRACTING {month_name.upper()} {year}")
    logging.info(f"{'='*70}")
    logging.info(f"Date range: {start_date} to {end_date}")
    logging.info(f"Sites to process: {len(site_ids)}")

    results = []

    for i, site_id in enumerate(site_ids, 1):
        # Extract data for this site
        result = extract_site_data(site_id, year, month, month_name, start_date, end_date)
        results.append(result)

        # Log progress
        if i % 10 == 0:
            logging.info(f"  Progress: {i}/{len(site_ids)} sites processed")

        # Rate limiting
        if i % 10 == 0:
            time.sleep(1)

    # Save results
    output_file = f'{month_name.lower()}_{year}_extraction_{datetime.now().strftime("%Y%m%d_%H%M")}.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    logging.info(f"Saved: {output_file}")

    return results
```

---

### **Function 3: `extract_site_data()`**

**Purpose:** Extract data for a single site (modified from current script)

**Changes from current `extract_january_data()`:**
- Accept `year`, `month`, `month_name`, `start_date`, `end_date` as parameters
- Use dynamic dates instead of hardcoded January dates

```python
def extract_site_data(site_id, year, month, month_name, start_date, end_date):
    """
    Extract data for a single site for a specific month
    """
    global SITES_PROCESSED_SINCE_TOKEN

    # Ensure valid token
    token = ensure_valid_token()
    if not token:
        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name,
            'status': 'auth_failed',
            'message': 'Failed to get access token'
        }

    # API parameters (dynamic dates)
    params = {
        'target_id': site_id,
        'signals': 'solar_energy_exported',
        'start_datetime': start_date,  # Dynamic
        'end_datetime': end_date        # Dynamic
    }

    # ... rest of the logic same as extract_january_data()
```

---

## 📂 Output Files

### **JSON Files (12 files)**

```
january_2025_extraction_20260120_1630.json
february_2025_extraction_20260120_1650.json
march_2025_extraction_20260120_1710.json
april_2025_extraction_20260120_1730.json
may_2025_extraction_20260120_1750.json
june_2025_extraction_20260120_1810.json
july_2025_extraction_20260120_1830.json
august_2025_extraction_20260120_1850.json
september_2025_extraction_20260120_1910.json
october_2025_extraction_20260120_1930.json
november_2025_extraction_20260120_1950.json
december_2025_extraction_20260120_2010.json
```

### **CSV Files (12 files - after conversion)**

```
january_2025_tesla_energy_production.csv
february_2025_tesla_energy_production.csv
march_2025_tesla_energy_production.csv
april_2025_tesla_energy_production.csv
may_2025_tesla_energy_production.csv
june_2025_tesla_energy_production.csv
july_2025_tesla_energy_production.csv
august_2025_tesla_energy_production.csv
september_2025_tesla_energy_production.csv
october_2025_tesla_energy_production.csv
november_2025_tesla_energy_production.csv
december_2025_tesla_energy_production.csv
```

---

## ⏱️ Execution Time Estimate

### **Per Month:**
- 791 sites × 1.5 seconds/site = ~1,187 seconds = **~20 minutes**
- Plus delays and token refresh = **~25 minutes per month**

### **All 12 Months:**
- 12 months × 25 minutes = **~5 hours total**

### **Breakdown:**
```
January:   0:00 - 0:25 (25 min)
February:  0:25 - 0:50 (25 min)
March:     0:50 - 1:15 (25 min)
April:     1:15 - 1:40 (25 min)
May:       1:40 - 2:05 (25 min)
June:      2:05 - 2:30 (25 min)
July:      2:30 - 2:55 (25 min)
August:    2:55 - 3:20 (25 min)
September: 3:20 - 3:45 (25 min)
October:   3:45 - 4:10 (25 min)
November:  4:10 - 4:35 (25 min)
December:  4:35 - 5:00 (25 min)
```

**Total: ~5 hours**

---

## 🔄 Main Loop Structure

```python
def main():
    # Load site IDs
    df = pd.read_excel('Tesla_PV_Production_Sites_Asof_Dec25.xlsx')
    all_site_ids = df.iloc[:, 0].dropna().astype(str).tolist()
    site_ids = all_site_ids[START_INDEX:]

    # Get initial token
    get_new_access_token()

    # Track overall progress
    all_results = {}
    start_time = datetime.now()

    # Loop through months
    for month in range(START_MONTH, END_MONTH + 1):
        month_start_time = datetime.now()

        # Extract data for this month
        results = extract_month_data(YEAR, month, site_ids)

        # Store results
        month_name = get_month_dates(YEAR, month)[2]
        all_results[month_name] = results

        # Log month completion
        month_duration = (datetime.now() - month_start_time).total_seconds()
        logging.info(f"{month_name} completed in {month_duration/60:.1f} minutes")

    # Final summary
    total_duration = (datetime.now() - start_time).total_seconds()
    logging.info(f"\n{'='*70}")
    logging.info(f"ALL MONTHS EXTRACTION COMPLETE")
    logging.info(f"{'='*70}")
    logging.info(f"Total time: {total_duration/60:.1f} minutes ({total_duration/3600:.1f} hours)")
    logging.info(f"Months extracted: {END_MONTH - START_MONTH + 1}")
```

---

## 🚨 Error Handling & Resume Capability

### **Scenario 1: Script Crashes at Month 5 (May)**

**Problem:** Script crashes after completing April, during May extraction

**Solution:**
```python
# Edit configuration
START_MONTH = 5  # Resume from May
START_INDEX = 0  # Start from first site
```

**Result:** Extracts May-December only

---

### **Scenario 2: Script Crashes at Site 450 in Month 7 (July)**

**Problem:** Script crashes mid-month

**Solution:**
```python
# Edit configuration
START_MONTH = 7    # Resume from July
START_INDEX = 450  # Resume from site 451
```

**Result:** Completes July (from site 451), then Aug-Dec

---

### **Scenario 3: Extract Specific Months Only**

**Example:** Only extract Q1 (Jan-Mar)

**Solution:**
```python
START_MONTH = 1
END_MONTH = 3
```

**Result:** Extracts January, February, March only

---

## 📊 Progress Tracking

### **Console Output Example:**

```
======================================================================
EXTRACTING JANUARY 2025
======================================================================
Date range: 2025-01-01T00:00:00Z to 2025-01-31T23:59:59Z
Sites to process: 791

[1/791] Processing: 596c7965-36f3-4d39-8b0d-7759d528d4d5
   430.12 kWh
[2/791] Processing: 2d40d3e2-52cb-4ae7-8017-2beaf9c63503
   881.82 kWh
...
  Progress: 100/791 sites processed
...
  Progress: 791/791 sites processed

Saved: january_2025_extraction_20260120_1630.json
January completed in 24.5 minutes

======================================================================
EXTRACTING FEBRUARY 2025
======================================================================
Date range: 2025-02-01T00:00:00Z to 2025-02-28T23:59:59Z
Sites to process: 791
...
```

---

## 🔄 Conversion Workflow

### **After Extraction Completes:**

**Option 1: Convert all months at once (batch script)**

Create `convert_all_months.py`:
```python
import os
import subprocess

json_files = [
    'january_2025_extraction_20260120_1630.json',
    'february_2025_extraction_20260120_1650.json',
    # ... etc
]

for json_file in json_files:
    if os.path.exists(json_file):
        print(f"Converting {json_file}...")
        subprocess.run(['python', 'convert_json_to_csv.py', json_file])
```

**Option 2: Manual conversion (one by one)**
```bash
python convert_json_to_csv.py january_2025_extraction_20260120_1630.json
python convert_json_to_csv.py february_2025_extraction_20260120_1650.json
# ... etc
```

---

## ✅ Advantages of This Approach

1. **✅ Single Run:** Extract all months in one execution
2. **✅ Consistent:** Same logic for all months
3. **✅ Resume Capability:** Can restart from any month
4. **✅ Dynamic Dates:** Auto-calculates month end dates
5. **✅ Progress Tracking:** Clear visibility into progress
6. **✅ Separate Files:** One JSON/CSV per month (easy to manage)
7. **✅ Token Management:** Efficient token refresh across months
8. **✅ No Manual Intervention:** Set it and forget it

---

## ⚠️ Potential Issues & Solutions

### **Issue 1: Long Execution Time (5 hours)**

**Solutions:**
- Run overnight or during off-hours
- Run in background: `nohup python extract_all_months_2025.py &`
- Use screen/tmux session (Linux) or keep terminal open (Windows)

---

### **Issue 2: Network Interruption**

**Solutions:**
- Add retry logic for failed API calls
- Use resume capability (START_MONTH, START_INDEX)
- Save progress after each month

---

### **Issue 3: Token Expiration Mid-Month**

**Solutions:**
- Already handled! Token refreshes every 80 sites
- 791 sites = ~10 token refreshes per month
- No manual intervention needed

---

### **Issue 4: Disk Space**

**Estimate:**
- 12 JSON files × 2-3 MB each = ~30-40 MB
- 12 CSV files × 100 KB each = ~1.2 MB
- Log file: ~5-10 MB
- **Total: ~50 MB** (not an issue)

---

## 📋 Testing Strategy

### **Phase 1: Test with 2 Months, 10 Sites**

```python
START_MONTH = 1
END_MONTH = 2
# In code: site_ids = all_site_ids[0:10]  # First 10 sites only
```

**Expected time:** ~2 minutes
**Purpose:** Verify logic works correctly

---

### **Phase 2: Test with 1 Month, All Sites**

```python
START_MONTH = 1
END_MONTH = 1
# All 791 sites
```

**Expected time:** ~25 minutes
**Purpose:** Verify full month extraction works

---

### **Phase 3: Full Run (All Months, All Sites)**

```python
START_MONTH = 1
END_MONTH = 12
# All 791 sites
```

**Expected time:** ~5 hours
**Purpose:** Production run

---

## 🎯 Final Script Structure

```
extract_all_months_2025.py
│
├── Imports
├── Configuration (CLIENT_ID, SECRET, START_MONTH, END_MONTH)
├── Logging Setup
│
├── get_month_dates(year, month)
├── get_new_access_token()
├── ensure_valid_token()
├── extract_site_data(site_id, year, month, ...)
├── extract_month_data(year, month, site_ids)
│
└── main()
    ├── Load site IDs
    ├── Get initial token
    ├── Loop through months (START_MONTH to END_MONTH)
    │   ├── Extract month data
    │   ├── Save JSON file
    │   └── Log progress
    └── Print final summary
```

---

## 📝 Review Questions

### **Question 1: Output File Naming**

**Current proposal:**
- JSON: `january_2025_extraction_20260120_1630.json`
- CSV: `january_2025_tesla_energy_production.csv`

**Should we:**
- [ ] Keep timestamp in JSON filename? (unique per run)
- [ ] Remove timestamp? (simpler, but overwrites)
- [ ] Add timestamp to CSV too? (for tracking)

---

### **Question 2: Execution Strategy**

**Should we:**
- [ ] Run all 12 months in one go (~5 hours)
- [ ] Run in batches (Q1, Q2, Q3, Q4)
- [ ] Run one month at a time manually

---

### **Question 3: Resume Capability**

**Current design:**
- Can resume from specific month
- Can resume from specific site within month

**Is this sufficient, or do we need:**
- [ ] Automatic resume (detect last completed month)
- [ ] Save checkpoint after each month
- [ ] Manual resume (current design) ✅

---

### **Question 4: Error Handling**

**Should we:**
- [ ] Stop on first error (current behavior)
- [ ] Continue to next month if one fails
- [ ] Retry failed sites at the end

---

### **Question 5: Conversion**

**Should we:**
- [ ] Auto-convert to CSV after each month
- [ ] Convert all at the end (manual)
- [ ] Create batch conversion script

---

## ✅ Next Steps

1. **Review this document** - Discuss questions above
2. **Finalize design decisions** - Answer review questions
3. **Create the script** - `extract_all_months_2025.py`
4. **Test with small dataset** - 2 months, 10 sites
5. **Test with one full month** - January, all sites
6. **Production run** - All months, all sites
7. **Convert to CSV** - All 12 JSON files
8. **Share with Sanjeev** - All 12 CSV files

---

**Ready to discuss and finalize the design?** 🎯



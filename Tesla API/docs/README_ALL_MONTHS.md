# 📘 Tesla Energy Production - All Months Extraction Guide

**Script:** `extract_all_months_2025.py`  
**Purpose:** Extract Tesla solar energy production data for all months of 2025  
**Date:** 2026-01-20

---

## 🎯 Quick Start

### **1. Run the Script (All 12 Months)**

```bash
python extract_all_months_2025.py
```

**What it does:**
- Extracts data for January - December 2025
- Processes all 791 sites
- Creates 12 JSON files (one per month)
- Takes ~5 hours to complete

---

## ⚙️ Configuration

### **Edit `config.json` to Change Settings**

**DO NOT edit the Python script!** All settings are in `config.json`.

---

### **Example 1: Extract Only January**

**Edit `config.json`:**
```json
{
  "extraction": {
    "year": 2025,
    "start_month": 1,
    "end_month": 1,
    "start_index": 0
  }
}
```

**Run:**
```bash
python extract_all_months_2025.py
```

**Output:**
- `output/json/january_2025_extraction.json`

---

### **Example 2: Extract February to June**

**Edit `config.json`:**
```json
{
  "extraction": {
    "year": 2025,
    "start_month": 2,
    "end_month": 6,
    "start_index": 0
  }
}
```

**Output:**
- `output/json/february_2025_extraction.json`
- `output/json/march_2025_extraction.json`
- `output/json/april_2025_extraction.json`
- `output/json/may_2025_extraction.json`
- `output/json/june_2025_extraction.json`

---

### **Example 3: Resume from Site 450 (If Script Crashed)**

**Scenario:** Script crashed at site 450 during July extraction

**Edit `config.json`:**
```json
{
  "extraction": {
    "year": 2025,
    "start_month": 7,
    "end_month": 7,
    "start_index": 450
  }
}
```

**Note:** This will OVERWRITE the existing July file. If you want to keep partial data, manually save it first.

---

### **Example 4: Extract Q1 Only (Jan-Mar)**

**Edit `config.json`:**
```json
{
  "extraction": {
    "year": 2025,
    "start_month": 1,
    "end_month": 3,
    "start_index": 0
  }
}
```

---

### **Example 5: Extract Q4 Only (Oct-Dec)**

**Edit `config.json`:**
```json
{
  "extraction": {
    "year": 2025,
    "start_month": 10,
    "end_month": 12,
    "start_index": 0
  }
}
```

---

## 📂 Output Files

### **Folder Structure:**

```
Tesla API/
├── config.json                          ← Configuration file
├── extract_all_months_2025.py           ← Main script
├── convert_json_to_csv.py               ← Conversion script
│
├── output/
│   ├── json/                            ← JSON outputs
│   │   ├── january_2025_extraction.json
│   │   ├── february_2025_extraction.json
│   │   ├── march_2025_extraction.json
│   │   └── ... (12 files total)
│   │
│   └── csv/                             ← CSV outputs (after conversion)
│       ├── january_2025_tesla_energy_production.csv
│       ├── february_2025_tesla_energy_production.csv
│       └── ... (12 files total)
│
└── logs/                                ← Log files
    └── all_months_extraction_20260120_1630.log
```

---

## 🔄 Convert JSON to CSV

### **Option 1: Convert One Month**

```bash
python convert_json_to_csv.py output/json/january_2025_extraction.json
```

**Output:**
- `output/csv/january_2025_tesla_energy_production.csv`

---

### **Option 2: Convert All Months (Manual)**

```bash
python convert_json_to_csv.py output/json/january_2025_extraction.json
python convert_json_to_csv.py output/json/february_2025_extraction.json
python convert_json_to_csv.py output/json/march_2025_extraction.json
python convert_json_to_csv.py output/json/april_2025_extraction.json
python convert_json_to_csv.py output/json/may_2025_extraction.json
python convert_json_to_csv.py output/json/june_2025_extraction.json
python convert_json_to_csv.py output/json/july_2025_extraction.json
python convert_json_to_csv.py output/json/august_2025_extraction.json
python convert_json_to_csv.py output/json/september_2025_extraction.json
python convert_json_to_csv.py output/json/october_2025_extraction.json
python convert_json_to_csv.py output/json/november_2025_extraction.json
python convert_json_to_csv.py output/json/december_2025_extraction.json
```

---

## ⏱️ Execution Time

| Scope | Sites | Time |
|-------|-------|------|
| 1 month, all sites | 791 | ~25 minutes |
| 3 months (Q1) | 791 × 3 | ~1.5 hours |
| 6 months | 791 × 6 | ~2.5 hours |
| 12 months (full year) | 791 × 12 | ~5 hours |

---

## 📊 Understanding the Output

### **JSON File Structure:**

```json
[
  {
    "site_id": "596c7965-36f3-4d39-8b0d-7759d528d4d5",
    "year": 2025,
    "month": 1,
    "month_name": "January",
    "signal_name": "solar_energy_exported",
    "first_value": 3234173.0,
    "last_value": 3664293.0,
    "first_timestamp": "2025-01-01T00:00:00.000+00:00",
    "last_timestamp": "2025-01-31T23:55:00.000+00:00",
    "monthly_production_wh": 430120.0,
    "monthly_production_kwh": 430.12,
    "data_points_count": 8928,
    "status": "success",
    "message": null
  }
]
```

### **Status Values:**

| Status | Meaning | Example |
|--------|---------|---------|
| `success` | Data extracted successfully | 430.12 kWh produced |
| `no_content` | No data available (204 response) | Site offline or no data |
| `no_production` | Start = End value (no production) | 0 kWh produced |
| `auth_failed` | Authentication failed | Token issue |
| `error` | API error occurred | Network error, 404, etc. |

---

## 🔧 Configuration Reference

### **Full `config.json` Structure:**

```json
{
  "credentials": {
    "client_id": "your-client-id",
    "client_secret": "your-client-secret"
  },
  "extraction": {
    "year": 2025,
    "start_month": 1,        // 1 = January, 12 = December
    "end_month": 12,         // Extract from start_month to end_month
    "start_index": 0         // Site index to start from (0 = first site)
  },
  "api": {
    "base_url": "https://gridlogic-api.sn.tesla.services",
    "token_refresh_interval": 80,    // Refresh token every N sites
    "rate_limit_delay": 1,            // Delay in seconds
    "rate_limit_interval": 10         // Delay every N sites
  },
  "files": {
    "site_list": "Tesla_PV_Production_Sites_Asof_Dec25.xlsx",
    "output_dir": "output",
    "json_dir": "output/json",
    "csv_dir": "output/csv",
    "log_dir": "logs"
  }
}
```

---

## 🚨 Common Scenarios

### **Scenario 1: Script Crashed Mid-Extraction**

**Problem:** Script stopped at site 450 during July

**Solution:**

**Option A: Restart from beginning (simple)**
```json
{
  "extraction": {
    "start_month": 7,
    "end_month": 7,
    "start_index": 0
  }
}
```
**Note:** This will overwrite the partial July file.

**Option B: Resume from site 450**
```json
{
  "extraction": {
    "start_month": 7,
    "end_month": 7,
    "start_index": 450
  }
}
```
**Note:** Save the partial file first, then manually merge later.

---

### **Scenario 2: Only Want Specific Months**

**Example: Extract only summer months (Jun, Jul, Aug)**

```json
{
  "extraction": {
    "start_month": 6,
    "end_month": 8,
    "start_index": 0
  }
}
```

---

### **Scenario 3: Test with Small Dataset**

**Extract January for first 10 sites only:**

1. Edit `config.json`:
```json
{
  "extraction": {
    "start_month": 1,
    "end_month": 1,
    "start_index": 0
  }
}
```

2. Edit `extract_all_months_2025.py` line ~360:
```python
# Change this line:
site_ids = all_site_ids[START_INDEX:]

# To this:
site_ids = all_site_ids[START_INDEX:START_INDEX+10]  # First 10 sites only
```

3. Run the script

**Note:** Remember to change it back for production run!

---

## 📋 Month Reference

| Month Number | Month Name | Days in 2025 |
|--------------|------------|--------------|
| 1 | January | 31 |
| 2 | February | 28 (not leap year) |
| 3 | March | 31 |
| 4 | April | 30 |
| 5 | May | 31 |
| 6 | June | 30 |
| 7 | July | 31 |
| 8 | August | 31 |
| 9 | September | 30 |
| 10 | October | 31 |
| 11 | November | 30 |
| 12 | December | 31 |

**Note:** The script automatically calculates the correct end date for each month using Python's `calendar.monthrange()` function.

---

## ✅ Checklist Before Running

- [ ] `config.json` exists in the same folder as the script
- [ ] `Tesla_PV_Production_Sites_Asof_Dec25.xlsx` exists
- [ ] `start_month` and `end_month` are set correctly (1-12)
- [ ] `start_index` is set to 0 (or resume point)
- [ ] Credentials are correct in `config.json`
- [ ] You have ~5 hours available (for full 12-month run)
- [ ] Internet connection is stable

---

## 🎯 Typical Workflow

### **Step 1: Extract All Months**

```bash
python extract_all_months_2025.py
```

**Wait ~5 hours...**

---

### **Step 2: Verify Output**

Check that all 12 JSON files exist:
```
output/json/january_2025_extraction.json
output/json/february_2025_extraction.json
...
output/json/december_2025_extraction.json
```

---

### **Step 3: Convert to CSV**

Convert each month (one by one or batch):
```bash
python convert_json_to_csv.py output/json/january_2025_extraction.json
python convert_json_to_csv.py output/json/february_2025_extraction.json
# ... etc
```

---

### **Step 4: Share with Sanjeev**

Share the CSV files from `output/csv/` folder:
```
january_2025_tesla_energy_production.csv
february_2025_tesla_energy_production.csv
...
december_2025_tesla_energy_production.csv
```

---

## 🔍 Monitoring Progress

### **Check Log File:**

```bash
# Windows
type logs\all_months_extraction_20260120_1630.log

# Or open in text editor
notepad logs\all_months_extraction_20260120_1630.log
```

### **Log Shows:**
- Current month being processed
- Current site number
- Success/failure status
- Monthly summaries
- Total time elapsed

---

## ❓ FAQ

### **Q1: Can I run multiple months in parallel?**

**A:** No, the script processes months sequentially. This is by design to manage token refresh properly.

---

### **Q2: What if I want to extract data for 2024 or 2026?**

**A:** Change the `year` in `config.json`:
```json
{
  "extraction": {
    "year": 2024
  }
}
```

---

### **Q3: Can I change the output folder?**

**A:** Yes, edit `config.json`:
```json
{
  "files": {
    "json_dir": "my_custom_folder/json",
    "csv_dir": "my_custom_folder/csv"
  }
}
```

---

### **Q4: How do I know if extraction was successful?**

**A:** Check the log file. Look for:
```
ALL MONTHS EXTRACTION COMPLETE
Total time: 302.5 minutes (5.0 hours)
Months extracted: 12
```

---

### **Q5: What if I get authentication errors?**

**A:** Check that your credentials in `config.json` are correct:
```json
{
  "credentials": {
    "client_id": "your-client-id",
    "client_secret": "your-client-secret"
  }
}
```

---

## 🎉 Summary

**To extract all months:**
1. Make sure `config.json` has `start_month: 1` and `end_month: 12`
2. Run: `python extract_all_months_2025.py`
3. Wait ~5 hours
4. Convert JSON to CSV
5. Share CSV files with Sanjeev

**To extract specific months:**
1. Edit `config.json` → change `start_month` and `end_month`
2. Run: `python extract_all_months_2025.py`
3. Convert to CSV

**Simple and flexible!** 🚀

---

**Questions? Check the log file or review this README.** 📘



# 📋 Conversion Script Review - `convert_json_to_csv.py`

**Purpose:** Convert JSON extraction results to CSV format for Sanjeev's team  
**Date:** 2026-01-19  
**Author:** Jagan Murikinati

---

## 📚 Table of Contents

1. [Overview](#overview)
2. [Script Flow](#script-flow)
3. [Input/Output](#inputoutput)
4. [Conversion Logic](#conversion-logic)
5. [Status Mapping](#status-mapping)
6. [Value Conversion](#value-conversion)
7. [How to Modify](#how-to-modify)

---

## 🎯 Overview

### What This Script Does

1. ✅ Reads JSON file from extraction script
2. ✅ Converts Wh to kWh
3. ✅ Simplifies status values
4. ✅ Generates clean CSV with simple filename
5. ✅ Handles zero values correctly (0.0 vs None)
6. ✅ Prints conversion summary

### Key Features

- **Smart Filename:** Auto-generates `january_2025_tesla_energy_production.csv`
- **Zero Handling:** Correctly distinguishes `0.0` (valid) from `None` (missing)
- **Status Simplification:** Maps multiple statuses to 3 categories
- **Unit Conversion:** Wh → kWh with 3 decimal precision

---

## 🔄 Script Flow

```
START
  ↓
1. Read command line argument (JSON filename)
  ↓
2. Check if file exists
  ↓
3. Load JSON data
  ↓
4. Extract month/year from first record
  ↓
5. Generate CSV filename (e.g., january_2025_tesla_energy_production.csv)
  ↓
6. Create CSV file with headers
  ↓
7. FOR EACH JSON RECORD:
     ↓
     7a. Extract site_id, year, month, status
     ↓
     7b. Check status (success/no_content/error)
     ↓
     7c. Convert Wh to kWh (if success)
     ↓
     7d. Handle zero values correctly
     ↓
     7e. Write row to CSV
  ↓
8. Print summary (success/no_content/error counts)
  ↓
9. Print CSV filename
  ↓
END
```

---

## 📥 Input/Output

### Input: JSON File

**Format:** Array of site records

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

### Output: CSV File

**Format:** Comma-separated values

```csv
site_id,year,month,start_value_kwh,end_value_kwh,start_timestamp,end_timestamp,status,message
596c7965-36f3-4d39-8b0d-7759d528d4d5,2025,1,3234.173,3664.293,2025-01-01T00:00:00.000+00:00,2025-01-31T23:55:00.000+00:00,success,
```

**Filename:** `january_2025_tesla_energy_production.csv`

---

## 🔄 Conversion Logic

### Lines 19-48: `convert_json_to_csv()` Function

**Purpose:** Main conversion function

#### Step 1: Read JSON (Lines 30-34)

```python
# Line 31: Open and read JSON file
with open(json_file_path, 'r') as f:
    data = json.load(f)

# Line 34: Print record count
print(f"Loaded {len(data)} records from JSON")
```

**What this does:** Loads entire JSON file into memory as Python list

---

#### Step 2: Generate CSV Filename (Lines 36-47)

```python
# Lines 38-43: Extract month/year from first record
if data and len(data) > 0:
    first_record = data[0]
    year = first_record.get('year', 2025)
    month = first_record.get('month', 1)
    month_name = first_record.get('month_name', 'january').lower()
    csv_file_path = f"{month_name}_{year}_tesla_energy_production.csv"
```

**Example:**
- Input JSON: `january_2025_extraction_20260119_170752.json`
- Output CSV: `january_2025_tesla_energy_production.csv`

**Why this is better:**
- ✅ Simple, predictable filename
- ✅ Easy to identify month/year
- ✅ No timestamp clutter

```python
# Lines 44-47: Fallback if no data
else:
    base_name = os.path.splitext(json_file_path)[0]
    csv_file_path = f"{base_name}.csv"
```

**When fallback is used:** If JSON file is empty

---

#### Step 3: Define CSV Headers (Lines 49-60)

```python
headers = [
    'site_id',           # Tesla site UUID
    'year',              # Year (2025)
    'month',             # Month number (1-12)
    'start_value_kwh',   # First value in kWh
    'end_value_kwh',     # Last value in kWh
    'start_timestamp',   # First timestamp
    'end_timestamp',     # Last timestamp
    'status',            # success/no_content/error
    'message'            # Error message (if any)
]
```

**Column order:** Fixed order for consistency

---

#### Step 4: Process Each Record (Lines 62-135)

```python
# Line 63: Open CSV file for writing
with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=headers)
    writer.writeheader()
```

**What this does:**
- Opens CSV file in write mode
- Creates CSV writer with defined headers
- Writes header row

```python
# Lines 72-77: Extract basic fields from JSON
for record in data:
    site_id = record.get('site_id', '')
    year = record.get('year', '')
    month = record.get('month', '')
    status = record.get('status', '')
    original_message = record.get('message', '')
```

**What `.get()` does:**
- Returns value if key exists
- Returns default (empty string) if key missing
- Prevents KeyError exceptions

```python
# Lines 79-90: Initialize CSV row with empty values
csv_row = {
    'site_id': site_id,
    'year': year,
    'month': month,
    'start_value_kwh': '',
    'end_value_kwh': '',
    'start_timestamp': '',
    'end_timestamp': '',
    'status': '',
    'message': ''
}
```

**Why initialize with empty strings:**
- Ensures all columns exist
- Prevents missing column errors
- Values will be filled based on status

---

## 📊 Status Mapping

### Lines 92-132: Status-Based Conversion

#### Case 1: Success or No Production (Lines 93-114)

```python
if status in ['success', 'no_production']:
    # Lines 95-97: Get values (None as default)
    first_value = record.get('first_value')
    last_value = record.get('last_value')

    # Lines 100-108: Convert Wh to kWh (handle zero correctly)
    if first_value is not None:
        csv_row['start_value_kwh'] = round(first_value / 1000, 3)
    else:
        csv_row['start_value_kwh'] = ''

    if last_value is not None:
        csv_row['end_value_kwh'] = round(last_value / 1000, 3)
    else:
        csv_row['end_value_kwh'] = ''
```

**Critical Fix: Zero Value Handling**

**WRONG (old code):**
```python
csv_row['start_value_kwh'] = round(first_value / 1000, 3) if first_value else ''
```
**Problem:** `if first_value` is `False` when `first_value = 0.0`

**CORRECT (new code):**
```python
if first_value is not None:
    csv_row['start_value_kwh'] = round(first_value / 1000, 3)
else:
    csv_row['start_value_kwh'] = ''
```
**Solution:** Check for `None` explicitly, not truthy/falsy

**Examples:**

| JSON Value | Old Code Result | New Code Result | Correct? |
|------------|----------------|-----------------|----------|
| `0.0` | `''` (empty) | `0.0` | ✅ New |
| `3234173.0` | `3234.173` | `3234.173` | ✅ Both |
| `null` | `''` (empty) | `''` (empty) | ✅ Both |
| Missing | `''` (empty) | `''` (empty) | ✅ Both |

```python
# Lines 110-113: Copy timestamps and set status
csv_row['start_timestamp'] = record.get('first_timestamp', '')
csv_row['end_timestamp'] = record.get('last_timestamp', '')
csv_row['status'] = 'success'
csv_row['message'] = ''
success_count += 1
```

**Status mapping:**
- JSON: `success` → CSV: `success`
- JSON: `no_production` → CSV: `success` (Sanjeev will calculate delta = 0)

---

#### Case 2: No Content (Lines 116-120)

```python
elif status in ['no_content', 'no_data', 'no_data_points']:
    csv_row['status'] = 'no_content'
    csv_row['message'] = 'No data available'
    no_content_count += 1
```

**Status mapping:**
- JSON: `no_content` → CSV: `no_content`
- JSON: `no_data` → CSV: `no_content`
- JSON: `no_data_points` → CSV: `no_content`

**CSV output:**
```csv
site_id,year,month,start_value_kwh,end_value_kwh,start_timestamp,end_timestamp,status,message
abc123,,,,,,,no_content,No data available
```

**Note:** All value columns are empty

---

#### Case 3: Error (Lines 122-126)

```python
elif status == 'error':
    csv_row['status'] = 'error'
    csv_row['message'] = original_message if original_message else 'API request failed'
    error_count += 1
```

**CSV output:**
```csv
site_id,year,month,start_value_kwh,end_value_kwh,start_timestamp,end_timestamp,status,message
xyz789,,,,,,,error,API request failed: 404 Not Found
```

**Note:** Error message preserved for debugging

---

#### Case 4: Unknown Status (Lines 128-132)

```python
else:
    csv_row['status'] = 'error'
    csv_row['message'] = f'Unknown status: {status}'
    error_count += 1
```

**When this happens:** If JSON has unexpected status value

---

## 🔢 Value Conversion

### Wh to kWh Conversion

**Formula:** `kWh = Wh ÷ 1000`

**Precision:** 3 decimal places

**Examples:**

| Wh (JSON) | kWh (CSV) | Calculation |
|-----------|-----------|-------------|
| `3234173.0` | `3234.173` | 3234173 ÷ 1000 = 3234.173 |
| `430120.0` | `430.12` | 430120 ÷ 1000 = 430.120 → `430.12` |
| `0.0` | `0.0` | 0 ÷ 1000 = 0.000 → `0.0` |
| `27252.0` | `27.252` | 27252 ÷ 1000 = 27.252 |

**Why 3 decimals:**
- Balances precision and readability
- 1 Wh = 0.001 kWh (3 decimals needed)
- Avoids unnecessary trailing zeros

---

## 📝 Summary Output

### Lines 137-148: Print Summary

```python
print(f"\n{'='*70}")
print(f"CONVERSION SUMMARY")
print(f"{'='*70}")
print(f"Total records processed: {len(data)}")
print(f"  - Success: {success_count}")
print(f"  - No content: {no_content_count}")
print(f"  - Errors: {error_count}")
print(f"{'='*70}")
print(f"\nCSV file created: {csv_file_path}")
```

**Example output:**
```
======================================================================
CONVERSION SUMMARY
======================================================================
Total records processed: 791
  - Success: 327
  - No content: 460
  - Errors: 4
======================================================================

CSV file created: january_2025_tesla_energy_production.csv
```

---

## 🎬 Main Function

### Lines 151-179: `main()` Function

**Purpose:** Handle command line execution

```python
# Lines 153-157: Check command line arguments
if len(sys.argv) < 2:
    print("Usage: python convert_json_to_csv.py <input_json_file>")
    sys.exit(1)

# Line 159: Get filename from command line
json_file = sys.argv[1]

# Lines 162-164: Check if file exists
if not os.path.exists(json_file):
    print(f"Error: File not found: {json_file}")
    sys.exit(1)

# Lines 167-175: Convert with error handling
try:
    csv_file = convert_json_to_csv(json_file)
    print(f"\n✅ Conversion complete!")
except Exception as e:
    print(f"\n❌ Error during conversion: {str(e)}")
    traceback.print_exc()
    sys.exit(1)
```

**Usage:**
```bash
python convert_json_to_csv.py january_2025_extraction_20260119_170752.json
```

---

## 🔧 How to Modify for Different Use Cases

### 1. Change CSV Filename Format

**Current (Lines 38-43):**
```python
csv_file_path = f"{month_name}_{year}_tesla_energy_production.csv"
```

**Option A: Include timestamp**
```python
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
csv_file_path = f"{month_name}_{year}_tesla_energy_production_{timestamp}.csv"
```
**Output:** `january_2025_tesla_energy_production_20260119_170752.csv`

**Option B: Custom format**
```python
csv_file_path = f"Tesla_Energy_{month_name}_{year}.csv"
```
**Output:** `Tesla_Energy_january_2025.csv`

---

### 2. Change Decimal Precision

**Current (Lines 101, 106):**
```python
csv_row['start_value_kwh'] = round(first_value / 1000, 3)  # 3 decimals
```

**Option A: 2 decimals (less precision)**
```python
csv_row['start_value_kwh'] = round(first_value / 1000, 2)
```
**Example:** `3234.173` → `3234.17`

**Option B: No rounding (full precision)**
```python
csv_row['start_value_kwh'] = first_value / 1000
```
**Example:** `3234.173` → `3234.173000000001` (floating point issues)

---

### 3. Keep Values in Wh (Don't Convert to kWh)

**Change Lines 100-108:**
```python
# Don't divide by 1000
if first_value is not None:
    csv_row['start_value_wh'] = round(first_value, 1)  # Keep in Wh
else:
    csv_row['start_value_wh'] = ''

if last_value is not None:
    csv_row['end_value_wh'] = round(last_value, 1)
else:
    csv_row['end_value_wh'] = ''
```

**Also change headers (Line 54-55):**
```python
'start_value_wh',   # Changed from start_value_kwh
'end_value_wh',     # Changed from end_value_kwh
```

---

### 4. Remove Message Column

**If you don't need error messages:**

**Change headers (Lines 50-60):**
```python
headers = [
    'site_id',
    'year',
    'month',
    'start_value_kwh',
    'end_value_kwh',
    'start_timestamp',
    'end_timestamp',
    'status'
    # Removed 'message'
]
```

**Remove from row initialization (Line 89):**
```python
csv_row = {
    'site_id': site_id,
    'year': year,
    'month': month,
    'start_value_kwh': '',
    'end_value_kwh': '',
    'start_timestamp': '',
    'end_timestamp': '',
    'status': ''
    # Removed 'message': ''
}
```

**Remove message assignments (Lines 113, 119, 125, 131):**
```python
# Delete these lines:
csv_row['message'] = ''
csv_row['message'] = 'No data available'
csv_row['message'] = original_message if original_message else 'API request failed'
csv_row['message'] = f'Unknown status: {status}'
```

---

### 5. Add Monthly Production Column

**If you want to include calculated delta:**

**Add to headers (Line 59):**
```python
headers = [
    'site_id',
    'year',
    'month',
    'start_value_kwh',
    'end_value_kwh',
    'monthly_production_kwh',  # NEW
    'start_timestamp',
    'end_timestamp',
    'status',
    'message'
]
```

**Calculate and add to row (after Line 108):**
```python
# Calculate monthly production
if first_value is not None and last_value is not None:
    production_kwh = round((last_value - first_value) / 1000, 3)
    csv_row['monthly_production_kwh'] = production_kwh
else:
    csv_row['monthly_production_kwh'] = ''
```

---

### 6. Filter Out No Content Sites

**If you only want successful sites in CSV:**

**Add filter before writing row (after Line 132):**
```python
# Only write row if status is success
if csv_row['status'] == 'success':
    writer.writerow(csv_row)
```

**Result:** CSV will only contain sites with data

---

### 7. Split into Multiple CSV Files

**Create separate files for each status:**

```python
# Open 3 CSV files
success_file = open('january_2025_success.csv', 'w', newline='')
no_content_file = open('january_2025_no_content.csv', 'w', newline='')
error_file = open('january_2025_errors.csv', 'w', newline='')

success_writer = csv.DictWriter(success_file, fieldnames=headers)
no_content_writer = csv.DictWriter(no_content_file, fieldnames=headers)
error_writer = csv.DictWriter(error_file, fieldnames=headers)

# Write headers
success_writer.writeheader()
no_content_writer.writeheader()
error_writer.writeheader()

# Write to appropriate file based on status
if csv_row['status'] == 'success':
    success_writer.writerow(csv_row)
elif csv_row['status'] == 'no_content':
    no_content_writer.writerow(csv_row)
else:
    error_writer.writerow(csv_row)

# Close files
success_file.close()
no_content_file.close()
error_file.close()
```

---

### 8. Add Data Validation

**Check for anomalies before writing:**

```python
# After calculating values, add validation
if csv_row['status'] == 'success':
    start = csv_row['start_value_kwh']
    end = csv_row['end_value_kwh']

    # Check if end < start (impossible for cumulative metric)
    if start != '' and end != '' and end < start:
        csv_row['status'] = 'error'
        csv_row['message'] = f'Invalid: end ({end}) < start ({start})'
        error_count += 1
        success_count -= 1
```

---

### 9. Convert to Excel Instead of CSV

**Replace CSV writer with Excel writer:**

```python
import pandas as pd

# After processing all records into a list
df = pd.DataFrame(results)
excel_file = f"{month_name}_{year}_tesla_energy_production.xlsx"
df.to_excel(excel_file, index=False)
```

**Requires:** `pip install openpyxl`

---

### 10. Add Progress Bar

**For large files, show progress:**

```python
from tqdm import tqdm

# Replace line 72:
for record in tqdm(data, desc="Converting"):
    # ... conversion logic ...
```

**Output:**
```
Converting: 100%|████████████| 791/791 [00:01<00:00, 500.23it/s]
```

**Requires:** `pip install tqdm`

---

## 🚨 Common Issues and Solutions

### Issue 1: Empty CSV File

**Symptom:** CSV created but has only headers

**Causes:**
1. JSON file is empty
2. All records filtered out
3. Status values don't match conditions

**Solution:** Check JSON file has data

---

### Issue 2: Wrong Values in CSV

**Symptom:** Values don't match JSON

**Causes:**
1. Wrong field names (e.g., `first_value` vs `start_value`)
2. Conversion error (Wh to kWh)
3. Rounding issues

**Solution:** Print values before writing to debug

---

### Issue 3: UnicodeDecodeError

**Symptom:** Error reading JSON file

**Solution:** Specify encoding
```python
with open(json_file_path, 'r', encoding='utf-8') as f:
```

---

### Issue 4: File Already Exists

**Symptom:** Want to avoid overwriting existing CSV

**Solution:** Check before writing
```python
if os.path.exists(csv_file_path):
    response = input(f"{csv_file_path} exists. Overwrite? (y/n): ")
    if response.lower() != 'y':
        return None
```

---

## ✅ Best Practices

1. **Always backup JSON** before converting
2. **Test with small JSON** first (10-20 records)
3. **Verify CSV output** by opening in Excel
4. **Check summary counts** match expectations
5. **Validate zero values** are handled correctly
6. **Keep JSON and CSV** for reference
7. **Use descriptive filenames** for easy identification

---

## 📊 Performance

**Typical execution time:**
- 791 records
- ~0.001 seconds per record
- **Total: < 1 second**

**Memory usage:**
- Loads entire JSON into memory
- For 791 sites: ~2-3 MB
- Not an issue for this dataset

---

## 📚 Dependencies

```python
import json      # JSON parsing
import csv       # CSV writing
import sys       # Command line arguments
import os        # File operations
from datetime import datetime  # (not used currently)
```

**No external dependencies required!** (uses only Python standard library)

---

## 🎯 Summary

This script:
- ✅ Converts JSON to CSV format
- ✅ Handles zero values correctly (`0.0` vs `None`)
- ✅ Converts Wh to kWh with 3 decimal precision
- ✅ Simplifies status values (3 categories)
- ✅ Generates clean, predictable filenames
- ✅ Provides conversion summary
- ✅ Handles errors gracefully

**Key innovation:** Correct zero value handling prevents data loss for new installations.

---

**End of Conversion Script Review**



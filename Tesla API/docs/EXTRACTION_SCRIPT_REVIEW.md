# 📋 Extraction Script Review - `extract_january_auto_refresh.py`

**Purpose:** Extract historical energy production data from Tesla API for January 2025  
**Date:** 2026-01-19  
**Author:** Jagan Murikinati

---

## 📚 Table of Contents

1. [Overview](#overview)
2. [Script Flow](#script-flow)
3. [Configuration](#configuration)
4. [Authentication System](#authentication-system)
5. [Data Extraction Logic](#data-extraction-logic)
6. [Error Handling](#error-handling)
7. [Logging System](#logging-system)
8. [Output Format](#output-format)
9. [How to Modify](#how-to-modify)

---

## 🎯 Overview

### What This Script Does

1. ✅ Reads 791 Tesla site IDs from Excel file
2. ✅ Authenticates with Tesla API using client credentials
3. ✅ Automatically refreshes access token every 80 sites
4. ✅ Extracts January 2025 energy production data for each site
5. ✅ Saves results to JSON file
6. ✅ Logs all activities to console and log file

### Key Features

- **Auto Token Refresh:** Prevents 401 errors by refreshing token every 80 sites
- **Resume Capability:** Can start from any site index (if interrupted)
- **Comprehensive Logging:** Tracks every API call and result
- **Error Recovery:** Handles API errors gracefully without stopping
- **Rate Limiting:** 1-second delay every 10 requests

---

## 🔄 Script Flow

```
START
  ↓
1. Load Configuration (Client ID, Secret, Settings)
  ↓
2. Setup Logging (Console + File)
  ↓
3. Load Site IDs from Excel
  ↓
4. Get Initial Access Token
  ↓
5. FOR EACH SITE:
     ↓
     5a. Check if token refresh needed (every 80 sites)
     ↓
     5b. Call Tesla API to get January data
     ↓
     5c. Parse response and extract first/last values
     ↓
     5d. Calculate monthly production (last - first)
     ↓
     5e. Save result
     ↓
     5f. Log status
     ↓
     5g. Add delay (every 10 requests)
  ↓
6. Save all results to JSON file
  ↓
7. Print summary statistics
  ↓
END
```

---

## ⚙️ Configuration

### Lines 24-33: Configuration Section

```python
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

TOKEN_REFRESH_INTERVAL = 80  # Get new token every 80 sites
START_INDEX = 0              # Start from this site index (0 = beginning)
```

**What Each Setting Does:**

| Setting | Purpose | Default | When to Change |
|---------|---------|---------|----------------|
| `CLIENT_ID` | Tesla API client identifier | (provided by Robin) | Never (unless Robin provides new credentials) |
| `CLIENT_SECRET` | Tesla API secret key | (provided by Robin) | Never (unless Robin provides new credentials) |
| `TOKEN_REFRESH_INTERVAL` | How often to get new token | 80 sites | If you get 401 errors, reduce to 50 |
| `START_INDEX` | Which site to start from | 0 (beginning) | If script crashes, set to last processed site |

---

## 🔐 Authentication System

### How Tesla API Authentication Works

Tesla uses **OAuth 2.0 Client Credentials** flow:

```
1. Encode credentials → Base64(CLIENT_ID:CLIENT_SECRET)
2. Send to auth endpoint → POST /v1/auth/token
3. Receive access token → Valid for ~100 sites
4. Use token in API calls → Authorization: Bearer <token>
```

### Lines 45-83: `get_new_access_token()` Function

**Purpose:** Get a fresh access token from Tesla API

**Step-by-Step Breakdown:**

```python
# Line 52: Declare global variables (shared across all functions)
global ACCESS_TOKEN, SITES_PROCESSED_SINCE_TOKEN

# Lines 55-57: Encode credentials as Base64
credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
encoded_credentials = base64.b64encode(credentials.encode()).decode()
```
**Example:**
- Input: `"client_id:client_secret"`
- Output: `"Y2xpZW50X2lkOmNsaWVudF9zZWNyZXQ="`

```python
# Lines 59-61: Prepare authentication header
headers = {
    'Authorization': f'Basic {encoded_credentials}'
}
```
**What this does:** Tells Tesla API "I'm authenticating with client credentials"

```python
# Lines 62-64: Prepare request body
data = {
    'grant_type': 'client_credentials'
}
```
**What this does:** Specifies OAuth 2.0 grant type

```python
# Line 68: Make API call to get token
response = requests.post(AUTH_ENDPOINT, headers=headers, data=data, timeout=30)
```
**API Call Details:**
- **Method:** POST
- **URL:** `https://gridlogic-api.sn.tesla.services/v1/auth/token`
- **Timeout:** 30 seconds
- **Headers:** `Authorization: Basic <encoded_credentials>`
- **Body:** `grant_type=client_credentials`

```python
# Line 69: Check if request succeeded
response.raise_for_status()
```
**What this does:** Raises exception if status code is 4xx or 5xx

```python
# Lines 71-72: Extract access token from response
response_data = response.json()
ACCESS_TOKEN = response_data['data']['access_token']
```
**Response Format:**
```json
{
  "data": {
    "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "Bearer",
    "expires_in": 3600
  }
}
```

```python
# Line 73: Reset counter
SITES_PROCESSED_SINCE_TOKEN = 0
```
**Why:** Track how many sites processed since this token was issued

---

### Lines 85-97: `ensure_valid_token()` Function

**Purpose:** Check if we need a new token and get one if needed

```python
# Line 92: Check if token refresh is needed
if ACCESS_TOKEN is None or SITES_PROCESSED_SINCE_TOKEN >= TOKEN_REFRESH_INTERVAL:
```

**When token refresh happens:**
1. ✅ `ACCESS_TOKEN is None` → No token yet (first run)
2. ✅ `SITES_PROCESSED_SINCE_TOKEN >= 80` → Processed 80 sites, time to refresh

**Why refresh every 80 sites?**
- Tesla tokens expire after ~100 sites
- Refreshing at 80 provides safety margin
- Prevents 401 Unauthorized errors

---

## 📊 Data Extraction Logic

### Lines 99-216: `extract_january_data(site_id)` Function

**Purpose:** Extract January 2025 energy data for a single site

**Step-by-Step Breakdown:**

#### Step 1: Ensure Valid Token (Lines 104-111)

```python
# Line 104: Get valid token (auto-refresh if needed)
token = ensure_valid_token()

# Lines 105-111: Handle authentication failure
if not token:
    return {
        'site_id': site_id,
        'status': 'auth_failed',
        'message': 'Failed to get access token'
    }
```

**What this does:** Ensures we have a valid token before making API call

---

#### Step 2: Prepare API Request (Lines 113-120)

```python
# Lines 113-118: Define query parameters
params = {
    'target_id': site_id,
    'signals': 'solar_energy_exported',
    'start_datetime': '2025-01-01T00:00:00Z',
    'end_datetime': '2025-01-31T23:59:59Z'
}

# Line 120: Prepare authorization header
headers = {'Authorization': f'Bearer {token}'}
```

**API Parameters:**
- `target_id`: Site UUID
- `signals`: Metric name (cumulative energy in Wh)
- `start_datetime`: Start of January (UTC)
- `end_datetime`: End of January (UTC)

---

#### Step 3: Handle API Response (Lines 123-168)

**204 No Content (Lines 126-133):**
- Site has no data for January
- Could be new/offline/decommissioned

**401 Unauthorized (Lines 136-139):**
- Token expired
- Force refresh and retry

**Parse Data (Lines 142-168):**
- Extract data points array
- Check if data exists

---

#### Step 4: Calculate Production (Lines 171-181)

```python
first_value = data_points[0]['value']    # Start of month (Wh)
last_value = data_points[-1]['value']    # End of month (Wh)

monthly_production_wh = last_value - first_value
monthly_production_kwh = round(monthly_production_wh / 1000, 2)
```

**Why this works:**
- `solar_energy_exported` is cumulative (always increasing)
- Difference = energy produced during month

---

#### Step 5: Return Result (Lines 191-206)

Returns dictionary with:
- Site ID, year, month
- First/last values and timestamps
- Monthly production (Wh and kWh)
- Status (success/no_production/error)
- Data points count

---

## 🎬 Main Function

### Lines 218-299: `main()` Function

**Purpose:** Orchestrate the entire extraction process

**Step-by-Step:**

#### 1. Print Header (Lines 220-224)
```python
logging.info("="*70)
logging.info("JANUARY 2025 EXTRACTION - AUTO TOKEN REFRESH")
logging.info("="*70)
```

#### 2. Load Site IDs (Lines 227-236)
```python
df = pd.read_excel('Tesla_PV_Production_Sites_Asof_Dec25.xlsx')
all_site_ids = df.iloc[:, 0].dropna().astype(str).tolist()
site_ids = all_site_ids[START_INDEX:]
```

**What this does:**
- Reads Excel file
- Gets first column (site IDs)
- Removes empty rows
- Converts to string list
- Slices from START_INDEX (for resume capability)

#### 3. Get Initial Token (Lines 239-242)
```python
if not get_new_access_token():
    logging.error("❌ Failed to get initial access token. Exiting.")
    return
```

#### 4. Process Each Site (Lines 246-273)
```python
for i, site_id in enumerate(site_ids, 1):
    actual_index = START_INDEX + i
    logging.info(f"[{actual_index}/{len(all_site_ids)}] Processing: {site_id}")

    result = extract_january_data(site_id)
    results.append(result)

    # Log based on status
    if result['status'] == 'success':
        logging.info(f"   {result['monthly_production_kwh']} kWh")
    elif result['status'] == 'no_production':
        logging.warning(f"  ⚠️  No production")
    # ... etc

    # Rate limiting
    if i % 10 == 0:
        time.sleep(1)
```

**Rate Limiting:**
- Every 10 requests → sleep 1 second
- Prevents overwhelming Tesla API
- Total time: ~791 sites ÷ 10 × 1 sec = ~80 seconds of delays

#### 5. Save Results (Lines 278-281)
```python
output_file = f'january_2025_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2)
```

**Filename format:** `january_2025_extraction_20260119_170752.json`

#### 6. Print Summary (Lines 286-298)
```python
status_counts = {}
for result in results:
    status = result['status']
    status_counts[status] = status_counts.get(status, 0) + 1

for status, count in sorted(status_counts.items()):
    logging.info(f"{status}: {count} sites")
```

---

## 📝 Logging System

### Lines 14-22: Logging Configuration

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'january_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
```

**What this does:**
- **Level:** INFO (shows info, warning, error messages)
- **Format:** `2026-01-19 17:07:52 - INFO - Processing site...`
- **Handlers:**
  - `FileHandler`: Saves to log file (e.g., `january_extraction_20260119_170752.log`)
  - `StreamHandler`: Prints to console

**Log Levels Used:**
- `logging.info()` - Normal operations
- `logging.warning()` - Non-critical issues (no production, no content)
- `logging.error()` - Errors (auth failed, API errors)

---

## 📤 Output Format

### JSON Output Structure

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
  },
  ...
]
```

**Possible Status Values:**
- `success` - Data extracted successfully
- `no_production` - Start == End (no production)
- `no_content` - 204 response (no data available)
- `no_data` - Empty response
- `no_data_points` - No data points in response
- `error` - API error
- `auth_failed` - Authentication failed

---

## 🔧 How to Modify for Different Use Cases

### 1. Extract Different Month (e.g., February 2025)

**Lines to change:**

```python
# Line 116-117: Change date range
'start_datetime': '2025-02-01T00:00:00Z',  # Feb 1
'end_datetime': '2025-02-28T23:59:59Z'     # Feb 28 (or 29 for leap year)

# Line 194: Change month number
'month': 2,

# Line 195: Change month name
'month_name': 'February',

# Line 279: Change output filename
output_file = f'february_2025_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

# Line 19: Change log filename
logging.FileHandler(f'february_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
```

**Better approach:** Create a parameterized version that accepts month as input

---

### 2. Extract Different Metric (e.g., Battery Data)

**Line to change:**

```python
# Line 115: Change signal name
'signals': 'battery_energy_exported',  # or other metric
```

**Available signals:**
- `solar_energy_exported` - Solar production
- `battery_energy_exported` - Battery discharge
- `battery_energy_imported` - Battery charge
- `grid_energy_exported` - Export to grid
- `grid_energy_imported` - Import from grid

---

### 3. Change Token Refresh Interval

**Line to change:**

```python
# Line 31: Adjust refresh interval
TOKEN_REFRESH_INTERVAL = 50  # Refresh every 50 sites (more conservative)
```

**When to change:**
- Getting 401 errors → Reduce to 50 or 60
- Want faster execution → Increase to 100 (risky)

---

### 4. Resume from Specific Site

**Scenario:** Script crashed at site 450

**Line to change:**

```python
# Line 32: Set start index
START_INDEX = 450  # Resume from site 451
```

**How to find last processed site:**
1. Check log file for last successful site
2. Count records in JSON output file
3. Set START_INDEX to that number

---

### 5. Change Rate Limiting

**Lines to change:**

```python
# Lines 272-273: Adjust delay
if i % 10 == 0:      # Every 10 requests
    time.sleep(1)    # Sleep 1 second
```

**Options:**
- More aggressive: `if i % 20 == 0: time.sleep(1)` (delay every 20)
- More conservative: `if i % 5 == 0: time.sleep(2)` (delay every 5, sleep 2 sec)
- No delay: Remove these lines (not recommended)

---

### 6. Process Subset of Sites

**Scenario:** Test with first 10 sites

**Line to change:**

```python
# Line 232: Limit sites
site_ids = all_site_ids[START_INDEX:START_INDEX+10]  # Only 10 sites
```

---

### 7. Change Excel File

**Line to change:**

```python
# Line 228: Change filename
df = pd.read_excel('NewSiteList.xlsx')
```

**Requirements:**
- Site IDs must be in first column
- File must be in same directory as script

---

### 8. Add More Logging

**Example: Log API response time**

```python
# After line 123, add:
start_time = time.time()
response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params, timeout=60)
response_time = time.time() - start_time
logging.info(f"  API response time: {response_time:.2f}s")
```

---

### 9. Save to CSV Instead of JSON

**Replace lines 278-281:**

```python
# Save as CSV
import csv
output_file = f'january_2025_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'

with open(output_file, 'w', newline='') as f:
    if results:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
```

---

### 10. Extract Multiple Months in One Run

**Create a loop around the extraction:**

```python
months = [
    (1, 'January', '2025-01-01', '2025-01-31'),
    (2, 'February', '2025-02-01', '2025-02-28'),
    (3, 'March', '2025-03-01', '2025-03-31'),
]

for month_num, month_name, start_date, end_date in months:
    logging.info(f"\n{'='*70}")
    logging.info(f"EXTRACTING {month_name.upper()} 2025")
    logging.info(f"{'='*70}")

    # Update params in extract_january_data() to use these dates
    # ... extraction logic ...
```

---

## 🚨 Common Issues and Solutions

### Issue 1: 401 Unauthorized Errors

**Symptom:** Getting 401 errors frequently

**Solutions:**
1. Reduce `TOKEN_REFRESH_INTERVAL` to 50
2. Check if credentials are correct
3. Check if token is being refreshed properly

---

### Issue 2: Timeout Errors

**Symptom:** `requests.exceptions.Timeout`

**Solutions:**
1. Increase timeout: `timeout=120` (line 123)
2. Check internet connection
3. Tesla API might be slow

---

### Issue 3: SSL Errors

**Symptom:** `SSLError: EOF occurred in violation of protocol`

**Solutions:**
1. Retry the site (usually temporary)
2. Update requests library: `pip install --upgrade requests`
3. Check firewall/proxy settings

---

### Issue 4: Script Crashes Mid-Extraction

**Solutions:**
1. Check log file for last processed site
2. Set `START_INDEX` to resume
3. Add try-except around main loop to prevent crashes

---

### Issue 5: Memory Issues (Large Datasets)

**Symptom:** Script slows down or crashes with many sites

**Solutions:**
1. Save results in batches (every 100 sites)
2. Clear results list periodically
3. Use generator instead of list

---

## 📊 Performance Metrics

**Typical execution time:**
- 791 sites
- ~1.5 seconds per site (API call + processing)
- ~80 seconds of delays (rate limiting)
- **Total: ~20-25 minutes**

**Breakdown:**
- Authentication: ~2 seconds (every 80 sites)
- API calls: ~1.2 seconds per site
- Processing: ~0.3 seconds per site
- Rate limiting: ~80 seconds total

---

## ✅ Best Practices

1. **Always test with small subset first** (10-20 sites)
2. **Monitor log file** during execution
3. **Keep credentials secure** (don't commit to git)
4. **Backup results** before re-running
5. **Use START_INDEX** for resume capability
6. **Check summary** after completion
7. **Validate results** before sharing

---

## 📚 Dependencies

```python
import requests      # HTTP requests
import pandas        # Excel file reading
import json          # JSON handling
import base64        # Credential encoding
from datetime import datetime  # Timestamps
import time          # Delays
import logging       # Logging
```

**Installation:**
```bash
pip install requests pandas openpyxl
```

---

## 🎯 Summary

This script:
- ✅ Authenticates with Tesla API using OAuth 2.0
- ✅ Auto-refreshes token every 80 sites
- ✅ Extracts January 2025 energy data
- ✅ Handles errors gracefully
- ✅ Logs all activities
- ✅ Saves results to JSON
- ✅ Can resume from any point
- ✅ Rate limits to avoid overwhelming API

**Key innovation:** Auto token refresh prevents 401 errors that plagued earlier versions.

---

**End of Extraction Script Review**



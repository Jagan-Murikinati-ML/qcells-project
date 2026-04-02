# Tesla Data Extraction Script - Usage Guide

## Overview
This Python script extracts historical solar production data for 791 Tesla sites for the year 2025 and outputs a single CSV file in **long format**.

## Output Format
The script generates **ONE CSV file** with the following structure:

```csv
oem_name,site_id,year,month,production_kwh
Tesla,596c7965-36f3-4d39-8b0d-7759d528d4d5,2025,01,1234.56
Tesla,596c7965-36f3-4d39-8b0d-7759d528d4d5,2025,02,1456.78
Tesla,596c7965-36f3-4d39-8b0d-7759d528d4d5,2025,03,1678.12
Tesla,2d40d3e2-52cb-4ae7-8017-2beaf9c63503,2025,01,987.34
Tesla,2d40d3e2-52cb-4ae7-8017-2beaf9c63503,2025,02,1102.90
...
```

**Total rows**: 791 sites × 11 months = **8,701 rows** (plus 1 header row)

---

## Prerequisites

### 1. Install Required Libraries
```bash
pip install requests pandas openpyxl
```

### 2. Required Files
- `Tesla_PV_Production_Sites_Asof_Dec25.xlsx` - Excel file with site IDs
- `tesla_data_extraction.py` - The main script

### 3. API Credentials
You need Tesla API credentials from Robin (@myungkyoon.kim)

---

## Setup Instructions

### Step 1: Update API Credentials
Open `tesla_data_extraction.py` and update lines 24-25:

```python
API_USERNAME = "your_actual_username"  # Replace with actual credentials
API_PASSWORD = "your_actual_password"  # Replace with actual credentials
```

### Step 2: Verify Signal Name
The script uses `'solar_energy_exported'` as the signal name. You need to verify this is correct by:

1. First, run the "Get Available Signals" API to see what signals are available:
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/signals?target_id=<test_site_id>' \
--header 'Authorization: Bearer <your_token>'
```

2. Update line 271 in the script with the correct signal name:
```python
SIGNAL_NAME = 'correct_signal_name_here'  # Update this
```

### Step 3: Test with One Site First
Before running for all 791 sites, test with just one site:

1. Modify the `main()` function temporarily:
```python
# In main() function, after loading site_ids:
site_ids = site_ids[:1]  # Test with first site only
MONTHS = [1]  # Test with January only
```

2. Run the script:
```bash
python tesla_data_extraction.py
```

3. Check the output and verify the data looks correct

### Step 4: Update API Response Parsing
After testing, you'll see the actual API response structure in the logs. Update the `calculate_monthly_production()` function (lines 121-150) to match the actual response format.

**Example**: If the API response looks like this:
```json
{
  "telemetry": {
    "data": [
      {"timestamp": "2025-01-01T00:00:00Z", "value": 1000},
      {"timestamp": "2025-01-01T00:15:00Z", "value": 1050},
      ...
    ]
  }
}
```

Update the function accordingly:
```python
values = api_response.get('telemetry', {}).get('data', [])
```

---

## Running the Script

### Full Extraction (All Sites, All Months)
```bash
python tesla_data_extraction.py
```

This will:
1. Load 791 site IDs from the Excel file
2. Authenticate with Tesla API
3. Extract data for each site for Jan-Nov 2025 (8,701 API calls)
4. Save results to a timestamped CSV file
5. Generate a log file (`tesla_extraction.log`)

**Estimated Time**: 
- With 0.5 second delay between calls: ~1.2 hours
- You can adjust the delay in line 271: `delay_seconds=0.5`

---

## Output Files

### 1. CSV File
**Filename**: `tesla_production_2025_YYYYMMDD_HHMMSS.csv`

**Columns**:
- `oem_name`: Always "Tesla"
- `site_id`: Tesla site ID (UUID format)
- `year`: 2025
- `month`: Month in 2-digit format (01-11)
- `production_kwh`: Monthly production in kWh (converted from Wh)

### 2. Log File
**Filename**: `tesla_extraction.log`

Contains detailed logs of:
- Authentication status
- Each API call and response
- Errors and warnings
- Summary statistics

---

## Important Notes

### ⚠️ Before Running for All Sites

1. **VPN Access**: Ensure you have VPN access (Robin mentioned API calls will be blocked without it)

2. **Test API First**: Use Postman or curl to test the API endpoints manually:
   ```bash
   # Get token
   curl --location 'https://gridlogic-api.sn.tesla.services/v1/auth/token' \
   --header 'Authorization: Basic <credentials>' \
   --form 'grant_type="client_credentials"'
   
   # Test one site
   curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/history?target_id=<site_id>&signals=<signal>&start_datetime=2025-01-01T00:00:00Z&end_datetime=2025-01-31T23:59:59Z' \
   --header 'Authorization: Bearer <token>'
   ```

3. **Verify Signal Name**: The correct signal name might be:
   - `solar_energy_exported`
   - `solar_production`
   - `pv_energy`
   - Or something else - check with the "Get Signals" endpoint

4. **Check API Response Structure**: The `calculate_monthly_production()` function needs to be updated based on the actual API response format

5. **Rate Limiting**: The script includes a 0.5-second delay between calls. Adjust if needed based on API rate limits

---

## Troubleshooting

### Issue: Authentication Failed
- Verify credentials are correct
- Check if VPN is connected
- Verify the authorization format (Basic vs Bearer)

### Issue: No Data Returned
- Verify the signal name is correct
- Check date format (must be ISO 8601 with Z suffix)
- Verify site_id is valid

### Issue: Wrong Production Values
- Check if values are cumulative or instantaneous
- Verify Wh to kWh conversion (divide by 1000)
- Check if you need to sum values vs subtract first from last

---

## Next Steps After Extraction

1. **Validate Data**: Compare a few sites against Tesla OEM portal
2. **Check for Anomalies**: Look for sites with 0 production or unusually high/low values
3. **Share with Team**: Send CSV to Sanjeev/Kaifeng for review
4. **Document Issues**: Note any sites with data quality issues

---

## Contact
- **API Issues**: Robin (@myungkyoon.kim)
- **Requirements**: Sanjeev Lakkaraju, Kaifeng Xu
- **Data Validation**: Kaifeng Xu

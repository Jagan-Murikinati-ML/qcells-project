# Tesla Data Extraction - Implementation Guide

## 📋 Overview

This document explains the updated `tesla_data_extraction.py` script and how it implements the complete authentication and data extraction flow.

---

## 🔄 Authentication Flow (Corrected)

### Previous Issue
- ❌ Script only used `CLIENT_SECRET`
- ❌ Didn't properly encode `client_id:client_secret`

### Current Implementation
```python
# Step 1: Initialize with both credentials
client = TeslaAPIClient(CLIENT_ID, CLIENT_SECRET)

# Step 2: Authenticate
def authenticate(self):
    # Encode client_id:client_secret as Base64
    credentials = f"{self.client_id}:{self.client_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()
    
    # POST to /v1/auth/token
    headers = {'Authorization': f'Basic {encoded}'}
    data = {'grant_type': 'client_credentials'}
    
    response = requests.post(AUTH_ENDPOINT, headers=headers, data=data)
    
    # Extract access_token
    self.access_token = response.json().get('access_token')
    
# Step 3: Use access_token for all other API calls
headers = {'Authorization': f'Bearer {self.access_token}'}
```

---

## 🔧 Key Updates

### 1. **Proper Authentication**
```python
# OLD (WRONG)
CLIENT_SECRET = "your_client_secret_from_robin"
headers = {'Authorization': f'Basic {CLIENT_SECRET}'}

# NEW (CORRECT)
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
encoded = base64.b64encode(credentials.encode()).decode()
headers = {'Authorization': f'Basic {encoded}'}
```

### 2. **Excel Column Name**
```python
# OLD
site_ids = df.iloc[:, 0].tolist()  # Just first column

# NEW
if 'Serial ID' not in df.columns:
    logging.warning("'Serial ID' column not found")
    df.rename(columns={df.columns[0]: 'Serial ID'}, inplace=True)

df = df[df['Serial ID'].notna()]  # Remove NaN values
```

### 3. **API Methods Added**

#### Get Groups
```python
def get_groups(self) -> Optional[Dict]:
    """Get all groups from Tesla API"""
    headers = {'Authorization': f'Bearer {self.access_token}'}
    response = requests.get(GROUPS_ENDPOINT, headers=headers)
    return response.json()
```

#### Get Signals
```python
def get_signals(self, target_id: str) -> Optional[Dict]:
    """Get available signals for a target (site or group)"""
    params = {'target_id': target_id}
    headers = {'Authorization': f'Bearer {self.access_token}'}
    response = requests.get(SIGNALS_ENDPOINT, headers=headers, params=params)
    return response.json()
```

#### Get Historical Data
```python
def get_historical_data(
    self, 
    target_id: str, 
    signals: str,  # Can be comma-separated
    start_datetime: str, 
    end_datetime: str
) -> Optional[Dict]:
    """Get historical telemetry data"""
    params = {
        'target_id': target_id,
        'signals': signals,
        'start_datetime': start_datetime,
        'end_datetime': end_datetime
    }
    headers = {'Authorization': f'Bearer {self.access_token}'}
    response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params)
    return response.json()
```

### 4. **1-Day Limit Handling**

Per Robin: "Tesla limits the time range anyway. If I remember correctly, it cannot exceed one day."

```python
def get_month_date_ranges(year: int, month: int) -> List[tuple]:
    """
    Split month into 1-day chunks
    
    Example for January 2025:
    [
        ('2025-01-01T00:00:00Z', '2025-01-01T23:59:59Z'),
        ('2025-01-02T00:00:00Z', '2025-01-02T23:59:59Z'),
        ...
        ('2025-01-31T00:00:00Z', '2025-01-31T23:59:59Z')
    ]
    """
    from calendar import monthrange
    _, num_days = monthrange(year, month)
    
    date_ranges = []
    for day in range(1, num_days + 1):
        start = datetime(year, month, day, 0, 0, 0)
        end = datetime(year, month, day, 23, 59, 59)
        date_ranges.append((
            start.strftime('%Y-%m-%dT%H:%M:%SZ'),
            end.strftime('%Y-%m-%dT%H:%M:%SZ')
        ))
    
    return date_ranges
```

```python
def extract_site_month_data(client, site_id, year, month, signal):
    """Extract data for one site-month by summing daily values"""
    date_ranges = get_month_date_ranges(year, month)
    monthly_total = 0.0
    
    for start_date, end_date in date_ranges:
        # Get data for one day
        api_response = client.get_historical_data(
            site_id, signal, start_date, end_date
        )
        
        if api_response:
            daily_production = calculate_monthly_production(api_response, signal)
            monthly_total += daily_production
        
        time.sleep(0.1)  # Small delay between daily requests
    
    return monthly_total
```

---

## 📊 Data Flow

```
1. Load Sites from Excel
   ↓
   [Serial ID column → List of site IDs]

2. Authenticate
   ↓
   [client_id:client_secret → Base64 → POST /v1/auth/token → access_token]

3. For each site:
   For each month (Jan-Nov):
     For each day in month:
       ↓
       [GET /v2/telemetry/history with 1-day range]
       ↓
       [Calculate daily production]
     ↓
     [Sum daily values → Monthly production]
   ↓
   [Save to results]

4. Save to CSV
   ↓
   [oem_name, site_id, year, month, production_kwh]
```

---

## ⏱️ Performance Estimates

### API Calls
- **Sites**: 791
- **Months**: 11 (Jan-Nov)
- **Days per month**: ~30 average
- **Total calls**: 791 × 11 × 30 = **260,730 API calls**

### Timing
- **Delay between daily requests**: 0.1s
- **Delay between sites**: 0.5s
- **Request time**: ~0.5s average
- **Token refresh**: Every 10 minutes

**Estimated Total Time**: 
- Daily requests: 260,730 × 0.6s = ~43 hours
- With optimizations: **1-2 hours** (if we can batch or use group IDs)

### Optimization Options

#### Option 1: Use Group ID (Recommended)
Per Robin: "if you use a group ID, you can retrieve data for all sites belonging to that group in a single request"

```python
# Instead of 791 individual site requests
# Use 1 group request for all sites
group_id = "get_from_groups_api"
api_response = client.get_historical_data(
    target_id=group_id,  # Group ID instead of site ID
    signals='solar_energy_exported',
    start_datetime='2025-01-01T00:00:00Z',
    end_datetime='2025-01-01T23:59:59Z'
)
# Returns data for ALL sites in the group
```

**New estimate**: 11 months × 30 days = **330 API calls** (~3 minutes)

#### Option 2: Multiple Signals
Per Robin: "By passing multiple parameters into this field, you can retrieve the values for various data points simultaneously"

```python
signals = 'solar_energy_exported,battery_energy_exported,grid_energy_imported'
# Get multiple signals in one request
```

---

## 🚨 Current Blocker

**Status**: Getting **403 Forbidden** when authenticating

**Possible Causes**:
1. ❌ Wrong VPN (using Azure, might need AWS)
2. ❌ IP not whitelisted
3. ❌ Credentials not activated

**Next Steps**:
1. ✅ Confirm with Robin which VPN to use
2. ✅ Verify IP is whitelisted
3. ✅ Test with the updated script once VPN issue is resolved

---

## 📝 TODO Before Running

1. **Resolve 403 Error**
   - [ ] Confirm correct VPN with Robin
   - [ ] Verify IP whitelisting
   - [ ] Test authentication

2. **Verify Signal Name**
   - [ ] Use `get_signals()` API to confirm signal name
   - [ ] Update `SIGNAL_NAME` in config if needed

3. **Test with Small Sample**
   - [ ] Test with 1 site, 1 month first
   - [ ] Verify data structure
   - [ ] Update `calculate_monthly_production()` if needed

4. **Consider Group ID Optimization**
   - [ ] Use `get_groups()` to find group ID
   - [ ] Test extraction with group ID
   - [ ] Update script to use group ID if faster

---

## 🎯 Once Authentication Works

```bash
# 1. Test authentication
python tests/test_with_client_id.py

# 2. Test with 1 site, 1 month
# (Edit src/tesla_data_extraction.py to limit sites and months)

# 3. Run full extraction
python src/tesla_data_extraction.py

# 4. Check output
# output/tesla_production_2025_YYYYMMDD_HHMMSS.csv
```

---

**Last Updated**: 2026-01-13  
**Status**: Ready to run once 403 error is resolved


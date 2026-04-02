# Tesla Solar Production Data Extraction

Extract historical solar energy production data from Tesla GridLogic API for 791 sites across 2025.

## 📁 Project Structure

```
Tesla API/
├── src/                          # Source code
│   └── tesla_data_extraction.py  # Main extraction script
├── config/                       # Configuration files
│   └── credentials.py            # API credentials (DO NOT COMMIT)
├── docs/                         # Documentation
│   └── tesla_api_documentation.md
├── tests/                        # Test scripts
│   ├── test_with_client_id.py
│   ├── test_both_methods.py
│   └── ...
├── output/                       # Output CSV files
├── logs/                         # Log files
├── Tesla_PV_Production_Sites_Asof_Dec25.xlsx  # Input file with site IDs
└── README.md                     # This file
```

## 🔐 Authentication Flow

1. **Get Access Token**
   ```
   POST /v1/auth/token
   Authorization: Basic base64(client_id:client_secret)
   Body: grant_type=client_credentials
   → Returns: access_token (valid for 10 minutes)
   ```

2. **Use Access Token for API Calls**
   ```
   GET /v2/asset/groups
   Authorization: Bearer {access_token}
   ```

## 📊 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/v1/auth/token` | POST | Get OAuth2 access token |
| `/v2/asset/groups` | GET | Get list of site groups |
| `/v2/telemetry/signals?target_id={id}` | GET | Get available data signals for a site/group |
| `/v2/telemetry/history?target_id={id}&signals={signal}&start_datetime={start}&end_datetime={end}` | GET | Get historical production data |

## 🚀 Quick Start

### Prerequisites

1. **VPN Connection**: Connect to Azure VPN (`management-admin-vnet`)
2. **Python 3.8+**: Ensure Python is installed
3. **Dependencies**: Install required packages
   ```bash
   pip install requests pandas openpyxl
   ```

### Setup

1. **Update Credentials** (if needed)
   - Edit `config/credentials.py`
   - Update `CLIENT_ID` and `CLIENT_SECRET`

2. **Verify Input File**
   - Ensure `Tesla_PV_Production_Sites_Asof_Dec25.xlsx` is in the root directory
   - File should have a "Serial ID" column with site IDs

### Run Extraction

```bash
cd "C:\Users\murikinati_j\Desktop\Tesla API"
python src/tesla_data_extraction.py
```

### Expected Output

- **CSV File**: `output/tesla_production_2025_YYYYMMDD_HHMMSS.csv`
- **Log File**: `logs/tesla_extraction_YYYYMMDD_HHMMSS.log`

**CSV Format:**
```csv
oem_name,site_id,year,month,production_kwh
Tesla,SITE001,2025,01,12345.67
Tesla,SITE001,2025,02,11234.56
...
```

## ⚙️ Configuration

Edit `config/credentials.py` to customize:

- **Year**: `YEAR = 2025`
- **Months**: `MONTHS = list(range(1, 12))` (Jan-Nov)
- **Signal**: `SIGNAL_NAME = "solar_energy_exported"`
- **Rate Limiting**: `DELAY_BETWEEN_SITES = 0.5` (seconds)

## 🧪 Testing

Before running the full extraction, test authentication:

```bash
python tests/test_with_client_id.py
```

This will:
1. ✅ Test authentication
2. ✅ Get access token
3. ✅ Test token with Groups API
4. ✅ Display available groups

## 📝 Important Notes

### API Limitations

- **Time Range**: Maximum 1 day per request (per Robin)
- **Token Expiry**: Access tokens expire after 10 minutes
- **Rate Limiting**: Add delays between requests to avoid throttling

### Data Extraction Strategy

Since Tesla API limits to 1 day per request:
1. Each month is split into daily requests (e.g., 31 requests for January)
2. Daily production values are summed to get monthly total
3. For 791 sites × 11 months × ~30 days = ~260,000 API calls
4. **Estimated Time**: 1-2 hours (with 0.1s delay between daily requests)

### Error Handling

- Failed requests are logged and recorded as 0 kWh
- Token auto-refreshes when expired
- All errors logged to `logs/` directory

## 🔧 Troubleshooting

### 403 Forbidden Error

**Issue**: Getting 403 when authenticating

**Solutions**:
1. ✅ Verify VPN connection (must be on Azure VPN)
2. ✅ Check credentials are correct
3. ✅ Contact Robin to verify IP is whitelisted
4. ✅ Confirm credentials are activated

### Authentication Failed

**Issue**: 401 Unauthorized or invalid_client

**Solutions**:
1. ✅ Verify `CLIENT_ID` and `CLIENT_SECRET` in `config/credentials.py`
2. ✅ Check credentials haven't expired
3. ✅ Contact Robin for new credentials

### No Data Returned

**Issue**: API returns empty data

**Solutions**:
1. ✅ Verify signal name with `/v2/telemetry/signals` API
2. ✅ Check date range is valid
3. ✅ Confirm site ID exists in Tesla system

## 📞 Contact

- **Tesla API Support**: Robin (Myungkyoon Kim) - myungkyoon.kim@qcells.com
- **Requirements**: Sanjeev Lakkaraju

## 📄 License

Internal use only - Q CELLS


# Tesla GridLogic API Reference

Quick reference for Tesla API endpoints based on Robin's examples.

---

## 🔐 Authentication

### Get Access Token

**Endpoint**: `POST /v1/auth/token`

**Headers**:
```
Authorization: Basic {base64(client_id:client_secret)}
```

**Body** (form-urlencoded):
```
grant_type=client_credentials
```

**Example**:
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v1/auth/token' \
--header 'Authorization: Basic ZGZlYzJiYzUtMDllNy00OWMxLTg1ZDEtNDFjMjU3ZDM3ZTUzOnRlc2xhX3NlY3JldF82RVItZ1RjOGpvclptMUJ3MmVzOFNSUHh1VHYzZEZQZm9lc2lHa2QxamhzPQ==' \
--form 'grant_type="client_credentials"'
```

**Response**:
```json
{
  "access_token": "eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQi...",
  "token_type": "Bearer",
  "expires_in": 600
}
```

**Notes**:
- Token expires in 10 minutes (600 seconds)
- Use the `access_token` as Bearer token for all subsequent requests

---

## 📊 Get Groups

**Endpoint**: `GET /v2/asset/groups`

**Headers**:
```
Authorization: Bearer {access_token}
```

**Example**:
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/asset/groups' \
--header 'Authorization: Bearer eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQi...'
```

**Response**:
```json
{
  "meta": {
    "request_id": "...",
    "claims_limits": {},
    "pagination": null
  },
  "data": [
    {
      "id": "group-id-1",
      "name": "Group Name",
      "site_count": 100
    }
  ],
  "links": null
}
```

**Use Case**:
- Get group IDs to query multiple sites at once
- Faster than querying individual sites

---

## 🔍 Get Signals

**Endpoint**: `GET /v2/telemetry/signals`

**Parameters**:
- `target_id` (required): Site ID or Group ID

**Headers**:
```
Authorization: Bearer {access_token}
```

**Example**:
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/signals?target_id=6ad7bff4-5c57-4521-a440-5e6501ab59e1' \
--header 'Authorization: Bearer eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQi...'
```

**Response**:
```json
{
  "meta": {...},
  "data": [
    "solar_energy_exported",
    "battery_energy_exported",
    "grid_energy_imported",
    "grid_energy_exported",
    ...
  ],
  "links": null
}
```

**Use Case**:
- Discover available data parameters for a site/group
- Verify signal names before querying historical data

---

## 📈 Get Historical Data

**Endpoint**: `GET /v2/telemetry/history`

**Parameters**:
- `target_id` (required): Site ID or Group ID
- `signals` (required): Signal name(s) - comma-separated for multiple
- `start_datetime` (required): ISO 8601 format (e.g., `2026-01-01T22:00:00Z`)
- `end_datetime` (required): ISO 8601 format (e.g., `2026-01-01T23:20:00Z`)

**Headers**:
```
Authorization: Bearer {access_token}
```

**Example** (Single Signal):
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/history?target_id=3c014c8e-ea9c-4930-8286-cee71ec8efda&signals=battery_energy_exported&start_datetime=2026-01-01T22:00:00Z&end_datetime=2026-01-01T23:20:00Z' \
--header 'Authorization: Bearer eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQi...'
```

**Example** (Multiple Signals):
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/history?target_id=3c014c8e-ea9c-4930-8286-cee71ec8efda&signals=solar_energy_exported,battery_energy_exported&start_datetime=2026-01-01T00:00:00Z&end_datetime=2026-01-01T23:59:59Z' \
--header 'Authorization: Bearer eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQi...'
```

**Response**:
```json
{
  "meta": {
    "request_id": "...",
    "claims_limits": {},
    "pagination": null
  },
  "data": {
    "solar_energy_exported": [
      {
        "timestamp": "2026-01-01T22:00:00Z",
        "value": 12345.67
      },
      {
        "timestamp": "2026-01-01T22:15:00Z",
        "value": 12456.78
      }
    ]
  },
  "links": null
}
```

**Important Notes**:
- ⚠️ **Time range limit**: Maximum 1 day per request (per Robin)
- ⏱️ **Response time**: Increases with number of sites (when using group ID)
- 📊 **Data interval**: Typically 15-minute intervals
- 🔢 **Values**: Usually cumulative in Wh (Watt-hours)

---

## 💡 Tips from Robin

### Using Group ID
> "if you use a group ID, you can retrieve data for all sites belonging to that group in a single request. However, please keep in mind that the response time will increase depending on the number of sites involved."

**Benefit**: 1 request instead of 791 requests  
**Trade-off**: Longer response time

### Multiple Signals
> "By passing multiple parameters into this field, you can retrieve the values for various data points simultaneously."

**Example**:
```
signals=solar_energy_exported,battery_energy_exported,grid_energy_imported
```

### Time Range Limit
> "Tesla limits the time range anyway. If I remember correctly, it cannot exceed one day."

**Solution**: Split monthly requests into daily chunks

### Response Time
> "Based on my experience, it shouldn't take more than a minute to get a response."

**For 800 sites**: ~1 minute per request

---

## 🔧 Common Signals

Based on typical Tesla installations:

| Signal Name | Description | Unit |
|-------------|-------------|------|
| `solar_energy_exported` | Solar energy produced | Wh (cumulative) |
| `battery_energy_exported` | Battery discharge | Wh (cumulative) |
| `battery_energy_imported` | Battery charge | Wh (cumulative) |
| `grid_energy_exported` | Energy sent to grid | Wh (cumulative) |
| `grid_energy_imported` | Energy from grid | Wh (cumulative) |
| `load_energy` | Total load consumption | Wh (cumulative) |

**Note**: Use `get_signals` API to verify exact signal names for your sites.

---

## 🚨 Error Codes

| Code | Error | Cause | Solution |
|------|-------|-------|----------|
| 401 | Unauthorized | Invalid credentials | Check client_id and client_secret |
| 403 | Forbidden | IP not whitelisted or no permission | Verify VPN connection and IP whitelist |
| 404 | Not Found | Invalid target_id or endpoint | Check site/group ID exists |
| 429 | Too Many Requests | Rate limit exceeded | Add delays between requests |
| 500 | Internal Server Error | Tesla API issue | Retry after delay, contact support |

---

## 📞 Support

**Tesla API Contact**: Robin (Myungkyoon Kim)  
**Email**: myungkyoon.kim@qcells.com

---

**Last Updated**: 2026-01-13


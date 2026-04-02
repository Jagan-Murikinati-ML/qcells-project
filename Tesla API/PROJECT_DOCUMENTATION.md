# QCells Solar Production Data Engineering - Project Documentation

## Project Overview

**Client**: QCells  
**Role**: Data Engineer + Power BI Report Builder  
**Project Start Date**: January 2026  
**Primary Contact**: Sanjeev Lakkaraju, Myungkyoon Kim (Robin)

---

## About QCells

QCells is a solar energy company that installs and manages solar systems (solar panels and battery storage) for residential and commercial customers. They work with multiple OEM (Original Equipment Manufacturer) partners:

- **Tesla**
- **SolarEdge**
- **Enphase**
- **SolaX**

QCells acts as the primary point of contact for customers and is responsible for regulatory compliance reporting, including monthly SREC (Solar Renewable Energy Certificate) submissions to government registries.

---

## Business Problem

### Current Challenge
- QCells must report monthly solar production data to SREC reporting registries for compliance
- Currently, production data is **manually downloaded** from each OEM's monitoring portal
- This process is **time-consuming and error-prone**
- Data discrepancies exist between QCells' internal systems (Microsoft Fabric) and OEM portal data

### Objective
Automate the extraction of monthly solar production data from OEM APIs and validate it against:
1. Microsoft Fabric data
2. OEM monitoring portal data

---

## Assigned Jira Tickets

### Main Ticket: DI-564
**Title**: Pull out solar production data for bulk sites via API

**Description**:
- Extract monthly production data for SREC reporting
- Validate Fabric data against OEM monitoring portal data
- Start with October 2025 data extraction
- Cover all OEMs: SolaX, SolarEdge, Enphase, and Tesla (California SREC projects)

**Required Metrics**:
- Month
- Production (Wh)
- OEM Site ID
- Account Number (TPOAPP ID)
- AR Site ID
- TPO Indicator
- Solar System Size (kW)

---

### Subtask: Generate Historical Tesla Solar Energy Production for 2025

**Goal**: Extract historical energy production for 791 Tesla sites for the entire year 2025

**Requirements**:
1. Extract energy production data for **791 Tesla sites** (site IDs provided in `Tesla_PV_Production_Sites_Asof_Dec25.xlsx`)
2. Convert Tesla API response from **Wh to kWh**
3. Generate monthly production data for **January 2025 - November 2025**
4. Build a **recurring monthly job** that is flexible to add new sites
5. API credentials provided by Robin (@myungkyoon.kim)

**Expected Output Format**:

| Tesla Site ID | Jan | Feb | Mar | Apr | May | June | July | Aug | Sep | Oct | Nov |
|---------------|-----|-----|-----|-----|-----|------|------|-----|-----|-----|-----|
| xxx           |     |     |     |     |     |      |      |     |     |     |     |
| xxx           |     |     |     |     |     |      |      |     |     |     |     |

**Timeline**: Estimated 1 day (if no issues arise)

---

## Technical Details

### Tesla API Endpoints

**1. Authentication**
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v1/auth/token' \
--header 'Authorization: Basic xxx' \
--form 'grant_type="client_credentials"'
```

**2. Get Groups**
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/asset/groups' \
--header 'Authorization: Bearer xxx'
```

**3. Get Available Signals**
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/signals?target_id=<site_id>' \
--header 'Authorization: Bearer xxx'
```

**4. Get Historical Data**
```bash
curl --location 'https://gridlogic-api.sn.tesla.services/v2/telemetry/history?target_id=<site_id>&signals=<signal_name>&start_datetime=<start>&end_datetime=<end>' \
--header 'Authorization: Bearer xxx'
```

### API Behavior Notes
- **target_id** can accept either:
  - Individual **site_id** (for single site data)
  - **group_id** (for multiple sites in one request - slower response time)
- **Data Granularity**: 15-minute intervals (no monthly aggregation available)
- **Data Format**: Cumulative values (subtract first value from last value for monthly total)
- **Time Range**: For one month of 15-minute data: ~2,880 data points (15 min × 4 × 24 hours × 30 days)
- **Unit Conversion**: Tesla returns data in **Wh**, must convert to **kWh** (divide by 1000)

---

## Data Quality Findings

### Known Issues (from Kaifeng Xu's analysis)

**Positive Findings**:
- For sites returning non-zero data, quality is excellent
- ~95% of sites have <5% difference vs OEM portal data

**Issues Identified**:
- 16 sites returned **0 production** for October 2025 via API, but Tesla portal showed production for 15 of them
- 1 site (STE20241106-01609) showed ~40% gap between API and portal data

---

## Implementation Approach

### Phase 1: Tesla Historical Data Extraction (Current Task)
1. Read 791 site IDs from Excel file (`Tesla_PV_Production_Sites_Asof_Dec25.xlsx`)
2. Authenticate with Tesla API
3. Loop through each site and extract monthly production data (Jan-Nov 2025)
4. Convert Wh → kWh
5. Structure output in CSV/table format
6. Validate against Tesla OEM portal data

### Phase 2: Recurring Monthly Job
- Build flexible pipeline to add new sites
- Schedule monthly extraction
- Store data in Microsoft Fabric

### Phase 3: Extend to Other OEMs
- SolarEdge (API documentation: Page 23 - Site Power Detailed endpoint)
- Enphase (manual download for now)
- SolaX (manual download for now - known API issues)

---

## OEM-Specific Notes

### SolarEdge
- **API Endpoint**: `/site/{siteId}/powerDetails`
- **Limitation**: One-month maximum per API call
- **Granularity**: 15-minute intervals
- **Issue**: Solar+battery systems show combined power (no separation possible)
- **Workaround**: Monthly aggregation is accurate since most sites charge from solar only
- **Reference**: [SolarEdge Monitoring API Guide](https://knowledge-center.solaredge.com/sites/kc/files/se_monitoring_api.pdf) - Page 23

### SolaX & Enphase
- Bulk download available on monitoring portals
- Operations team handling manually for now
- SolaX has known historical API data issues (under investigation)

---

## Access Requirements

- [x] Jira access
- [ ] VPN access (required for Tesla API calls)
- [ ] Confluence page access
- [x] Tesla API credentials (provided by Robin)
- [ ] Microsoft Fabric access

---

## Key Stakeholders

| Name | Role | Responsibility |
|------|------|----------------|
| Sanjeev Lakkaraju | Manager | Task assignment, Fabric data extraction |
| Myungkyoon Kim (Robin) | Technical Lead | API credentials, training, technical guidance |
| Kaifeng Xu | Business Analyst | Site lists, data validation, requirements |
| Shuai Zhang | Engineering Lead | OEM coordination, API investigations |
| Naveen Siddalingaswamy | Engineering | Data quality investigations |

---

## Next Steps

1. ✅ Review Jira tickets and understand requirements
2. ⏳ Obtain VPN access for Tesla API
3. ⏳ Set up development environment (Python, Postman)
4. ⏳ Test Tesla API authentication and data retrieval
5. ⏳ Develop Python script to extract 791 sites × 11 months data
6. ⏳ Convert Wh → kWh and format output
7. ⏳ Validate results against Tesla portal data
8. ⏳ Deliver CSV/table output to stakeholders

---

## Questions & Clarifications

### Answered
- **Output format**: CSV file in long format or wide format (table) - TBD with Sanjeev
- **API granularity**: 15-minute intervals (no monthly option)
- **Data calculation**: Cumulative values - subtract first from last for monthly total
- **Site ID handling**: Read from Excel file, loop through in Python script

### Pending
- Preferred output format: Long format CSV vs Wide format table?
- VPN setup process and timeline
- Fabric ingestion requirements (if applicable)
- Validation criteria and acceptable variance thresholds

---

## Project Timeline

| Phase | Task | Estimated Duration | Status |
|-------|------|-------------------|--------|
| 1 | Environment setup & access | 1 day | In Progress |
| 2 | Tesla API integration & testing | 1 day | Not Started |
| 3 | Historical data extraction (791 sites) | 1 day | Not Started |
| 4 | Data validation & delivery | 1 day | Not Started |
| 5 | Recurring job development | 2-3 days | Not Started |
| 6 | Extend to other OEMs | TBD | Not Started |

---

## Technical Stack

- **Language**: Python
- **API Testing**: Postman
- **Data Storage**: Microsoft Fabric
- **Reporting**: Power BI
- **Version Control**: Git
- **Data Format**: CSV, Excel

---

## Meeting Notes & Key Decisions

### Short-term Solution (SREC 2025 Reporting)
- **Tesla sites**: Use API to extract monthly production data using lifetime production energy metric
- **SolaX/Enphase sites**: Operations team will handle manually via portal bulk download
- **SolarEdge sites**: Waiting for confirmation on correct API metric; may use portal download

### Long-term Solution
- Address data quality issues from connectors
- Investigate root cause of discrepancies between API and OEM portals
- Continue pushing OEMs to fix known issues

### Current Issues Across OEMs
- **All OEMs**: Discrepancies between connector data and OEM portal data
- **SolarEdge**: Production calculations inaccurate; waiting for correct API metric confirmation
- **SolaX**: Known issues with historical API data (under investigation by SolaX)

---

*Last Updated: January 12, 2026*


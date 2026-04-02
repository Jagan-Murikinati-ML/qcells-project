@Sanjeev Lakkaraju @Shuai Zhang 

Hi Sanjeev,

Shuai has requested further investigation into the negative energy values appearing in the battery telemetry data.

**Current Findings:**
I've analyzed the raw data from `silverCommDataSite` table and confirmed that negative values exist in the source telemetry (not from aggregation logic).

**Summary:**
- **SolarEdge:** ~0.15% of records show negative discharge/charge values (11,929 occurrences across 402 sites)
- **Tesla:** ~0.02% of records show negative values (707 occurrences across 44 sites)
- **Solax:** <0.01% of records show negative values

**Root Cause Investigation Needed:**
Since I don't have visibility into the device configurations or OEM integration details, I need your help to investigate the root cause. This could be related to:
- CT sensor installation/configuration issues
- OEM API reporting issues
- Meter configuration at site level

**Request:**
Could you please help investigate why these negative values are appearing in the raw telemetry data? I've attached the detailed analysis (`negitive_discharge_count_req_2.csv`) showing the breakdown by OEM.

I'll continue working on the TX data extraction while this investigation is in progress.

Thank you!


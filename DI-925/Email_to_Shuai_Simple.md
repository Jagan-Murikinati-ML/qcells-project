**Subject:** DI-925 - Version 2 Dataset Ready (Central Time + Hour-Beginning SOC)

---

Hi Shuai,

Thank you for reviewing the IL dataset and for the detailed feedback. I have prepared **Version 2** of the dataset incorporating your requirements. Please see the updates below.

**1. Timezone Conversion to Central Time**

The dataset has been updated to convert timestamps from **UTC to Central Time (CT)** with proper Daylight Saving Time handling:

* **Mar 9 – Nov 2, 2025:** UTC-5 (Central Daylight Time)
* **Nov 3, 2025 – Mar 8, 2026:** UTC-6 (Central Standard Time)

All hourly aggregations in the V2 dataset are now aligned to **Illinois local time**.

**2. SOC at Hour-Beginning Timestamp**

The SOC calculation has been updated from hourly average to **SOC at the beginning of each hour**. For each hour, the SOC value from the earliest reading within that hour is captured and then averaged across all days in the month.

**3. Aggregation Methodology**

The query follows a two-level aggregation approach:

* **Step 1:** Sum all 15-minute readings within each hour for each day (e.g., readings at 14:00, 14:15, 14:30, 14:45)

* **Step 2:** Average those hourly totals across all days in the month (e.g., average of all weekday Hour-14 totals for March 2025)

This produces the **Average Battery Discharge Energy (for the whole hour)** and other hourly metrics as requested.

I've attached both query versions (V1 and V2) for your review:
* **IL_QUERY.kql** – Version 1 (UTC timezone, hourly avg SOC)
* **IL_QUERY_v2.kql** – Version 2 (Central Time, hour-beginning SOC)

**4. Enphase Data**

After validating the provided site list, I confirmed that there are **no Enphase batteries in the IL data**.

Breakdown of sites with data (524 total):

* SolarEdge: 439 sites (83.8%)
* Tesla: 75 sites (14.3%)
* Solax: 10 sites (1.9%)
* Enphase: 0 sites

I've shared this finding with Sanjeev and Juan to confirm whether this is due to program enrollment or a data availability issue.

**5. Negative Battery Values**

I observed a small number of negative values in the raw telemetry data (not caused by the aggregation logic).

Preliminary findings:

* SolarEdge: ~0.15% of records
* Tesla: ~0.02% of records
* Solax: <0.01% of records

I am currently investigating the root cause and have attached an initial summary for reference.

**Attachments**

1. IL_battery_discharge_data_v2_FINAL.csv – Updated dataset
2. IL_QUERY.kql – Version 1 query
3. IL_QUERY_v2.kql – Version 2 query with updates
4. negitive_discharge_count_req_2.csv – Negative values analysis

**Dataset Summary**

* Total rows: 161,783
* Unique sites: 524 (88.1% of 595 enrolled sites)
* Time period: March 2025 – February 2026
* Timezone: Central Time (with DST handling)
* SOC: Hour-beginning value
* Source interval: 15-minute readings aggregated to hourly

**Next Steps**

If needed, I would be happy to walk through the dataset and validation on a **call Monday (March 10)**. Please let me know if the V2 dataset meets your requirements or if any further adjustments are needed.

Best regards,
Jagan Mohan Reddy Murikinati


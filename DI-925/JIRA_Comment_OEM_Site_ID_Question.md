@Sanjeev Lakkaraju @Juan Camilo Gonzalez Angarita

Hi Sanjeev and Juan,

Shuai identified that the **OEM Site ID** column in the IL dataset is currently showing the same value as the **AR Site ID**.

**Current Implementation:**
I'm using `assetId` field from the `silverCommDataSite` table for OEM Site ID:
```kql
by Month, Year, Day, Hour, IsWeekday,
   AR_Site_ID = siteId,
   Battery_OEM = oem,
   OEM_Site_ID = assetId
```

**Issue:**
In the output, both columns show the same value:
- AR_Site_ID: 400000225
- OEM_Site_ID: 400000225 (should be the SolarEdge-specific site ID)

**Verification:**
I ran a check query and confirmed that `siteId` and `assetId` are returning the same values for the IL sites:

| AR_Site_ID | OEM_Site_ID (assetId) | Battery_OEM | Are They Same? |
|------------|----------------------|-------------|----------------|
| 400000225 | 400000225 | solaredge | YES - SAME ❌ |
| 400044061 | 400044061 | tesla | YES - SAME ❌ |
| 400045928 | 400045928 | solaredge | YES - SAME ❌ |
| 400048175 | 400048175 | solaredge | YES - SAME ❌ |

This confirms that `assetId` is returning the same value as `siteId` for both SolarEdge and Tesla sites.

**Question:**
Could you please confirm which field in the `silverCommDataSite` table contains the **OEM-specific site identifier** (e.g., SolarEdge site ID, Tesla site ID)?

Is `assetId` the correct field, or should I be using a different column?

I want to ensure the corrected dataset includes the proper OEM Site IDs before delivering the final version to Shuai.

Thank you!


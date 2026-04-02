@Shuai Zhang Thanks for the detailed review and feedback.

**Update:**

I have prepared an updated version of the IL dataset incorporating your requested changes and shared it via email along with both query versions for review.

**Key updates implemented:**

**Timezone adjustment:**
Timestamps have been converted from UTC to Illinois local time (Central Time) with proper Daylight Saving Time handling:
• Mar 9 – Nov 2, 2025: UTC-5 (CDT)
• Nov 3, 2025 – Mar 8, 2026: UTC-6 (CST)

**SOC calculation:**
SOC logic has been updated to use the SOC value at the hour-beginning timestamp instead of the hourly average.

**Aggregation methodology:**
Confirmed that the query follows the two-level aggregation approach as requested:
• Step 1: Sum all 15-minute readings within each hour for each day
• Step 2: Average those hourly totals across all days in the month (segmented by weekday/weekend)

This methodology was used in the original dataset and remains unchanged in the updated version. Both query versions (**IL_QUERY.kql** and **IL_QUERY_v2.kql**) have been shared for your review.

**Additional observations from the extracted data:**

**Enphase batteries:**
No Enphase sites appear in the IL dataset based on the provided site list and extracted data. I have shared this finding with the team to confirm whether this is due to program enrollment or a data availability issue.

**Negative values:**
Some negative battery and solar energy values appear in the raw telemetry data (primarily SolarEdge sites). These values originate from the source telemetry rather than the aggregation logic. I am continuing to investigate the root cause and have shared preliminary analysis in the email.

Please let me know if any additional adjustments are needed after your review.


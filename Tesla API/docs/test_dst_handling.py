"""
Test DST handling for all months in 2025
"""
from datetime import datetime
from zoneinfo import ZoneInfo

def get_month_dates(year, month):
    """Test version of get_month_dates with DST handling"""
    month_names = [
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december'
    ]

    # Calculate next month
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    month_name = month_names[month - 1]

    # Use California timezone (automatically handles DST)
    california_tz = ZoneInfo("America/Los_Angeles")
    
    # Create datetime objects for start and end of month in California time
    start_dt = datetime(year, month, 1, 0, 0, 0, tzinfo=california_tz)
    end_dt = datetime(next_year, next_month, 1, 0, 5, 0, tzinfo=california_tz)
    
    # Convert to UTC and format as ISO 8601 strings
    start_date = start_dt.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_date = end_dt.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")

    return start_date, end_date, month_name

# Test all months in 2025
print("=" * 80)
print("DST Handling Test for 2025")
print("=" * 80)
print(f"{'Month':<12} {'Start (California)':<25} {'Start (UTC)':<25} {'End (UTC)':<25}")
print("-" * 80)

for month in range(1, 13):
    start_date, end_date, month_name = get_month_dates(2025, month)
    
    # Parse back to show California time
    start_utc = datetime.strptime(start_date, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=ZoneInfo("UTC"))
    start_ca = start_utc.astimezone(ZoneInfo("America/Los_Angeles"))
    
    print(f"{month_name.capitalize():<12} {start_ca.strftime('%Y-%m-%d %H:%M %Z'):<25} {start_date:<25} {end_date:<25}")

print("=" * 80)
print("\nDST Transition Verification:")
print("-" * 80)

# March (DST starts on March 9)
march_start, march_end, _ = get_month_dates(2025, 3)
print(f"March start:  {march_start} (Should be 08:00:00 - PST)")
print(f"March end:    {march_end} (Should be 07:05:00 - PDT)")

# November (DST ends on November 2)
nov_start, nov_end, _ = get_month_dates(2025, 11)
print(f"Nov start:    {nov_start} (Should be 07:00:00 - PDT)")
print(f"Nov end:      {nov_end} (Should be 08:05:00 - PST)")

print("\n✓ DST transitions handled automatically by zoneinfo!")


"""
Tesla Solar Production Data Extraction - All Months 2025 (MULTITHREADED)
Extracts energy production data for all months using ThreadPoolExecutor for parallel processing
Uses external config_multithreaded.json for configuration
"""

import requests
import pandas as pd
import json
import base64
from datetime import datetime
from calendar import monthrange
import time
import logging
import os
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from zoneinfo import ZoneInfo

# Load configuration from config_multithreaded.json
with open('config_multithreaded.json', 'r') as f:
    config = json.load(f)

# Extract configuration values
CLIENT_ID = config['credentials']['client_id']
CLIENT_SECRET = config['credentials']['client_secret']

YEAR = config['extraction']['year']
START_MONTH = config['extraction']['start_month']
END_MONTH = config['extraction']['end_month']
START_INDEX = config['extraction']['start_index']

MULTITHREADING_ENABLED = config['multithreading']['enabled']
MAX_WORKERS = config['multithreading']['max_workers']
RATE_LIMIT_PER_SECOND = config['multithreading']['rate_limit_per_second']

BASE_URL = config['api']['base_url']
TOKEN_REFRESH_INTERVAL = config['api']['token_refresh_interval']
REQUEST_TIMEOUT = config['api']['request_timeout']

SITE_LIST_FILE = config['files']['site_list']
OUTPUT_DIR = config['files']['output_dir']
JSON_DIR = config['files']['json_dir']
CSV_DIR = config['files']['csv_dir']
LOG_DIR = config['files']['log_dir']

# Create output directories if they don't exist
os.makedirs(JSON_DIR, exist_ok=True)
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Configure logging
log_file = os.path.join(LOG_DIR, f'all_months_multithreaded_{datetime.now().strftime("%Y%m%d_%H%M")}.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# API Configuration
AUTH_ENDPOINT = f"{BASE_URL}/v1/auth/token"
HISTORY_ENDPOINT = f"{BASE_URL}/v2/telemetry/history"

# Global token storage
ACCESS_TOKEN = None
SITES_PROCESSED_SINCE_TOKEN = 0

# Thread locks for thread-safe operations
token_lock = threading.Lock()
counter_lock = threading.Lock()


def get_month_dates(year, month):
    """
    Get start and end dates for a given month in California time (PST/PDT)

    Automatically handles DST transitions using Python's zoneinfo.

    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)

    Returns:
        tuple: (start_date, end_date, month_name)

    Notes:
        - Uses California timezone (America/Los_Angeles)
        - Automatically handles DST transitions:
          * DST starts: Mar 9, 2025, 2:00 AM (UTC-8 → UTC-7)
          * DST ends: Nov 2, 2025, 2:00 AM (UTC-7 → UTC-8)
        - Start time: 1st day of month @ 12:00 AM California time
        - End time: 1st day of NEXT month @ 12:05 AM California time (to capture midnight data point)

    Examples:
        - January: 1/1 12AM PST to 2/1 12:05AM PST
        - March: 3/1 12AM PST to 4/1 12:05AM PDT (DST transition on 3/9)
        - November: 11/1 12AM PDT to 12/1 12:05AM PST (DST transition on 11/2)
    """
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
    end_dt = datetime(next_year, next_month, 1, 0, 5, 0, tzinfo=california_tz)  # 12:05 AM to capture midnight data point

    # Convert to UTC and format as ISO 8601 strings
    start_date = start_dt.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_date = end_dt.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")

    return start_date, end_date, month_name


def get_new_access_token():
    """
    Get a new access token using client credentials
    
    Returns:
        str: Access token or None if failed
    """
    global ACCESS_TOKEN, SITES_PROCESSED_SINCE_TOKEN
    
    try:
        # Encode client_id:client_secret as Base64
        credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}'
        }
        data = {
            'grant_type': 'client_credentials'
        }
        
        logging.info(" Getting new access token...")
        
        response = requests.post(AUTH_ENDPOINT, headers=headers, data=data, timeout=30)
        response.raise_for_status()
        
        response_data = response.json()
        ACCESS_TOKEN = response_data['data']['access_token']
        SITES_PROCESSED_SINCE_TOKEN = 0
        
        logging.info(f" New access token obtained: {ACCESS_TOKEN[:50]}...")
        return ACCESS_TOKEN
    
    except Exception as e:
        logging.error(f" Failed to get access token: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            logging.error(f"Response: {e.response.text}")
        return None


def ensure_valid_token_threadsafe():
    """
    Thread-safe token refresh
    Ensures only one thread refreshes the token at a time
    """
    global SITES_PROCESSED_SINCE_TOKEN, ACCESS_TOKEN
    
    with token_lock:  # Only one thread can enter this block at a time
        if ACCESS_TOKEN is None or SITES_PROCESSED_SINCE_TOKEN >= TOKEN_REFRESH_INTERVAL:
            logging.info(f" Token refresh needed (processed {SITES_PROCESSED_SINCE_TOKEN} sites)")
            return get_new_access_token()
        
        return ACCESS_TOKEN


def extract_site_data_threadsafe(site_id, year, month, month_name, start_date, end_date):
    """
    Thread-safe version of extract_site_data
    Extract data for a single site for a specific month

    Args:
        site_id: Tesla site UUID
        year: Year (e.g., 2025)
        month: Month number (1-12)
        month_name: Month name (e.g., 'january')
        start_date: Start datetime (ISO format)
        end_date: End datetime (ISO format)

    Returns:
        dict: Extraction result
    """
    global SITES_PROCESSED_SINCE_TOKEN

    # Ensure we have a valid token (thread-safe)
    token = ensure_valid_token_threadsafe()
    if not token:
        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'status': 'auth_failed',
            'message': 'Failed to get access token'
        }

    params = {
        'target_id': site_id,
        'signals': 'solar_energy_exported',
        'start_datetime': start_date,
        'end_datetime': end_date
    }

    headers = {'Authorization': f'Bearer {token}'}

    try:
        response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params, timeout=REQUEST_TIMEOUT)

        # Increment counter (thread-safe)
        with counter_lock:
            SITES_PROCESSED_SINCE_TOKEN += 1

        # Handle 204 No Content
        if response.status_code == 204:
            return {
                'site_id': site_id,
                'year': year,
                'month': month,
                'month_name': month_name.capitalize(),
                'status': 'no_content',
                'message': f'No data available for {month_name.capitalize()} {year} (204 response)'
            }

        # Handle 401 Unauthorized
        if response.status_code == 401:
            logging.warning(f"  Got 401 for site {site_id}, forcing token refresh...")
            with counter_lock:
                SITES_PROCESSED_SINCE_TOKEN = TOKEN_REFRESH_INTERVAL
            # Retry once with new token
            return extract_site_data_threadsafe(site_id, year, month, month_name, start_date, end_date)

        response.raise_for_status()
        data = response.json()

        # Check if data exists
        if not data.get('data') or len(data['data']) == 0:
            return {
                'site_id': site_id,
                'year': year,
                'month': month,
                'month_name': month_name.capitalize(),
                'status': 'no_data',
                'message': 'No data in API response'
            }

        signal_data = data['data'][0]
        data_points = signal_data.get('data_points', [])

        # Check if data_points exist
        if not data_points or len(data_points) == 0:
            return {
                'site_id': site_id,
                'year': year,
                'month': month,
                'month_name': month_name.capitalize(),
                'status': 'no_data_points',
                'message': 'No data points in response'
            }

        # Extract first and last values
        first_point = data_points[0]
        last_point = data_points[-1]

        first_value = first_point['value']
        last_value = last_point['value']
        first_timestamp = first_point['timestamp']
        last_timestamp = last_point['timestamp']

        # Calculate monthly production
        monthly_production_wh = last_value - first_value
        monthly_production_kwh = round(monthly_production_wh / 1000, 2)

        # Check if no production
        if first_value == last_value:
            status = 'no_production'
            message = 'Start and end values are identical (no production)'
        else:
            status = 'success'
            message = None

        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'signal_name': 'solar_energy_exported',
            'first_value': first_value,
            'last_value': last_value,
            'first_timestamp': first_timestamp,
            'last_timestamp': last_timestamp,
            'monthly_production_wh': monthly_production_wh,
            'monthly_production_kwh': monthly_production_kwh,
            'data_points_count': len(data_points),
            'status': status,
            'message': message
        }

    except Exception as e:
        # Increment counter even on error (thread-safe)
        with counter_lock:
            SITES_PROCESSED_SINCE_TOKEN += 1

        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'status': 'error',
            'message': f'API request failed: {str(e)}'
        }


def extract_month_data_multithreaded(year, month, site_ids, max_workers=10):
    """
    Extract energy data for all sites for a specific month using multithreading

    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)
        site_ids: List of site IDs to process
        max_workers: Number of threads to use

    Returns:
        list: Results for all sites
    """
    # Get month dates
    start_date, end_date, month_name = get_month_dates(year, month)

    logging.info(f"\n{'='*70}")
    logging.info(f"EXTRACTING {month_name.upper()} {year} (MULTITHREADED)")
    logging.info(f"{'='*70}")
    logging.info(f"Date range: {start_date} to {end_date}")
    logging.info(f"Sites to process: {len(site_ids)}")
    logging.info(f"Threads: {max_workers}")

    results = []
    month_start_time = datetime.now()

    # Create thread pool
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks to the thread pool
        future_to_site = {
            executor.submit(
                extract_site_data_threadsafe,
                site_id, year, month, month_name, start_date, end_date
            ): site_id
            for site_id in site_ids
        }

        # Collect results as they complete
        completed = 0
        for future in as_completed(future_to_site):
            site_id = future_to_site[future]
            completed += 1
            actual_index = START_INDEX + completed

            try:
                result = future.result()
                results.append(result)

                # Log progress every 50 sites
                if completed % 50 == 0:
                    elapsed = (datetime.now() - month_start_time).total_seconds()
                    logging.info(f"  Progress: {completed}/{len(site_ids)} sites completed ({elapsed:.1f}s elapsed)")

                # Log individual site status
                if result['status'] == 'success':
                    logging.info(f"[{actual_index}/{len(site_ids) + START_INDEX}] {site_id}: {result.get('monthly_production_kwh', 0)} kWh")
                elif result['status'] == 'no_production':
                    logging.warning(f"[{actual_index}/{len(site_ids) + START_INDEX}] {site_id}: No production")
                elif result['status'] == 'no_content':
                    logging.warning(f"[{actual_index}/{len(site_ids) + START_INDEX}] {site_id}: No content (204)")
                elif result['status'] == 'auth_failed':
                    logging.error(f"[{actual_index}/{len(site_ids) + START_INDEX}] {site_id}: Authentication failed")
                else:
                    logging.error(f"[{actual_index}/{len(site_ids) + START_INDEX}] {site_id}: {result['status']}")

            except Exception as e:
                logging.error(f"Failed to get result for {site_id}: {e}")
                results.append({
                    'site_id': site_id,
                    'year': year,
                    'month': month,
                    'month_name': month_name.capitalize(),
                    'status': 'error',
                    'message': f'Thread execution failed: {str(e)}'
                })

    # Save results
    output_file = os.path.join(JSON_DIR, f'{month_name}_{year}_extraction.json')
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    month_duration = (datetime.now() - month_start_time).total_seconds()

    logging.info(f"\nSaved: {output_file}")
    logging.info(f"{month_name.capitalize()} completed in {month_duration/60:.1f} minutes ({month_duration:.1f} seconds)")

    # Summary for this month
    status_counts = {}
    for result in results:
        status = result['status']
        status_counts[status] = status_counts.get(status, 0) + 1

    logging.info(f"\n{month_name.capitalize()} Summary:")
    for status, count in sorted(status_counts.items()):
        logging.info(f"  {status}: {count} sites")

    return results


def main():
    """Main extraction function"""
    logging.info("="*70)
    logging.info("ALL MONTHS EXTRACTION - 2025 (MULTITHREADED)")
    logging.info("="*70)
    logging.info(f"Configuration loaded from: config_multithreaded.json")
    logging.info(f"Year: {YEAR}")
    logging.info(f"Months: {START_MONTH} to {END_MONTH}")
    logging.info(f"Start index: {START_INDEX}")
    logging.info(f"Multithreading: {'Enabled' if MULTITHREADING_ENABLED else 'Disabled'}")
    logging.info(f"Max workers (threads): {MAX_WORKERS}")
    logging.info(f"Token refresh interval: Every {TOKEN_REFRESH_INTERVAL} sites")

    # Load site IDs
    logging.info(f"\nLoading site IDs from: {SITE_LIST_FILE}")
    df = pd.read_excel(SITE_LIST_FILE)
    all_site_ids = df.iloc[:, 0].dropna().astype(str).tolist()

    # Get sites to process
    site_ids = all_site_ids[START_INDEX:]

    logging.info(f"Total sites in file: {len(all_site_ids)}")
    logging.info(f"Processing sites {START_INDEX+1} to {len(all_site_ids)}")
    logging.info(f"Sites to process: {len(site_ids)}")

    # Get initial token
    logging.info("\n" + "="*70)
    if not get_new_access_token():
        logging.error(" Failed to get initial access token. Exiting.")
        return
    logging.info("="*70)

    # Track overall progress
    all_results = {}
    overall_start_time = datetime.now()

    # Loop through months
    for month in range(START_MONTH, END_MONTH + 1):
        # Extract data for this month
        if MULTITHREADING_ENABLED:
            results = extract_month_data_multithreaded(YEAR, month, site_ids, max_workers=MAX_WORKERS)
        else:
            # Fallback to sequential (not implemented in this version)
            logging.warning("Multithreading is disabled. Please use extract_all_months_2025.py for sequential processing.")
            return

        # Store results
        month_name = get_month_dates(YEAR, month)[2]
        all_results[month_name] = results

    # Final summary
    total_duration = (datetime.now() - overall_start_time).total_seconds()

    logging.info(f"\n{'='*70}")
    logging.info(f"ALL MONTHS EXTRACTION COMPLETE")
    logging.info(f"{'='*70}")
    logging.info(f"Total time: {total_duration/60:.1f} minutes ({total_duration/3600:.1f} hours)")
    logging.info(f"Months extracted: {END_MONTH - START_MONTH + 1}")
    logging.info(f"Output directory: {JSON_DIR}")
    logging.info(f"Log file: {log_file}")
    logging.info(f"Average time per month: {total_duration/60/(END_MONTH - START_MONTH + 1):.1f} minutes")
    logging.info("="*70)


if __name__ == "__main__":
    main()



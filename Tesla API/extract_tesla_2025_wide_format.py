"""
Tesla Solar Production Data Extraction - All Months 2025 (WIDE FORMAT)
Extracts energy production data for all months using ThreadPoolExecutor for parallel processing
Outputs single CSV file in wide format (pivot table style)
Uses external config_wide_format.json for configuration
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

# Load configuration from config_wide_format.json
with open('config_wide_format.json', 'r') as f:
    config = json.load(f)

# Extract configuration values
CLIENT_ID = config['credentials']['client_id']
CLIENT_SECRET = config['credentials']['client_secret']

YEAR = config['extraction']['year']
START_MONTH = config['extraction']['start_month']
END_MONTH = config['extraction']['end_month']
START_INDEX = config['extraction']['start_index']
END_INDEX = config['extraction']['end_index']

MAX_WORKERS = config['multithreading']['max_workers']

JSON_OUTPUT_DIR = config['output']['json_dir']
CSV_OUTPUT_DIR = config['output']['csv_dir']
CSV_FILENAME = config['output']['csv_filename']
LOG_DIR = config['output']['log_dir']

BASE_URL = config['api']['base_url']
SIGNAL_NAME = config['api']['signal_name']
REQUEST_TIMEOUT = config['api']['request_timeout']
TOKEN_REFRESH_INTERVAL = config['api']['token_refresh_interval']

# Construct API endpoints
AUTH_ENDPOINT = f"{BASE_URL}/v1/auth/token"
HISTORY_ENDPOINT = f"{BASE_URL}/v2/telemetry/history"

EXCEL_FILE = config['input']['excel_file']
SHEET_NAME = config['input']['sheet_name']
SITE_ID_COLUMN = config['input']['site_id_column']

# Create output directories
os.makedirs(JSON_OUTPUT_DIR, exist_ok=True)
os.makedirs(CSV_OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Setup logging
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
log_file = os.path.join(LOG_DIR, f'extraction_{timestamp}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

# Global variables for token management (thread-safe)
ACCESS_TOKEN = None
SITES_PROCESSED_SINCE_TOKEN = 0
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

        logging.info("Getting new access token...")

        response = requests.post(AUTH_ENDPOINT, headers=headers, data=data, timeout=30)
        response.raise_for_status()

        response_data = response.json()
        ACCESS_TOKEN = response_data['data']['access_token']
        SITES_PROCESSED_SINCE_TOKEN = 0

        logging.info(f"[OK] New access token obtained")
        return ACCESS_TOKEN

    except Exception as e:
        logging.error(f"Failed to get access token: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            logging.error(f"Response: {e.response.text}")
        return None


def ensure_valid_token_threadsafe():
    """
    Thread-safe function to ensure we have a valid access token
    Refreshes token if needed (every TOKEN_REFRESH_INTERVAL sites)

    Returns:
        str: Valid access token or None if failed
    """
    global ACCESS_TOKEN, SITES_PROCESSED_SINCE_TOKEN

    with token_lock:
        # Get new token if we don't have one or if we've processed enough sites
        if ACCESS_TOKEN is None or SITES_PROCESSED_SINCE_TOKEN >= TOKEN_REFRESH_INTERVAL:
            logging.info(f"Getting new access token (sites processed: {SITES_PROCESSED_SINCE_TOKEN})...")
            ACCESS_TOKEN = get_new_access_token()
            if ACCESS_TOKEN:
                SITES_PROCESSED_SINCE_TOKEN = 0
                logging.info("[OK] New access token obtained")
            else:
                logging.error("[ERROR] Failed to get access token")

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
        'signals': SIGNAL_NAME,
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
        monthly_production_kwh = round(monthly_production_wh / 1000, 3)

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
            'signal_name': SIGNAL_NAME,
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

    except requests.exceptions.RequestException as e:
        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'status': 'error',
            'message': f'API request failed: {e}'
        }
    except Exception as e:
        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'status': 'error',
            'message': f'Unexpected error: {e}'
        }


def extract_month_data(site_ids, year, month):
    """
    Extract data for all sites for a specific month using multithreading

    Args:
        site_ids: List of Tesla site UUIDs
        year: Year (e.g., 2025)
        month: Month number (1-12)

    Returns:
        list: List of extraction results
    """
    start_date, end_date, month_name = get_month_dates(year, month)

    logging.info(f"\n{'='*80}")
    logging.info(f"Extracting {month_name.upper()} {year}")
    logging.info(f"{'='*80}")
    logging.info(f"Date range: {start_date} to {end_date}")
    logging.info(f"Sites to process: {len(site_ids)}")
    logging.info(f"Using {MAX_WORKERS} worker threads")

    results = []
    completed = 0

    # Use ThreadPoolExecutor for parallel processing
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all tasks
        future_to_site = {
            executor.submit(
                extract_site_data_threadsafe,
                site_id, year, month, month_name, start_date, end_date
            ): site_id
            for site_id in site_ids
        }

        # Process completed tasks
        for future in as_completed(future_to_site):
            site_id = future_to_site[future]
            try:
                result = future.result()
                results.append(result)
                completed += 1

                # Log progress every 50 sites
                if completed % 50 == 0:
                    logging.info(f"Progress: {completed}/{len(site_ids)} sites processed")

            except Exception as e:
                logging.error(f"Error processing site {site_id}: {e}")
                results.append({
                    'site_id': site_id,
                    'year': year,
                    'month': month,
                    'month_name': month_name.capitalize(),
                    'status': 'error',
                    'message': f'Thread execution error: {e}'
                })
                completed += 1

    # Summary statistics
    status_counts = {}
    for result in results:
        status = result.get('status', 'unknown')
        status_counts[status] = status_counts.get(status, 0) + 1

    logging.info(f"\n{month_name.capitalize()} Summary:")
    for status, count in sorted(status_counts.items()):
        logging.info(f"  {status}: {count} sites")

    return results


def save_month_results(results, year, month, month_name):
    """
    Save month results to JSON file

    Args:
        results: List of extraction results
        year: Year (e.g., 2025)
        month: Month number (1-12)
        month_name: Month name (e.g., 'january')
    """
    output_file = os.path.join(JSON_OUTPUT_DIR, f'{month_name}_{year}_extraction.json')

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    logging.info(f"[OK] Saved to: {output_file}")


def main():
    """Main execution function"""

    logging.info("="*80)
    logging.info("TESLA 2025 ENERGY PRODUCTION EXTRACTION - WIDE FORMAT")
    logging.info("="*80)
    logging.info(f"Configuration file: config_wide_format.json")
    logging.info(f"Year: {YEAR}")
    logging.info(f"Months: {START_MONTH} to {END_MONTH}")
    logging.info(f"Max workers: {MAX_WORKERS}")
    logging.info(f"Output: {CSV_FILENAME}")
    logging.info("="*80)

    # Read site IDs from Excel
    logging.info(f"\nReading site IDs from: {EXCEL_FILE}")
    try:
        df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
        all_site_ids = df[SITE_ID_COLUMN].dropna().tolist()
        logging.info(f"[OK] Found {len(all_site_ids)} site IDs in Excel")
    except Exception as e:
        logging.error(f"[ERROR] Failed to read Excel file: {e}")
        return

    # Apply index filtering if specified
    if END_INDEX is not None:
        site_ids = all_site_ids[START_INDEX:END_INDEX]
        logging.info(f"Processing sites {START_INDEX} to {END_INDEX} ({len(site_ids)} sites)")
    else:
        site_ids = all_site_ids[START_INDEX:]
        logging.info(f"Processing sites from index {START_INDEX} ({len(site_ids)} sites)")

    # Extract data for each month
    start_time = time.time()

    for month in range(START_MONTH, END_MONTH + 1):
        month_names = [
            'january', 'february', 'march', 'april', 'may', 'june',
            'july', 'august', 'september', 'october', 'november', 'december'
        ]
        month_name = month_names[month - 1]

        # Extract month data
        results = extract_month_data(site_ids, YEAR, month)

        # Save to JSON
        save_month_results(results, YEAR, month, month_name)

    # Calculate total time
    end_time = time.time()
    total_time = end_time - start_time
    minutes = int(total_time // 60)
    seconds = int(total_time % 60)

    logging.info("\n" + "="*80)
    logging.info("EXTRACTION COMPLETE!")
    logging.info("="*80)
    logging.info(f"Total time: {minutes} minutes {seconds} seconds")
    logging.info(f"JSON files saved to: {JSON_OUTPUT_DIR}")
    logging.info(f"\nNext step: Run convert_json_to_csv_wide.py to create {CSV_FILENAME}")
    logging.info("="*80)


if __name__ == "__main__":
    main()


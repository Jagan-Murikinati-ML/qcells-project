"""
Tesla Solar Production Data Extraction - All Months 2025
Extracts energy production data for all months (January - December 2025)
Uses external config.json for configuration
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

# Load configuration from config.json
with open('config.json', 'r') as f:
    config = json.load(f)

# Extract configuration values
CLIENT_ID = config['credentials']['client_id']
CLIENT_SECRET = config['credentials']['client_secret']

YEAR = config['extraction']['year']
START_MONTH = config['extraction']['start_month']
END_MONTH = config['extraction']['end_month']
START_INDEX = config['extraction']['start_index']

BASE_URL = config['api']['base_url']
TOKEN_REFRESH_INTERVAL = config['api']['token_refresh_interval']
RATE_LIMIT_DELAY = config['api']['rate_limit_delay']
RATE_LIMIT_INTERVAL = config['api']['rate_limit_interval']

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
log_file = os.path.join(LOG_DIR, f'all_months_extraction_{datetime.now().strftime("%Y%m%d_%H%M")}.log')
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


def get_month_dates(year, month):
    """
    Get start and end dates for a given month
    
    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)
    
    Returns:
        tuple: (start_date, end_date, month_name)
    """
    month_names = [
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december'
    ]
    
    # Get last day of month
    last_day = monthrange(year, month)[1]
    
    # Format dates
    start_date = f"{year}-{month:02d}-01T00:00:00Z"
    end_date = f"{year}-{month:02d}-{last_day}T23:59:59Z"
    month_name = month_names[month - 1]
    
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


def ensure_valid_token():
    """
    Ensure we have a valid access token
    Refreshes token if needed (every TOKEN_REFRESH_INTERVAL sites)
    """
    global SITES_PROCESSED_SINCE_TOKEN
    
    if ACCESS_TOKEN is None or SITES_PROCESSED_SINCE_TOKEN >= TOKEN_REFRESH_INTERVAL:
        logging.info(f" Token refresh needed (processed {SITES_PROCESSED_SINCE_TOKEN} sites)")
        return get_new_access_token()
    
    return ACCESS_TOKEN


def extract_site_data(site_id, year, month, month_name, start_date, end_date):
    """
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
    
    # Ensure we have a valid token
    token = ensure_valid_token()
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
        response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params, timeout=60)

        # Handle 204 No Content
        if response.status_code == 204:
            SITES_PROCESSED_SINCE_TOKEN += 1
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
            SITES_PROCESSED_SINCE_TOKEN = TOKEN_REFRESH_INTERVAL
            return extract_site_data(site_id, year, month, month_name, start_date, end_date)

        response.raise_for_status()
        data = response.json()

        # Successfully got data, increment counter
        SITES_PROCESSED_SINCE_TOKEN += 1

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
        SITES_PROCESSED_SINCE_TOKEN += 1
        return {
            'site_id': site_id,
            'year': year,
            'month': month,
            'month_name': month_name.capitalize(),
            'status': 'error',
            'message': f'API request failed: {str(e)}'
        }


def extract_month_data(year, month, site_ids):
    """
    Extract energy data for all sites for a specific month

    Args:
        year: Year (e.g., 2025)
        month: Month number (1-12)
        site_ids: List of site IDs to process

    Returns:
        list: Results for all sites
    """
    # Get month dates
    start_date, end_date, month_name = get_month_dates(year, month)

    logging.info(f"\n{'='*70}")
    logging.info(f"EXTRACTING {month_name.upper()} {year}")
    logging.info(f"{'='*70}")
    logging.info(f"Date range: {start_date} to {end_date}")
    logging.info(f"Sites to process: {len(site_ids)}")

    results = []
    month_start_time = datetime.now()

    for i, site_id in enumerate(site_ids, 1):
        actual_index = START_INDEX + i
        logging.info(f"[{actual_index}/{len(site_ids) + START_INDEX}] Processing: {site_id}")

        # Extract data for this site
        result = extract_site_data(site_id, year, month, month_name, start_date, end_date)
        results.append(result)

        # Log status
        if result['status'] == 'success':
            logging.info(f"   {result['monthly_production_kwh']} kWh")
        elif result['status'] == 'no_production':
            logging.warning(f"    No production")
        elif result['status'] == 'no_content':
            logging.warning(f"    No content (204)")
        elif result['status'] == 'auth_failed':
            logging.error(f"   Authentication failed - stopping")
            break
        else:
            logging.error(f"   {result['status']}")

        # Rate limiting
        if i % RATE_LIMIT_INTERVAL == 0:
            time.sleep(RATE_LIMIT_DELAY)

    # Save results
    output_file = os.path.join(JSON_DIR, f'{month_name}_{year}_extraction.json')
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    month_duration = (datetime.now() - month_start_time).total_seconds()

    logging.info(f"\nSaved: {output_file}")
    logging.info(f"{month_name.capitalize()} completed in {month_duration/60:.1f} minutes")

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
    logging.info("ALL MONTHS EXTRACTION - 2025")
    logging.info("="*70)
    logging.info(f"Configuration loaded from: config.json")
    logging.info(f"Year: {YEAR}")
    logging.info(f"Months: {START_MONTH} to {END_MONTH}")
    logging.info(f"Start index: {START_INDEX}")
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
        results = extract_month_data(YEAR, month, site_ids)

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
    logging.info("="*70)


if __name__ == "__main__":
    main()



"""
Tesla Solar Production Data Extraction - January 2025
Auto-refresh token version - automatically gets new token every 80 sites
"""

import requests
import pandas as pd
import json
import base64
from datetime import datetime
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'january_extraction_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)

# ============================================================================
# CONFIGURATION
# ============================================================================
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

# Token refresh settings
TOKEN_REFRESH_INTERVAL = 80  # Get new token every 80 sites
START_INDEX = 0              # Start from this site index (0 = beginning)
# ============================================================================

# API Configuration
BASE_URL = "https://gridlogic-api.sn.tesla.services"
AUTH_ENDPOINT = f"{BASE_URL}/v1/auth/token"
HISTORY_ENDPOINT = f"{BASE_URL}/v2/telemetry/history"

# Global token storage
ACCESS_TOKEN = None
SITES_PROCESSED_SINCE_TOKEN = 0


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


def extract_january_data(site_id):
    """Extract January 2025 data for a single site"""
    global SITES_PROCESSED_SINCE_TOKEN

    # Ensure we have a valid token
    token = ensure_valid_token()
    if not token:
        return {
            'site_id': site_id,
            'monthly_production_kwh': None,
            'status': 'auth_failed',
            'message': 'Failed to get access token'
        }

    params = {
        'target_id': site_id,
        'signals': 'solar_energy_exported',
        'start_datetime': '2025-01-01T00:00:00Z',
        'end_datetime': '2025-01-31T23:59:59Z'
    }

    headers = {'Authorization': f'Bearer {token}'}

    try:
        response = requests.get(HISTORY_ENDPOINT, headers=headers, params=params, timeout=60)

        # Handle 204 No Content
        if response.status_code == 204:
            SITES_PROCESSED_SINCE_TOKEN += 1
            return {
                'site_id': site_id,
                'monthly_production_kwh': None,
                'status': 'no_content',
                'message': 'No data available for January 2025 (204 response)'
            }

        # Handle 401 Unauthorized (shouldn't happen with auto-refresh, but just in case)
        if response.status_code == 401:
            logging.warning(f"⚠️  Got 401 for site {site_id}, forcing token refresh...")
            SITES_PROCESSED_SINCE_TOKEN = TOKEN_REFRESH_INTERVAL  # Force refresh
            return extract_january_data(site_id)  # Retry with new token

        response.raise_for_status()
        data = response.json()

        # Successfully got data, increment counter
        SITES_PROCESSED_SINCE_TOKEN += 1

        # Check if data exists
        if not data.get('data') or len(data['data']) == 0:
            return {
                'site_id': site_id,
                'monthly_production_kwh': None,
                'status': 'no_data',
                'message': 'No data in API response'
            }



        signal_data = data['data'][0]
        data_points = signal_data.get('data_points', [])

        # Check if data_points exist
        if not data_points or len(data_points) == 0:
            return {
                'site_id': site_id,
                'monthly_production_kwh': None,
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
            'year': 2025,
            'month': 1,
            'month_name': 'January',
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
            'monthly_production_kwh': None,
            'status': 'error',
            'message': f'API request failed: {str(e)}'
        }


def main():
    """Main extraction function"""
    logging.info("="*70)
    logging.info("JANUARY 2025 EXTRACTION - AUTO TOKEN REFRESH")
    logging.info("="*70)
    logging.info(f"Token refresh interval: Every {TOKEN_REFRESH_INTERVAL} sites")
    logging.info(f"Starting from index: {START_INDEX}")

    # Load site IDs
    logging.info("\nLoading site IDs from Excel...")
    df = pd.read_excel('Tesla_PV_Production_Sites_Asof_Dec25.xlsx')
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

    # Extract data
    results = []

    logging.info(f"\nStarting extraction...")
    start_time = datetime.now()

    for i, site_id in enumerate(site_ids, 1):
        actual_index = START_INDEX + i
        logging.info(f"[{actual_index}/{len(all_site_ids)}] Processing: {site_id}")

        result = extract_january_data(site_id)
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

        # Delay every 10 requests
        if i % 10 == 0:
            time.sleep(1)

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    # Save results
    output_file = f'january_2025_extraction_{datetime.now().strftime("%Y%m%d_%H%M")}.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    logging.info(f"\n Extraction complete! Results saved to: {output_file}")
    logging.info(f"⏱️  Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")

    # Summary
    status_counts = {}
    for result in results:
        status = result['status']
        status_counts[status] = status_counts.get(status, 0) + 1

    logging.info("\n" + "="*70)
    logging.info("SUMMARY")
    logging.info("="*70)
    logging.info(f"Total sites processed: {len(results)}")
    for status, count in sorted(status_counts.items()):
        logging.info(f"{status}: {count} sites")
    logging.info("="*70)


if __name__ == "__main__":
    main()





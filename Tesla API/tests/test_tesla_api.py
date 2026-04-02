"""
Tesla API Test Script
Purpose: Test Tesla API endpoints before running full extraction

Authentication: Uses OAuth2 client_credentials flow with Basic Auth
"""

import requests
import json
from datetime import datetime

# API Configuration
BASE_URL = "https://gridlogic-api.sn.tesla.services"

# TODO: Replace with the client secret Robin sent you via email
# This is the "xxx" part from: 'Authorization: Basic xxx'
CLIENT_SECRET = "your_client_secret_from_robin"

# TODO: Replace with a test site ID from your Excel file
# Robin's example: 6ad7bff4-5c57-4521-a440-5e6501ab59e1
TEST_SITE_ID = "596c7965-36f3-4d39-8b0d-7759d528d4d5"


def test_authentication():
    """Test 1: Authentication - Get Access Token using OAuth2"""
    print("\n" + "="*60)
    print("TEST 1: AUTHENTICATION (OAuth2 Client Credentials)")
    print("="*60)

    try:
        url = f"{BASE_URL}/v1/auth/token"
        headers = {
            'Authorization': f'Basic {CLIENT_SECRET}'
        }
        data = {
            'grant_type': 'client_credentials'
        }

        print(f"URL: {url}")
        print(f"Grant Type: client_credentials")
        print(f"Client Secret: {CLIENT_SECRET[:20]}... (truncated)")
        print(f"Sending authentication request...")

        response = requests.post(
            url,
            headers=headers,
            data=data
        )

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            token_data = response.json()
            print("✅ Authentication successful!")
            print(f"Response: {json.dumps(token_data, indent=2)}")

            # Extract token from response
            token = token_data.get('access_token')
            expires_in = token_data.get('expires_in', 'unknown')

            if token:
                print(f"\n🔑 Access Token (first 50 chars): {token[:50]}...")
                print(f"⏰ Token expires in: {expires_in} seconds")
            return token
        else:
            print(f"❌ Authentication failed!")
            print(f"Response: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print(f"\n💡 Common issues:")
        print(f"   - Incorrect client secret")
        print(f"   - VPN not connected (may be required)")
        print(f"   - Client credentials expired or revoked")
        return None


def test_get_groups(access_token):
    """Test 2: Get Groups"""
    print("\n" + "="*60)
    print("TEST 2: GET GROUPS")
    print("="*60)

    try:
        url = f"{BASE_URL}/v2/asset/groups"
        headers = {'Authorization': f'Bearer {access_token}'}

        print(f"URL: {url}")
        print(f"Fetching groups...")

        response = requests.get(url, headers=headers)

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            groups_data = response.json()
            print("✅ Groups retrieved successfully!")

            # Pretty print response
            response_str = json.dumps(groups_data, indent=2)
            if len(response_str) > 1000:
                print(f"Response (first 1000 chars):\n{response_str[:1000]}...")
            else:
                print(f"Response: {response_str}")

            # Count groups
            if isinstance(groups_data, dict) and 'data' in groups_data:
                group_count = len(groups_data.get('data', []))
                print(f"\n📊 Total groups found: {group_count}")

            return groups_data
        else:
            print(f"❌ Failed to get groups!")
            print(f"Response: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def test_get_signals(access_token, site_id):
    """Test 3: Get Available Signals for a Site"""
    print("\n" + "="*60)
    print("TEST 3: GET AVAILABLE SIGNALS")
    print("="*60)

    try:
        url = f"{BASE_URL}/v2/telemetry/signals"
        headers = {'Authorization': f'Bearer {access_token}'}
        params = {'target_id': site_id}

        print(f"URL: {url}")
        print(f"Target ID (Site): {site_id}")
        print(f"Fetching available signals...")

        response = requests.get(url, headers=headers, params=params)

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            signals_data = response.json()
            print("✅ Signals retrieved successfully!")
            print(f"Response: {json.dumps(signals_data, indent=2)}")

            # Try to identify solar/energy related signals
            print("\n🔍 Looking for solar/energy production signals...")
            found_signals = []

            if isinstance(signals_data, dict):
                if 'data' in signals_data:
                    # If response has 'data' key
                    for item in signals_data.get('data', []):
                        signal_name = item if isinstance(item, str) else item.get('name', '')
                        if any(keyword in str(signal_name).lower() for keyword in ['solar', 'production', 'energy', 'pv', 'exported']):
                            found_signals.append(signal_name)
                            print(f"  ✓ {signal_name}")
                else:
                    # Direct dict of signals
                    for key, value in signals_data.items():
                        if any(keyword in str(key).lower() for keyword in ['solar', 'production', 'energy', 'pv', 'exported']):
                            found_signals.append(key)
                            print(f"  ✓ {key}")
            elif isinstance(signals_data, list):
                for signal in signals_data:
                    signal_name = signal if isinstance(signal, str) else signal.get('name', '')
                    if any(keyword in str(signal_name).lower() for keyword in ['solar', 'production', 'energy', 'pv', 'exported']):
                        found_signals.append(signal_name)
                        print(f"  ✓ {signal_name}")

            if found_signals:
                print(f"\n💡 Recommended signal to use: {found_signals[0]}")

            return signals_data
        else:
            print(f"❌ Failed to get signals!")
            print(f"Response: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def test_get_historical_data(access_token, site_id, signal_name):
    """Test 4: Get Historical Data"""
    print("\n" + "="*60)
    print("TEST 4: GET HISTORICAL DATA")
    print("="*60)

    try:
        url = f"{BASE_URL}/v2/telemetry/history"
        headers = {'Authorization': f'Bearer {access_token}'}

        # Note: Tesla limits to 1 day max, so testing with 1 day
        params = {
            'target_id': site_id,
            'signals': signal_name,
            'start_datetime': '2026-01-01T00:00:00Z',
            'end_datetime': '2026-01-01T23:59:59Z'
        }

        print(f"URL: {url}")
        print(f"Target ID: {site_id}")
        print(f"Signal: {signal_name}")
        print(f"Date Range: 2026-01-01 (1 day - Tesla's max)")
        print(f"Fetching historical data...")

        response = requests.get(url, headers=headers, params=params)

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            history_data = response.json()
            print("✅ Historical data retrieved successfully!")

            # Pretty print first part of response
            response_str = json.dumps(history_data, indent=2)
            if len(response_str) > 2000:
                print(f"Response (first 2000 chars):\n{response_str[:2000]}...")
                print(f"\n(Response truncated - total length: {len(response_str)} chars)")
            else:
                print(f"Response: {response_str}")

            # Analyze the structure
            print("\n🔍 ANALYZING RESPONSE STRUCTURE:")
            print(f"Response type: {type(history_data)}")
            if isinstance(history_data, dict):
                print(f"Top-level keys: {list(history_data.keys())}")

                # Try to find data points
                if 'data' in history_data:
                    data_points = history_data['data']
                    print(f"Data points type: {type(data_points)}")
                    if isinstance(data_points, list) and len(data_points) > 0:
                        print(f"Number of data points: {len(data_points)}")
                        print(f"First data point: {data_points[0]}")

            return history_data
        else:
            print(f"❌ Failed to get historical data!")
            print(f"Response: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(" "*20 + "TESLA API TEST SUITE")
    print("="*70)
    print(f"Test Site ID: {TEST_SITE_ID}")
    print(f"Client Secret: {CLIENT_SECRET[:20]}... (truncated)")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Test 1: Authentication
    access_token = test_authentication()
    if not access_token:
        print("\n❌ Cannot proceed without authentication.")
        print("💡 Please check:")
        print("   - CLIENT_SECRET is correct (from Robin's email)")
        print("   - VPN is connected (if required)")
        return

    # Test 2: Get Groups
    print("\n⏳ Waiting 2 seconds before next test...")
    import time
    time.sleep(2)
    groups = test_get_groups(access_token)

    # Test 3: Get Signals
    print("\n⏳ Waiting 2 seconds before next test...")
    time.sleep(2)
    signals = test_get_signals(access_token, TEST_SITE_ID)

    # Test 4: Get Historical Data
    # You'll need to update the signal name based on Test 3 results
    signal_name = "battery_energy_exported"  # From Robin's example
    print(f"\n⚠️  Using signal name: '{signal_name}' (from Robin's example)")
    print(f"   Update this if Test 3 shows a different signal for solar production!")

    print("\n⏳ Waiting 2 seconds before next test...")
    time.sleep(2)
    test_get_historical_data(access_token, TEST_SITE_ID, signal_name)

    # Summary
    print("\n" + "="*70)
    print("TEST SUITE COMPLETE")
    print("="*70)
    print("\n📝 NEXT STEPS:")
    print("1. Review the API responses above")
    print("2. Identify the correct signal name for solar production from Test 3")
    print("3. Note the structure of the historical data response from Test 4")
    print("4. Update CLIENT_SECRET in tesla_data_extraction.py")
    print("5. Update SIGNAL_NAME in tesla_data_extraction.py")
    print("6. Update calculate_monthly_production() based on response structure")
    print("="*70)
    print("\n💡 TIPS:")
    print("- Robin mentioned you can use group_id instead of site_id")
    print("- This allows getting data for all sites in a group at once")
    print("- Response time: ~1 minute for 800 sites (per Robin)")
    print("- Tesla limits time range to max 1 day per request")
    print("="*70)


if __name__ == "__main__":
    main()

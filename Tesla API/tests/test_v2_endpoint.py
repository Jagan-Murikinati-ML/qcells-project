"""
Test the /v2/asset/tokens endpoint
This is the endpoint from the documentation that uses user_id and instance_id
"""

import requests
import json

# The value Robin sent you
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

print("="*70)
print("TESTING /v2/asset/tokens ENDPOINT")
print("="*70)

# Try different combinations for user_id and instance_id

# Attempt 1: Use the secret as user_id
print("\n" + "="*70)
print("ATTEMPT 1: Using secret as user_id")
print("="*70)

url = "https://gridlogic-api.sn.tesla.services/v2/asset/tokens"
headers = {'Content-Type': 'application/json'}
payload_1 = {
    "user_id": CLIENT_SECRET,
    "instance_id": CLIENT_SECRET
}

print(f"URL: {url}")
print(f"Payload: {json.dumps(payload_1, indent=2)}")

try:
    response_1 = requests.post(url, headers=headers, json=payload_1)
    print(f"Status Code: {response_1.status_code}")
    print(f"Response: {response_1.text}")
    
    if response_1.status_code == 200:
        print("✅ ATTEMPT 1 WORKS!")
        token_data = response_1.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Attempt 1 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Attempt 2: Try with a generic user_id format
print("\n" + "="*70)
print("ATTEMPT 2: Using generic user_id")
print("="*70)

payload_2 = {
    "user_id": "jagan.murikinati@xoriant.com",
    "instance_id": CLIENT_SECRET
}

print(f"Payload: {json.dumps(payload_2, indent=2)}")

try:
    response_2 = requests.post(url, headers=headers, json=payload_2)
    print(f"Status Code: {response_2.status_code}")
    print(f"Response: {response_2.text}")
    
    if response_2.status_code == 200:
        print("✅ ATTEMPT 2 WORKS!")
        token_data = response_2.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Attempt 2 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# Attempt 3: Maybe the secret needs to be in Authorization header
print("\n" + "="*70)
print("ATTEMPT 3: Using secret in Authorization header")
print("="*70)

import base64
encoded = base64.b64encode(f"{CLIENT_SECRET}:".encode()).decode()
headers_3 = {
    'Content-Type': 'application/json',
    'Authorization': f'Basic {encoded}'
}
payload_3 = {
    "user_id": "jagan.murikinati@xoriant.com",
    "instance_id": "monitoring"
}

print(f"Headers: Authorization: Basic {encoded[:30]}...")
print(f"Payload: {json.dumps(payload_3, indent=2)}")

try:
    response_3 = requests.post(url, headers=headers_3, json=payload_3)
    print(f"Status Code: {response_3.status_code}")
    print(f"Response: {response_3.text}")
    
    if response_3.status_code == 200:
        print("✅ ATTEMPT 3 WORKS!")
        token_data = response_3.json()
        print(json.dumps(token_data, indent=2))
        exit(0)
    else:
        print("❌ Attempt 3 failed")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print("❌ All attempts failed!")
print("\n💡 You need to ask Robin for:")
print("1. The correct client_id (separate from client_secret)")
print("2. OR the correct way to use this single value")
print("3. OR a working curl command with actual values")
print("\nThe value Robin sent might be incomplete or needs additional info.")
print("="*70)


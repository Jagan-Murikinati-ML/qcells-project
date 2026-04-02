"""
Test Both Authentication Methods
1. OAuth2 with client_id/client_secret (/v1/auth/token)
2. Instance-based with user_id/instance_id (/v2/asset/tokens)
"""

import requests
import json
import base64

# From Robin
CLIENT_ID = "dfec2bc5-09e7-49c1-85d1-41c257d37e53"
CLIENT_SECRET = "tesla_secret_6ER-gTc8jorZm1Bw2es8SRPxuTv3dFPfoesiGkd1jhs="

print("="*70)
print("TESTING BOTH AUTHENTICATION METHODS")
print("="*70)

# METHOD 1: OAuth2 with /v1/auth/token
print("\n" + "="*70)
print("METHOD 1: OAuth2 (/v1/auth/token)")
print("="*70)

credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
encoded = base64.b64encode(credentials.encode()).decode()

url1 = "https://gridlogic-api.sn.tesla.services/v1/auth/token"
headers1 = {'Authorization': f'Basic {encoded}'}
data1 = {'grant_type': 'client_credentials'}

print(f"URL: {url1}")
print(f"Method: POST")
print(f"Auth: Basic (client_id:client_secret)")

try:
    response1 = requests.post(url1, headers=headers1, data=data1)
    print(f"\nStatus Code: {response1.status_code}")
    print(f"Response: {response1.text}")
    
    if response1.status_code == 200:
        print("✅ METHOD 1 WORKS!")
        exit(0)
    else:
        print("❌ Method 1 failed")
except Exception as e:
    print(f"❌ Error: {e}")

# METHOD 2: Instance-based with /v2/asset/tokens
print("\n" + "="*70)
print("METHOD 2: Instance-based (/v2/asset/tokens)")
print("="*70)

url2 = "https://gridlogic-api.sn.tesla.services/v2/asset/tokens"

# Try different combinations
test_cases = [
    {
        "name": "Using client_id as user_id and client_secret as instance_id",
        "payload": {
            "user_id": CLIENT_ID,
            "instance_id": CLIENT_SECRET
        }
    },
    {
        "name": "Using your email and client_id as instance_id",
        "payload": {
            "user_id": "jagan.murikinati@xoriant.com",
            "instance_id": CLIENT_ID
        }
    },
    {
        "name": "Using your QCells email and client_id as instance_id",
        "payload": {
            "user_id": "Jagan.Murikinati@qcellsces.onmicrosoft.com",
            "instance_id": CLIENT_ID
        }
    },
    {
        "name": "Using monitoring instance_id from docs",
        "payload": {
            "user_id": "jagan.murikinati@xoriant.com",
            "instance_id": "4fb2a299-be9f-4596-9128-8b79e77163c7"
        }
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\nTest {i}: {test['name']}")
    print(f"Payload: {json.dumps(test['payload'], indent=2)}")
    
    headers2 = {'Content-Type': 'application/json'}
    
    try:
        response2 = requests.post(url2, headers=headers2, json=test['payload'])
        print(f"Status Code: {response2.status_code}")
        
        if response2.status_code == 200:
            print("✅ THIS WORKS!")
            token_data = response2.json()
            print(f"Response: {json.dumps(token_data, indent=2)}")
            
            # Extract and test token
            token = token_data.get('data', {}).get('token')
            if token:
                print(f"\n🔑 Token (first 50 chars): {token[:50]}...")
                
                # Test with groups API
                print("\nTesting token with Groups API...")
                groups_url = "https://gridlogic-api.sn.tesla.services/v2/asset/groups"
                groups_headers = {'Authorization': f'Bearer {token}'}
                groups_response = requests.get(groups_url, headers=groups_headers)
                
                print(f"Groups API Status: {groups_response.status_code}")
                if groups_response.status_code == 200:
                    print("✅ TOKEN WORKS!")
                    print("\n🎉 SUCCESS! Use this method!")
                    exit(0)
            
        else:
            print(f"Response: {response2.text[:200]}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print("❌ None of the methods worked")
print("\n💡 NEXT STEPS:")
print("1. Contact Robin with these results")
print("2. Ask specifically:")
print("   - Is Azure VPN (management-admin-vnet) correct for Tesla API?")
print("   - Or do I need AWS VPN?")
print("   - Are the credentials activated for my IP?")
print("   - Is there a user_id or instance_id I should use?")
print("="*70)

